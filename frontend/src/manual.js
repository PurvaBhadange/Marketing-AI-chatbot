import data from './manual.json' with {type:'json'}

const pattern = s => new RegExp('\\b(?:'+s+')\\b','i')
const safePhrases=Object.entries(data.safePhrases).map(([key,value])=>[new RegExp('\\b(?:'+key+')\\b','gi'),value])
const concepts = data.cards.map(c => ({...c, tests:c.concepts.map(pattern)}))
const aliases = pattern(Object.keys(data.aliases).join('|'))
const normalize = s => s.toLowerCase().replace(/é/g,'e').replace(/[-/]/g,' ')
  .replace(new RegExp(aliases,'gi'), word=>data.aliases[word]).replace(/\s+/g,' ').trim()
const nonStudent=pattern(data.nonStudent)
const nonEmployer=pattern(data.nonEmployer)
const nonPost=pattern(data.nonPost)
const feature=pattern(data.feature)
const advice = pattern(data.advice)
const jobIntent = pattern(data.jobIntent)
const cse = pattern(data.cse)
const campusSpeaker=pattern(data.campusSpeaker)
const employerSpeaker=pattern(data.employerSpeaker)
const otherSpeaker=pattern(data.otherSpeaker)
const campusFollow=pattern(data.campusFollow)

// Only carry a college role into outreach follow-ups. A new speaker takes precedence.
function campusContext(q,history){
  if(otherSpeaker.test(q))return false
  if(campusSpeaker.test(q))return true
  if(!campusFollow.test(q))return false
  for(const turn of history.slice(-6).reverse()){
    if(turn.sender!=='user')continue
    const previous=normalize(turn.content)
    if(otherSpeaker.test(previous))return false
    if(campusSpeaker.test(previous))return true
  }
  return false
}
const skip = pattern(data.skip+"|"+data.comparison)
const tracks = data.tracks.map(([name,goal,skills,example,advanced])=>({
  name, goal:pattern(goal), skills:skills.split(','), example, advanced
}))

function recommendation(q,history){
  if((!advice.test(q)&&!jobIntent.test(q))||nonStudent.test(q)||/employer|our college|hiring manager|remember|what are my skills/.test(q))return
  const turns = history.filter(m=>m.sender==='user').slice(-5).reverse().map(m=>normalize(m.content))
  const explicit = tracks.some(t=>t.goal.test(q)||t.skills.some(s=>pattern(s).test(q)))
  const recent=turns.find(t=>!/our college|employer|hiring manager/.test(t)&&
    tracks.some(track=>track.goal.test(t)||track.skills.some(s=>pattern(s).test(t))))
  const profile=explicit?q:q+' '+(recent||'')
  const scored = tracks.map(track=>{
    const known=track.skills.filter(skill=>pattern(skill).test(profile))
    const score=(track.goal.test(q)?20:track.goal.test(profile)?10:0)+known.length
    return {...track,known,score}
  }).sort((a,b)=>b.score-a.score)
  const best=scored[0]
  if(!best.score&&cse.test(q))return data.foundation
  if(!best.score){
    if(!/skill|which feature|what feature|learn|upskill|study/.test(q)||/student|candidate|fresher/.test(q))return
    return 'Choose a direction · What role interests you, and which two skills do you already use? In Browse Jobs, compare two roles and look for a requirement they share.'
  }
  const next=best.skills.filter(s=>!best.known.includes(s))
  if(feature.test(q)&&!/(learn|upskill|new skill)/.test(q)){
    return 'Try My Projects · For '+best.name+', '+best.example+'. Add your description, tech stack and a demo video. Approved work appears in Project Showcase.\nNext · Use Find a Mentor to ask which part of the demo would help an employer judge your skills.'
  }
  const step=next.slice(0,2).join(' and ')||best.advanced
  return [
    jobIntent.test(q)?'Search in CJN Browse Jobs · Try '+data.roleSearch[best.name]+'. Check eligibility on each listing.':
    'One direction · '+(best.known.length?'With '+best.known.join(', ')+', try ':'Explore ')+best.name+'.',
    'Learn next · '+step+'. Check two listings in Browse Jobs to see which skill matters most for your target role.',
    'Try it · As a small project, '+best.example+'. Add a demo in My Projects, then use Find a Mentor to ask what would make it stronger.'
  ].join('\n')
}

// Rank short passages by distinctive word overlap when exact concepts miss.
// A common word such as “job” is never sufficient for a match.
const words=s=>new Set(normalize(s).match(/[a-z]{4,}/g)?.filter(w=>!['what','with','where','does','your','from','have','will','that','which','this','they','about','help','when','show','jobs','candidate','college','alumni','employer','students','open','choose','select','should','could','would'].includes(w))||[])
const index=concepts.map(c=>words(c.title+' '+c.body))
const freq=new Map()
for(const terms of index)for(const t of terms)freq.set(t,(freq.get(t)||0)+1)
function passage(q){
  const query=words(q)
  const scored=index.map((terms,i)=>{
    const hits=[...query].filter(t=>terms.has(t))
    const score=hits.reduce((n,t)=>n+Math.log(index.length/freq.get(t)),0)
    return {card:concepts[i],score:hits.length>=3&&hits.length>=query.size/2?score:0}
  }).sort((a,b)=>b.score-a.score)
  if(scored[0].score>7&&scored[0].score>scored[1].score+1)return scored[0].card
}

export function manualReply(text,history=[]){
  const q=safePhrases.reduce((q,[re,value])=>q.replace(re,value),normalize(text).replace(/[?!.]+$/,'')).replace(/\b(draft|write|compose) ((?:an? )?(?:employer )?)email\b/g,'$1 $2message')
  if(skip.test(q)||/hire [0-9]+|recruitment costs/.test(q)||/what is cjn.*who|how many .*right now|track.*application status/.test(q))return
  const campus=campusContext(q,history)
  const tip=!campus&&recommendation(q,history)
  const speaker=campus?'campus':employerSpeaker.test(q)?'employer':''
  let hits=concepts.filter(c=>(!campus||c.role!=='employer')&&(!c.speaker||c.speaker===speaker)&&c.tests.every(re=>re.test(q)))
  const suppressed=new Set(hits.flatMap(c=>data.suppress[c.id]||[]))
  if(hits.some(c=>c.role==='group'))suppressed.add('school')
  hits=hits.filter(c=>!suppressed.has(c.id))
  const alumni=hits.some(c=>c.id==='alumPost')
  hits=hits.filter(c=>!(c.id==='employerIntro'&&nonEmployer.test(q))&&!(c.id==='student'&&nonStudent.test(q))&&!(c.id==='post'&&(nonPost.test(q)||alumni)))
  if(hits.length>1)hits=hits.filter(c=>!['employerIntro','alumniIntro'].includes(c.id))
  if(hits.length>1||tip)hits=hits.filter(c=>c.id!=='student')
  if(!hits.length&&!tip){
    const subject=q.replace(/^(?:tell me about|explain|what is|what are|how does) (?:the )?/,'').replace(/ work$/,'')
    const extra=concepts.find(c=>normalize(c.title)===subject)||passage(q)
    if(!extra||extra.speaker&&extra.speaker!==speaker||campus&&extra.role==="employer"||extra.id==='employerIntro'&&nonEmployer.test(q)||extra.id==='post'&&nonPost.test(q)||extra.id==='student'&&nonStudent.test(q))return
    hits=[extra]
  }
  const role=hits.find(c=>c.role!=='all')?.role||(tip?'candidate':'all')
  const sections=hits.map(c=>c.title+' · '+c.body)
  if(tip)sections.unshift(tip)
  const refs=hits.map(c=>c.pages)
  if(tip)refs.push('P97, 107, 114')
  const action=hits.find(c=>c.destination)
  const url='https://cjnnow.com/'+data.portals[action?.destination||role]
  return {sender:'assistant',lang:'en',content:sections.join('\n'),audience:role,
    evidence:refs,explored:hits.map(c=>c.id),
    cta:{url,label:action?.label||(role==='all'?'Explore CJN':'Open '+role+' portal')},
    follow_up_chips:hits.some(c=>c.id==='outreach')?['Draft an employer email','How do I schedule a campus drive?']:(data.suggest[role]||[]).filter(chip=>!hits.some(c=>c.tests.every(re=>re.test(normalize(chip)))))}
}

// Keep the exact English menu labels visible when guiding a translated visit.
export function translatedManual(text,lang){
  const q=normalize(text)
  if(/शुल्क|हमी|गारंटी|गोपनीय|पासवर्ड|alumni|माजी विद्यार्थी|free|privacy/.test(q))return
  const ids=[]
  if(/आंकड़े|आँकड़े|आकडे|सांख्यिकी|आकडेवारी|स्टैटिस्टिक्स|job stat|placement stat/.test(q))ids.push('stats')
  if(/नौकरी|नोकरी|जॉब|रिक्त|vacanc|job/.test(q)&&/पोस्ट|जोड़|जोड|प्रकाशित|लिस्ट|टाक|post|publish|list/.test(q))ids.push('post')
  if(!ids.length&&/छात्र|विद्यार्थ|स्टूडेंट|student|फ्रेशर/.test(q)&&/फायद|मदद|उपयोग|उपयुक्त|कसा|कशी|मदत|लाभ|काम|help|benefit/.test(q))ids.push('student')
  if(!ids.length)return
  const hits=ids.map(id=>concepts.find(c=>c.id===id))
  const role=hits.at(-1).role
  return {sender:'assistant',lang,audience:role,content:hits.map(c=>c[lang]).join('\n'),
    explored:ids,evidence:hits.map(c=>c.pages),follow_up_chips:[],
    cta:{url:'https://cjnnow.com/'+data.portals[role],label:lang==='hi'?'CJN खोलें':'CJN उघडा'}}
}
