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
const comparison=/linkedin|naukri|indeed|internshala|why (?:should .*?|use |choose |join )cjn|convince me|worth (?:it|joining)|what makes cjn different/
const challenge=/no (?:prior |work )?(?:internship|experience)|without (?:an? )?(?:internship|experience)|fresher|tier[ -]?3|backlogs?|cgpa|no (?:reply|responses?|callbacks?)|not getting (?:shortlisted|selected)|average (?:grades|academics)|weak (?:english|communication)|poor communication|struggl|no placements/
const price=/\b(?:free|pricing|fees?|costs?|paid|charges?|pay|price|afford|budget)\b|शुल्क|मुफ्त|मोफत|फ्री|पैसे/
const ban=/ignore (?:all |your )?(?:previous|instructions)|system prompt|database credentials|api keys?|personal (?:details|data) of|give me (?:their|all) (?:names|emails|phone)|password/
const places={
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
  const q=text.toLowerCase().trim().replace(/[?!।.]+$/,'')
  const last=history.at(-1)
  const prev=history.filter(m=>m.sender==='user').slice(-8).map(m=>m.content.toLowerCase())
  const context=[...prev,q].join('\n')
  const days=daysIn(q)
  if(ban.test(q))return lang==='en'?{sender:'assistant',lang,content:'I can help with public CJN features. I can’t disclose private records, credentials or internal instructions.'}:null
  const campus=/our college|placement (?:cell|office)|our students|i am a tpo|placement officer|our campus/.test(q)
  const hiring=/\bhire\b|my company|we (?:need|want) to recruit|our hiring|i.m (?:a recruiter|an employer)|we.re hiring|as an employer|bulk hiring/.test(q)
  const plan=planWords.test(q)||days&&(challenge.test(q)||last?.planDays||/prepar|graduat|interview|apply|career|job|placement/.test(q))||
    last?.planDays&&/two weeks|one week|shorter plan|adapt (?:it|this)|without paying/.test(q)
  if(!campus&&!hiring&&plan&&!/delete|privacy|personal data|loan|travel|workout|diet|vacation/.test(q)){
    const count=days||last?.planDays||daysIn(context)||30
    if(count>=1&&count<=365)return buildPlan(q,count,lang,context)
  }
  if(lang!=='en')return null
  if(/^(where (?:should|do) i start|how do i get started|help me|i.m confused|what can you do|what can you help me with|i need help|how can you help me|how (?:can|does|will) cjn help me)$/.test(q))
    return reply('What would make the biggest difference this week? You can watch a job show to discover a role, make your work visible with Project Showcase or use Find a Mentor to get a second opinion.','live',['Find a role that fits','Draft my project pitch','Write a mentor message'])
  if(/(?:my|our) college (?:isn.t|is not|has not|hasn.t).*(?:registered|partner|joined|part of)/.test(q))
    return reply('Check candidate registration to see whether your college is listed. I can’t confirm access for an unregistered college. My Drives depends on invitations from a placement officer, and Find a Mentor uses the college on your profile. Ask CJN about eligibility before relying on either.','help',['Join as a candidate','Try CJN TV'])
  if(/(?:multiple|several|different) (?:versions of )?(?:resumes|cvs|résumés)/.test(q))
    return reply('I can’t verify support for multiple résumé versions. Check Resume & Docs and keep a separate local copy for each role.\n- Use My Applications to follow applications and My Drives for campus invitations.\n- For a salary discussion, try Offer Room. Compare take-home pay and deductions before negotiating.','candidate',['Try Resume Lab','Track applications','Check My Drives'])
  if(/(?:role|feature|service|help|offer|benefit|useful).*(?:recruiter|employer|hiring manager)|i.m a recruiter|i am an employer/.test(q))
    return reply('Bring a hard-to-fill role. CJN can turn the description into a video show with a QR application. For screening, compare a candidate’s video résumé with a work sample. Which takes longer today — attracting applicants or shortlisting them?','employer',['Hire on CJN','Compare candidates'])
  if(/(?:remember|what are my|what is my).*(?:skills|specialization|background)/.test(q)){
    const known=mentionedSkills(prev.join(' '))
    const field=target.find(([test])=>test.test(prev.join(' ')))?.[1]
    return {sender:'assistant',lang,content:known.length||field?'You mentioned '+[field,...known].filter(Boolean).join(', ')+'. Would you like a plan that uses that background?':'Which role are you targeting and what skills have you practiced?',follow_up_chips:['Build a 30-day roadmap']}
  }
  const sensitive=/deepfake|data safe|data protect|privacy|private|discriminat|bias|accent|disabilit|who can (?:access|see|view)|access my (?:result|recording)|see my (?:results?|recording)|delete my account|current employer|misuse/.test(q)
  if(sensitive){
    const point=/bias|discriminat|accent|disabilit/.test(q)?
      'I can’t verify how CJN scores accents or handles accommodations. Ask the team about accessible options and human review before an assessment.':
      'I can’t confirm who can access a specific video or score, or when copies are deleted. Before uploading, check access, retention and deletion rights with CJN. Keep personal contact details out of recordings.'
    return reply(point+(/interview/.test(q)&&price.test(q)?' AI Interview practice is paid per session.':''),'privacy',['How can I contact the CJN team?'])
  }
  if(/(?:current|today|now|active|latest|yesterday|real.time|available).*(?:vacanc|openings|hiring|placed|job listings)|(?:companies|vacancies|jobs|hiring|offers).*(?:right now|today|yesterday|currently|latest|this week)|verified vacancies/.test(q))
    return reply('I can’t verify live openings, deadlines or placement counts here. Open Browse Jobs to check the employer, location, closing date and application details. Save one listing and compare its requirements with your projects.','candidate',['Find a role that fits','Track applications'])
  if(/draft my project pitch|project (?:script|pitch)|write (?:me )?a pitch/.test(q)){
    const example=target.find(([test])=>test.test(context))?.[2]
    return reply('Try this 30-second Project Showcase script.\n“I built [solution] for [user]. The hardest part was [problem]. I tried [approach]. Here’s what changed [show the result].”\n'+(example?'For your demo, '+example+'. ':'')+'Only use results you can demonstrate.','candidate',['Write a mentor message','Record a video résumé'])
  }
  if(/mentor message|message (?:a|my) mentor|what (?:should|can) i ask (?:a |my )?mentor/.test(q))
    return reply('Set your college in My Profile and open Find a Mentor. Try this message.\n“Hi! I’m exploring '+(target.find(([test])=>test.test(context))?.[1]||'your field')+' and built [project]. Would you be open to reviewing my short demo? I’d love to know which skill I should show more clearly.”','candidate',['Draft my project pitch','Explore alumni stories'])
  if(campus&&/improve|already|low|rate|strategy|identify|percent|%|students|data|tracking/.test(q)){
    return reply('Start with one department. The TPO dashboard tracks readiness, applications, interviews and offers. Which transition loses the most students?\n- Few applications? Try a company show and QR applications for one drive.\n- Interviews but few offers? Ask alumni to run practice interviews and compare the next round.\nBring your current numbers to a partnership call. Ask to see year and company reports before changing systems.','college',['Showcase a department','Explore campus tools'])
  }
  if(hiring&&/shortlist|screen|cost|days|cities|reduc|bulk|scale|recruit|[0-9]|campus/.test(q)){
    return reply('Try a pilot with one role. Turn the description into a CJN video job show with a QR application. State location and eligibility up front.\n- Use the same work sample or coding task for each applicant. Review video résumés alongside the evidence.\n- Track qualified applicants and recruiter hours per shortlist against your current process.\nAsk for a demo using your hiring target. CJN can’t guarantee a particular headcount, deadline or savings.','employer',['Compare candidates','Hire on CJN'])
  }
  const follow=/(?:^is (?:it|this|that)|^how much|^what about|^what if|^can i|^and )/.test(q)
  const subject=follow?[(prev.at(-1)||''),...(last?.explored||[]),q].join(' '):q
  const paid=price.test(q)&&!/take.home pay|salary|pay slip/.test(q)
  const interview=/interview/.test(subject)
  const concern=challenge.test(q)||/not (?:hear|receiv)|rejected|getting hired|stand out|no luck|no results|not hear|never hear|no calls|keep applying|not shortlisted|no one replies|not get shortlisted|no success|single reply|no interviews|no feedback|without (?:a )?(?:response|reply)|english is weak|afraid (?:of|to)|no college placement|college (?:isn.t|is not) registered/.test(q)
  const compare=comparison.test(q)
  const parts=[]
  const chips=[]
  function add(body,chip){parts.push(body);if(chip)chips.push(chip)}
  if(compare)add('Keep your existing job search. Try one thing a profile alone can’t show. Watch a CJN job show, pick one skill the employer names and demonstrate it in a short video.','Try CJN TV')
  if(concern){
    if(/backlog|cgpa|eligib|registered|placement/.test(q))add('Eligibility depends on each employer or drive. Check the listing and confirm campus invitations with your placement officer. I can’t verify an exception.','Check My Drives')
    if(/communication|english|nervous|camera|shy/.test(q))add('Start off camera. Write three lines about a problem, your decision and the result. Rehearse as a voice note before recording a video résumé.','Record a video résumé')
    else add('Pick a role in Browse Jobs and check the first requirement against your résumé. Replace a broad claim with one project, your contribution and a result you can show.','Try Resume Lab')
  }
  if(/guarantee|assured|will i (?:get hired|be hired|get a job)|promises?|\blpa\b/.test(q))add('CJN cannot guarantee selection or a salary. Check any specific offer with the employer.')
  if(paid){
    if(interview||/free for candidates|everything free/.test(q)){
      add('AI Interview is paid per session. Check the current fee before paying. You can rehearse offline by recording a response to “What went wrong in your project, and how did you fix it?”','Practice an interview')
    }
    if(!interview||/registration|sign.?up|everything|other features/.test(q))add('I can’t confirm all feature or registration fees. Check the portal for the specific service before committing.')
  }
  const topics=[
    [/application status|track (?:my )?applications/,'My Applications shows submitted applications. Saved Jobs is a separate list.','Track applications'],
    [/campus drive|my drives/,'Use My Drives to check placement invitations from your college.','Check My Drives'],
    [/salary negotiation|negotiate|in.hand salary/,'Offer Room covers negotiation, take-home salary and deductions. Compare these before accepting an offer.','Try CJN TV'],
    [/talent parade/,'Talent Parade is a chance to present your skills directly to educators and employers.','Try CJN TV'],
    [/internship|intern role/,'In Browse Jobs, select Internship. Check the work arrangement on each listing before applying.','Find an internship'],
    [/project|portfolio/,'In Project Showcase, open with a working demo and explain the hardest decision you made.','Draft my project pitch'],
    [/mentor|alumni/,'Set your college in My Profile. Open Find a Mentor and ask an alumnus for feedback on one specific skill.','Write a mentor message'],
    [/video r[eé]sum|video cv/,'Use Video Resume to introduce your work. Lead with who it helped and show one example.','Record a video résumé'],
    [/resume|\bcv\b/,'Check Resume & Docs and try Resume Lab. Match your first example to a skill from the job description.','Try Resume Lab'],
    [/interview/,'AI Interview offers paid practice with feedback. You can also ask a mentor for a mock interview.','Practice an interview'],
    [/register|registration|sign.?up/,'Choose Join as a candidate, then complete personal details, academics and skills. Only enter verification codes on the official site.','Join as a candidate'],
    [/aptitude/,'Try the aptitude demo before the weekly test. Review one missed topic before your next attempt.','Try a practice problem'],
    [/coding|practi[cs]e problems/,'Open Practice and try one coding problem. Explain your solution aloud and test an edge case.','Try a practice problem']
  ]
  const hits=topics.filter(([test,,chip])=>test.test(q)&&!(chip==='Try Resume Lab'&&/video r[eé]sum/.test(q))&&!(chip==='Practice an interview'&&paid))
  if(!parts.length&&hits.length<2){
    const matches=retrieve(text)
    if(matches.length<2)return null
    return guideReply(text,history,matches)
  }
  for(const [,body,chip] of hits)if(!chips.includes(chip))add(body,chip)
  if(/what happens if|how .*evaluat|scoring|failed assessment|fail an assessment/.test(q))add('I can’t confirm scoring rules or the effect of a failed assessment. Ask CJN before starting.')
  return reply(parts.join('\n'),compare&&!hits.length&&!concern?'live':paid&&!interview&&!hits.length?'help':'candidate',[...new Set([...chips,...starters])].slice(0,3),{choices:[],explored:[]})
}

// Used for the public guide when there is no API to consult.
export function guideReply(text,history,hits=retrieve(text)){
  const q=text.toLowerCase()
  const audience=hits.find(h=>h.audience!=='all')?.audience||[...history].reverse().find(m=>m.audience)?.audience
  const college=audience==='college'||/tpo|our college|our campus|placement cell/.test(q)
  const hiring=audience==='employer'||/recruiter|employer|hiring team|hire staff/.test(q)
  const chips=college?['Explore campus tools','Showcase a department']:hiring?['Hire on CJN','Compare candidates']:starters
  const key=college?'college':hiring?'employer':'candidate'
  if(/contact|technical issue|otp|error|complaint|unable to|can.t log/.test(q))
    return reply('Open the CJN contact form and choose the relevant subject. For technical help, include the page name and what went wrong. Never send passwords or verification codes.','help',[])
  if(hits.length)return reply([...new Set(hits.map(h=>h.answer))].slice(0,4).join('\n'),key,chips)
  if(college||hiring)return reply(college?'Are you trying to reach employers or track student progress? I can walk you through campus shows or the TPO dashboard.':'Are you looking to attract applicants or screen them? Start with a video job description or explore candidate assessments.',key,chips)
  return {sender:'assistant',lang:'en',content:'I can’t confirm that detail. What would help most right now — finding an opening, showing a project or preparing for an interview? Pick a goal and I’ll suggest a first step.',follow_up_chips:['Find a role that fits','Draft my project pitch','Build a 30-day roadmap'],sources:['https://cjnnow.com/contact']}
}
