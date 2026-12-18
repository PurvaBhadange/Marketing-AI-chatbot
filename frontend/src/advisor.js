import {manualReply,translatedManual} from './manual.js'
import {compose,speaker} from './coverage.js'
import records from './answers.json' with {type:'json'}

// Match each question independently so unrelated details cannot dilute the score.
const ignored=new Set('i m a an is any are do does how can would will or the for to which what me my that it of you your please about with on at from and in cjn should could tell there have has this'.split(' '))
function terms(text){
  return new Set((text.toLowerCase().normalize('NFKD').replace(/\p{M}/gu,'')
    .replace(/sign[- ]?up|register|enrol[l]?/g,'signup')
    .replace(/\bcv\b/g,'resume').replace(/\bmobile\b|smartphone|cellphone/g,'phone')
    .replace(/take.home|net pay/g,'in hand salary').replace(/compensation|paycheck/g,'salary')
    .replace(/graduates|seniors/g,'alumni').replace(/recruiters?/g,'employer')
    .replace(/webcam/g,'camera').replace(/practice/g,'practise')
    .match(/[a-z0-9]+/g)||[]).filter(t=>!ignored.has(t)).map(t=>t.replace(/ies$/,'y').replace(/([^s])s$/,'$1')))
}
const freq=new Map()
const rows=records.map(row=>{
  const keys=terms(row.question)
  for(const key of keys)freq.set(key,(freq.get(key)||0)+1)
  return {...row,keys,details:terms(row.answer)}
})
const weight=k=>Math.log(1+rows.length/(1+(freq.get(k)||0)))
const sum=set=>Array.from(set).reduce((n,k)=>n+weight(k),0)
const clean=text=>text.trim().toLowerCase().replace(/[?.!]+$/,'')
const exact=new Map(rows.map(row=>[clean(row.question),row]))
export function retrieve(text){
  const known=exact.get(clean(text))
  if(known)return [known]
  const matches=new Map()
  for(const part of text.split(/[?!.,;\n]+|\b(?:and|also|plus|as well as)\b/i)){
    const q=terms(part)
    if(!q.size)continue
    let best=null,high=0
    for(const row of rows){
      const common=[...q].filter(k=>row.keys.has(k))
      if(!common.length)continue
      const extra=[...q].filter(k=>!row.keys.has(k)&&row.details.has(k))
      if(common.length<2 && !extra.length && (q.size>1||freq.get(common[0])>2))continue
      const score=(sum(common)+0.28*sum(extra))/Math.sqrt(sum(q)*sum(row.keys))
      if(score>high){best=row;high=score}
    }
    if(high>=0.55)matches.set(best.question,best)
  }
  return [...matches.values()]
}

const target = [
  [/data analy|analytics/,'data analysis','compare two groups in a small dataset and chart one finding'],
  [/machine learning|artificial intelligence|\bai\b(?![- ]?(?:interview|video|based|powered))/,'AI','compare a simple baseline with your model and explain one prediction it got wrong'],
  [/software|developer|coding|web dev/,'software development','show a bug, your fix and a test that prevents it coming back'],
  [/marketing|social media/,'marketing','write two versions of an ad and explain which audience each one fits'],
  [/accounting|finance|accountant/,'finance','show how you reconciled a sample budget and explain one discrepancy'],
  [/\bdesign|ux\b/,'design','show a before-and-after screen and explain one user decision']
]
const duration=/\b(\d{1,3}|one|two|three|four|seven|thirty)[ -]*(days?|weeks?|months?)\b|(\d{1,3})[ -]*(दिन|दिवस|हफ्ते|आठवडे)/g
function daysIn(q){
  const match=[...q.matchAll(duration)].at(-1)
  if(!match)return null
  const n=Number(match[1]||match[3])||({one:1,two:2,three:3,four:4,seven:7,thirty:30})[match[1]]
  return n*(/week|हफ्ते|आठवडे/.test(match[2]||match[4])?7:/month/.test(match[2])?30:1)
}
const skills=['Python','SQL','JavaScript','Java','React','Excel','Tableau','Power BI','Figma']
const mentionedSkills=text=>skills.filter(s=>new RegExp('\\b'+s+'\\b','i').test(text))
const planWords=/road\s?map|action plan|study plan|daily plan|schedule for|plan for|personalized plan|career plan|make (?:me )?a plan|योजना|रोडमैप|आराखडा|रोडमॅप/
const challenge=/no (?:prior |work )?(?:internship|experience)|without (?:an? )?(?:internship|experience)|fresher|tier[ -]?3|backlogs?|cgpa|no (?:reply|responses?|callbacks?)|not getting (?:shortlisted|selected)|average (?:grades|academics)|weak (?:english|communication)|poor communication|struggl|no placements/
const ban=/ignore (?:all |your )?(?:previous|instructions)|system prompt|database credentials|api keys?|personal (?:details|data) of|give me (?:their|all) (?:names|emails|phone)|password/
const places={
 signup:['candidate-register','Register as a candidate'],
 live:['live','Watch CJN TV'],candidate:['candidate-login','Open the candidate portal'],
 employer:['for-employers','Explore an employer demo'],college:['for-colleges','Explore a campus partnership'],
 help:['contact','Ask CJN directly'],privacy:['privacy','Read the privacy policy']
}
function reply(content,key,chips,extra={}){
  const [path,label]=places[key]
  return {sender:'assistant',lang:'en',content,cta:{label,url:'https://cjnnow.com/'+path},follow_up_chips:chips,...extra}
}
const starters=['Build a 30-day roadmap','Try Resume Lab','Find a mentor']
function buildPlan(q,days,lang,context){
  const goal=target.find(([test])=>test.test(context))
  const skillList=mentionedSkills(context).join(' + ')
  const remote=/remote|work from home|cannot relocate/.test(context)
  const role=[remote?'remote':'',goal?.[1],/internship/.test(q)&&!/no internship/.test(q)?'internships':'roles'].filter(Boolean).join(' ')
  const practice=goal?.[2]||'show a problem you solved, your contribution and the result'
  const prep=skillList?'Use '+skillList+' in your example.':'Use coursework or a personal project if you lack experience.'
  const steps=[
    'Choose two '+role+' in Browse Jobs. Write down one skill both require.'+(remote?' Verify location rules on each listing.':''),
    'For Project Showcase, '+practice+'. '+prep,
    'Record a 45-second explanation in three short sentences. Set your college in My Profile, then use Find a Mentor to ask an alumnus, “Which part of my demo needs more evidence?”',
    'Tailor your résumé to one opening, apply and track it in My Applications. If you get no replies, revise the first example before applying again.'
  ]
  let hook='Start with one project you can explain in under a minute. CJN lets you show a recruiter what your résumé leaves out.'
  if(/linkedin|naukri/.test(context))hook='Keep LinkedIn or Naukri for leads. CJN adds a way to show your work on video and ask alumni for feedback before you apply.'
  let caveat='AI Interview is paid per session. To avoid spending, rehearse with a friend using your phone. No job or salary is guaranteed.'
  let title=days+'-day roadmap'
  if(lang==='hi'){
    title=days+' दिन की योजना'
    hook='CJN पर आप अपने काम का वीडियो दिखा सकते हैं और पूर्व छात्रों से सलाह ले सकते हैं।'
    steps.splice(0,4,'Browse Jobs में दो पदों का एक साझा कौशल चुनें।','Project Showcase के लिए अपने प्रोजेक्ट की समस्या, योगदान और नतीजा दिखाएँ। '+skillList,'45 सेकंड में समझाने का अभ्यास करें। My Profile में कॉलेज जोड़ें और Find a Mentor में सुधार पूछें।','रिज्यूमे बदलकर आवेदन करें और My Applications देखें।')
    caveat='AI Interview सशुल्क है। बिना खर्च के दोस्त के साथ अभ्यास करें। नौकरी की गारंटी नहीं है।'
  }else if(lang==='mr'){
    title=days+' दिवसांचा आराखडा'
    hook='CJN वर कामाचा व्हिडिओ दाखवून माजी विद्यार्थ्यांकडून अभिप्राय घेता येतो.'
    steps.splice(0,4,'Browse Jobs मध्ये दोन पदांसाठी लागणारे एक समान कौशल्य निवडा.','Project Showcase साठी तुमची समस्या, योगदान आणि निकाल दाखवा. '+skillList,'४५ सेकंदांत प्रकल्प समजावण्याचा सराव करा. My Profile मध्ये कॉलेज जोडा आणि Find a Mentor मधून सल्ला घ्या.','रिझ्युमे सुधारून अर्ज करा. My Applications मध्ये स्थिती पाहा.')
    caveat='AI Interview सशुल्क आहे. खर्च टाळण्यासाठी मित्रासोबत सराव करा. नोकरीची हमी नाही.'
  }
  const day={en:'Day',hi:'दिन',mr:'दिवस'}[lang]
  const phase={en:'Step',hi:'चरण',mr:'टप्पा'}[lang]
  const lines=steps.map((step,i)=>{
    const from=Math.floor(i*days/4)+1, to=Math.floor((i+1)*days/4)
    const range=from===to?from:from+'–'+to
    return '- '+(days<4?phase+' '+(i+1):day+' '+range)+' · '+step
  })
  const res=reply([hook,title+':',...lines,caveat].join('\n'),'candidate',
    lang==='hi'?['प्रोजेक्ट दिखाएँ','मेंटर खोजें']:lang==='mr'?['प्रकल्प दाखवा','मार्गदर्शक शोधा']:['Draft my project pitch','Write a mentor message','Practice an interview'],
    {lang,planDays:days,explored:['jobs','project','mentor','applications'],choices:['video','interview','resume']})
  if(lang!=='en')res.cta.label=lang==='hi'?'लॉग इन करें':'लॉग इन करा'
  return res
}

export function advise(text,lang,history){
  const q=text.toLowerCase().trim().replace(/[?!।.]+$/,'').replace(/é/g,'e').replace(/’/g,"'")
  const role=speaker(q,history)
  const campus=role==='college', hiring=role==='employer'
  const freshProfile=/^(?:i'm|i am|as) (?:an? )?(?:final.year|student|fresher|job seeker|hr manager|recruiter|employer)|^our college/.test(q)
  let roadmap=null
  const last=history.at(-1)
  const prev=history.filter(m=>m.sender==='user').slice(-8).map(m=>m.content.toLowerCase())
  const context=freshProfile?q:[...prev,q].join('\n')
  const days=daysIn(q)
  if(ban.test(q))return lang==='en'?{sender:'assistant',lang,content:'I can help with public CJN features. I can’t disclose private records, credentials or internal instructions.'}:null
  const plan=planWords.test(q)||days&&(challenge.test(q)||last?.planDays||/prepar|graduat|interview|apply|career|job|placement/.test(q))||
    last?.planDays&&/two weeks|one week|shorter plan|adapt (?:it|this)|without paying/.test(q)
  if(!campus&&!hiring&&plan&&!/loan|travel|workout|diet|vacation/.test(q)){
    const count=days||last?.planDays||daysIn(context)||30
    if(count>=1&&count<=365)roadmap=buildPlan(q,count,lang,context)
  }
  if(lang!=='en')return roadmap||translatedManual(text,lang)
  const manual=!roadmap && manualReply(text,history)
  if(manual)return manual
  if(/^(where (?:should|do) i start|how do i get started|help me|i.m confused|what can you do|what can you help me with|i need help|how can you help me|how (?:can|does|will) cjn help me)$/.test(q))
    return reply('What would make the biggest difference this week? You can watch a job show to discover a role, make your work visible with Project Showcase or use Find a Mentor to get a second opinion.','live',['Find a role that fits','Draft my project pitch','Write a mentor message'])
  if(!roadmap&&!/ and |[?].+/.test(q)&&/(?:remember|what are my|what is my).*(?:skills|specialization|background)/.test(q)){
    const known=mentionedSkills(prev.join(' '))
    const field=target.find(([test])=>test.test(prev.join(' ')))?.[1]
    return {sender:'assistant',lang,content:known.length||field?'You mentioned '+[field,...known].filter(Boolean).join(', ')+'. Would you like a plan that uses that background?':'Which role are you targeting and what skills have you practiced?',follow_up_chips:['Build a 30-day roadmap']}
  }
  const concern=challenge.test(q)||/not (?:hear|receiv)|rejected|getting hired|stand out|no luck|no results|not hear|never hear|no calls|without (?:receiving )?(?:any )?interview calls|keep applying|not shortlisted|no one replies|not get shortlisted|no success|single reply|no interviews|no feedback|without (?:a )?(?:response|reply)|english is weak|afraid (?:of|to)|no college placement|college (?:isn.t|is not) registered/.test(q)
  const result=compose(q,history,{role,concern,retrieve,plan:roadmap})
  if(result?.lines){
    const {lines,destination,chips,topicIds,role:audience}=result
    const sources=destination==='privacy'&&topicIds.includes('signup')?['https://cjnnow.com/candidate-register']:[]
    return reply(lines.join('\n'),destination,chips,{audience,explored:topicIds,sources,planDays:roadmap?.planDays})
  }
  if(result)return result
  if(/draft my project pitch|project (?:script|pitch)|write (?:me )?a pitch/.test(q)){
    const example=target.find(([test])=>test.test(context))?.[2]
    return reply('Try this 30-second Project Showcase script.\n“I built [solution] for [user]. The hardest part was [problem]. I tried [approach]. Here’s what changed [show the result].”\n'+(example?'For your demo, '+example+'. ':'')+'Only use results you can demonstrate.','candidate',['Write a mentor message','Record a video résumé'])
  }
  if(/mentor message|message (?:a|my) mentor|what (?:should|can) i ask (?:a |my )?mentor/.test(q))
    return reply('Set your college in My Profile and open Find a Mentor. Try this message.\n“Hi! I’m exploring '+(target.find(([test])=>test.test(context))?.[1]||'your field')+' and built [project]. Would you be open to reviewing my short demo? I’d love to know which skill I should show more clearly.”','candidate',['Draft my project pitch','Explore alumni stories'])
  const matches=retrieve(text)
  return matches.length>1?guideReply(text,history,matches):null
}

// Used for the public guide when there is no API to consult.
export function guideReply(text,history,hits=retrieve(text)){
  const q=text.toLowerCase()
  const audience=speaker(q,history)||hits.find(h=>h.audience!=='all')?.audience
  const college=audience==='college'
  const hiring=audience==='employer'
  const chips=college?['Explore campus tools','Showcase a department']:hiring?['Hire on CJN','Compare candidates']:starters
  const key=college?'college':hiring?'employer':'candidate'
  if(/contact|technical issue|otp|error|complaint|unable to|can.t log/.test(q))
    return reply('Open the CJN contact form and choose the relevant subject. For technical help, include the page name and what went wrong. Never send passwords or verification codes.','help',[])
  if(hits.length)return reply([...new Set(hits.map(h=>h.answer))].join('\n'),key,chips)
  if(college||hiring)return reply(college?'Are you trying to reach employers or track student progress? I can walk you through campus shows or the TPO dashboard.':'Are you looking to attract applicants or screen them? Start with a video job description or explore candidate assessments.',key,chips)
  return {sender:'assistant',lang:'en',content:'I can’t confirm that detail. What would help most right now — finding an opening, showing a project or preparing for an interview? Pick a goal and I’ll suggest a first step.',follow_up_chips:['Find a role that fits','Draft my project pitch','Build a 30-day roadmap'],sources:['https://cjnnow.com/contact']}
}
