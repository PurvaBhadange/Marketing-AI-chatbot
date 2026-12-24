import {explain,followDetail} from './explanation.js'
import {roleFit} from './roleFit.js'
import {assist,rewrite} from './assistance.js'
import {tvReply} from './tv.js'
import {localTopics} from './topics.js'
import {advise} from './advisor.js'
import trails from './trails.json' with {type:'json'}

const links = {
  'candidate-login':['Open candidate sign-in','लॉग इन करें','लॉग इन करा'],
  'candidate-register':['Start registration','पंजीकरण शुरू करें','नोंदणी सुरू करा'],
  'for-colleges':['Explore campus partnerships','कॉलेज साझेदारी देखें','भागीदारी पाहा'],
  'for-employers':['See the employer demo form','डेमो फ़ॉर्म देखें','डेमो फॉर्म पाहा'],
  'advertiser-register':['Explore advertiser registration','विज्ञापन पंजीकरण','जाहिरात नोंदणी'],
  live:['Open CJN TV','CJN TV देखें','CJN TV पाहा']
}
const patterns = Object.entries(trails).map(([key,t])=>[key,new RegExp(t.pattern,'iu')])
const route = {candidate:'jobs',college:'campus',employer:'employer',exploring:'live',tour:'tour'}
const prompts = [
  ['Surprise me','Build a 30-day roadmap','Try Resume Lab','Find a mentor','Advertise on CJN'],
  ['कुछ नया दिखाएँ','30 दिन की योजना','Resume Lab आज़माएँ','मेंटर खोजें','विज्ञापन दें'],
  ['नवीन काही दाखवा','30 दिवसांचा आराखडा','Resume Lab पाहा','मार्गदर्शक शोधा','जाहिरात करा']
]
const locale = {en:0,hi:1,mr:2}
export const suggestions = lang=>prompts[locale[lang]]
const normalize = text=>text.trim().toLowerCase().replace(/[.!?।]+$/,'')
const decline = /^(no thanks|stop|not now|no more suggestions|बस|नको|नहीं)$/i
const more = /^(what else|tell me more|more|next|another|something else|और बताओ|और बताइए|अजून|आणखी|पुढे|और क्या|अजून काय)$/
const labels = new Map(Object.entries(trails).flatMap(([id,t])=>t.labels.map(l=>[normalize(l),id])))

export function discover(text,lang,history,role){
  const q=normalize(text)
  const last=history.at(-1)
  if(!role&&lang==='en'&&last?.lang===lang){
    const detail=followDetail(q,last)
    if(detail)return detail
  }
  return explain(resolve(text,lang,history,role),q)
}

function resolve(text,lang,history,role){
  text=rewrite(text)
  const q=normalize(text), i=locale[lang]
  const seen=history.flatMap(m=>m.explored||[])
  const last=history.at(-1)
  const fresh=ids=>ids.filter(id=>!seen.includes(id))
  const surprise=prompts.some(p=>normalize(p[0])===q)||/^(surprise me|what can i try|show me something new|explore cjn|what can i do on cjn)$/.test(q)
  const audience = [...history].reverse().find(m=>m.audience)?.audience
  const pool=audience==='employer'?['screen','employer','campus','department','live']:
    audience==='college'?['department','campus','employer','live','drives']:['stories','resume','mentor','project','live','volunteer','practice','jobs','video','intern','drives','applications','profile','interview']
  if(decline.test(q)) return {sender:'assistant',lang,content:['Of course. Ask me a question whenever you’re ready.','ठीक है। जब चाहें सवाल पूछें।','ठीक आहे. तयार असाल तेव्हा प्रश्न विचारा.'][i]}
  const declined=history.some(m=>m.sender==='user'&&decline.test(normalize(m.content)))
  if(!role&&!surprise&&(!labels.has(q)||labels.get(q)==='jobs')){
    const fit=roleFit(q,lang,i,history,declined)
    if(fit)return fit
  }
  if((!role&&!labels.has(q)&&!surprise)||(lang==='en'&&role==='candidate')){
    const answer=tvReply(q,i,last)||assist(text,lang,history)||advise(text,lang,history)
    if(answer&&/\bai interview\b/.test(q)&&!answer.topic)answer.topic='ai'
    if(answer){
      if(history.some(m=>m.sender==='user'&&decline.test(normalize(m.content)))){
        answer.cta=null
        answer.follow_up_chips=[]
      }
      return answer
    }
  }
  if(!role&&lang!=='en'&&localTopics(q).length>1)return null
  let ids=[]
  if(role && route[role]) ids=[route[role]]
  else if(labels.has(q)) ids=[labels.get(q)]
  else if(surprise || (more.test(q)&&last?.sender==="assistant")){
    const choice=fresh(surprise?pool:[...(last.choices||[]),...pool])[0]
    ids=[choice||pool.find(id=>!last?.explored?.includes(id))]
  } else {
    // Leave sensitive topics, live availability and detailed questions to the normal answer path.
    if(/guarantee|assured|promise|price|fee\b|cost|how much|vacanc|today|privacy|delete|contact|complaint|support|smart ?cookie|password|ignore previous|हमी|गारंटी|शुल्क|कीमत|संपर्क|किती पैसे/.test(q)) return null
    if(/^(what is cjn|cjn क्या है|cjn म्हणजे काय)$/.test(q) && history.some(m=>m.sender==='user'&&normalize(m.content)===q)) ids=['live']
    else {
      const hits=patterns.filter(([,re])=>re.test(q)).map(([id])=>id)
      if(hits.includes('employer') && (hits.includes('screen')||hits.includes('campus'))) hits.splice(hits.indexOf('employer'),1)
      ids=hits
    }
  }
  if(!ids.length) return null
  const primary=ids[0], trail=trails[primary]
  const choices=[...new Set(ids.flatMap(id=>trails[id].next))].filter(id=>!ids.includes(id))
  const next=primary==="tour"?choices:fresh(choices).slice(0,3)
  if (!next.length) next.push(...fresh(pool).filter(id=>!ids.includes(id)).slice(0,2))
  const pieces=ids.map(id=>{
    const count=seen.filter(s=>s===id).length
    const t=trails[id]
    const tip=t.answers[count%t.answers.length][i]
    return ids.length===1?tip:t.labels[i]+' — '+tip
  })
  return {sender:'assistant',lang,audience:role,explored:ids,choices,content:pieces.join('\n'),
    cta:declined?null:{url:'https://cjnnow.com/'+trail.url,label:links[trail.url][i]},
    follow_up_chips:declined?[]:next.map(id=>trails[id].labels[i])}
}
