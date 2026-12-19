import data from './manual.json' with {type:'json'}
// Audience is the person asking. An employer mentioned as a reader or a
// college's recruiting partner is not necessarily the speaker.
export function speaker(q,history){
  if(/\b(our (college|campus|students|university|institute|placement)|placement (cell|office|officer|head)|tpo(?! showcase)\b|we (run|manage) (a )?(college|university)|as a college|attract (more )?(recruiters|employers)|placement rate)\b|हमारे कॉलेज|आमच्या महाविद्यालय/.test(q)) return 'college'
  if(/\b(our (company|vacanc\w*|hiring|recruit\w*)|my company|hr manager|i am (?:a recruiter|an employer)|bulk hiring|we.re hiring|hire (?:\d+|freshers|talent|candidates|graduates)|we (?:are |need to |want to )?(?:hire|recruit|hiring)|as an employer|i.m (?:a recruiter|an employer)|screen (?:applicants|candidates)|for employers|help (?:an? )?(?:employer|recruiter)s?|employer services)\b/.test(q))return 'employer'
  if(/\b(my (?:resume|project|cv|skills|college|profile)|job seeker|i (?:am|was) a student|i.m a (?:student|fresher)|applying|i.ve applied|i applied|my chances|looking for (?:a |an )?(?:job|internship))\b/.test(q))return 'candidate'
  if(/^(and |what about|how (?:about|much)|can we|what if|how do we|is (?:it|that)|which of|then |what next)/.test(q))
    return history.at(-1)?.audience
}

const overview=/what (?:is|exactly is) cjn\b|what does cjn (?:do|stand for)|what.s cjn|explain cjn|introduce cjn|tell me about cjn|how (?:it|does (?:it|cjn)) work/
const audiences=/who (?:all |else )?(?:can (?:use|join|register|benefit)|uses|is|benefits|should|does)|who.s it for|intended for|target audience|suitable for whom/
const confidential=/deepfake|secur(?:e|ity)|safety|data safe|data protect|privacy|private|personal (?:info|details|data)|who (?:can|will|gets to) (?:access|see|view|watch|download)|access my (?:result|recording)|see my (?:results?|recording)|delete my account|current employer|misuse|retention|confidential|गोपनीय|सुरक्ष/
const signup=/register|registration|sign[ -]?up|create (?:my |an? )?account|how (?:do|can) i join|पंजीकरण|नोंदणी/
const guarantees=/guarantee|assured|promises?|\blpa\b|will i (?:get hired|be hired|get a job)|हमी|गारंटी/
const money=/\b(free|pricing|fees?|costs?|paid|charges?|price|afford|budget|how much|payment|pay for)\b|शुल्क|मुफ्त|मोफत|फ्री|पैसे/
const comparison=new RegExp(data.comparison+'|other (?:job )?(?:sites|portals|platforms)|why (?:should .*?|use |choose |join )cjn|convince me|worth (?:it|joining)|what makes (?:you|it|cjn) different')
const explicitAI=/\bai[- ]?(?:mock )?interview|interview (?:with|using) ai|एआई इंटरव्यू/
const genericInterest=/\b(cjn|platform|service|features?|registration|candidate|joining|everything|sign up)\b/
const audienceChips={
  college:['Showcase a department','Explore campus tools'],
  employer:['Compare candidates','Hire on CJN'],
  candidate:['Draft my project pitch','Write a mentor message','Build a 30-day roadmap'],
  live:['Try CJN TV','Show a project','Explore campus tools'],
  privacy:['How can I contact the CJN team?','Join as a candidate'],
  help:[]
}

// Every item has a stable subject key. Multiple answers may point to the
// same action. Deduplicate only the actions after assembling the response.
const candidateTopics=[
  ['resume',/resume lab|resume & docs|improve (?:my )?(?:cv|resume)/,'Resume Lab','Pick one requirement from the job description. Replace “worked on a project” with what you built and who used it.','Try Resume Lab'],
  ['video',/video (?:resume|cv)|video profile/,'Video Resume','Open with a 20-second explanation of a problem you solved. Give the recruiter a reason to watch the demo.','Record a video résumé'],
  ['talent',/talent parade/,'Talent Parade','Present one skill to employers and teachers. Ask which part needs stronger evidence.','Try CJN TV'],
  ['project',/projects?|portfolio|show my work/,'Project Showcase','Show your working project on video, explain one decision you made and show the result.','Draft my project pitch'],
  ['mentor',/mentors?|mentorship|mentoring|alumni guidance/,'Find a Mentor','Set your college in My Profile. Ask an alumnus in your field for feedback on one specific skill.','Write a mentor message'],
  ['mock',/mock interviews?|practice with (?:a )?(?:mentor|alumnus)/,'Mock interviews','Ask an alumni mentor to run a practice round. Bring a role description and rehearse your hardest question.','Write a mentor message'],
  ['aptitude',/aptitude|reasoning test/,'Aptitude','Try the demo before the weekly test. Review a missed topic before trying again.','Try a practice problem'],
  ['coding',/coding (?:practice|questions?|problems?|tests?|assessments?)|practi[cs]e coding|programming problems/,'Coding','Open Practice, solve one problem and explain how you handled an edge case.','Try a practice problem'],
  ['discussion',/group discussions?|\bgds?\b/,'Group discussion','Join from home or college. Employers can watch live or recorded rounds. Practice building on another speaker’s point.','Try CJN TV'],
  ['intern',/internships?|intern roles?/,'Internships','Choose Internship in Browse Jobs and check location and eligibility before applying.','Find an internship'],
  ['applications',/application status|track (?:my )?applications|my applications/,'Applications','My Applications lists submitted applications. A saved job still needs an application.','Track applications'],
  ['drives',/campus drives?|my drives|placement drives?/,'My Drives','Check which campus drives your placement officer invited you to.','Check My Drives'],
  ['salary',/salary negotiation|negotiate|in.hand salary|take.home|offer room/,'Offer Room','Compare take-home pay and deductions, then use the negotiation videos to prepare your questions.','Try CJN TV'],
  ['shark',/shark tank/,'Shark Tank for Placement','Pitch your fit for a role to an employer panel and answer their questions. An offer is possible, never assured.','Try CJN TV']
]

export function compose(q,history,{role,concern,retrieve,plan}){
  const previous=history.at(-1)
  const follow=/^(?:is (?:it|that|this)|how much|which of|what about|and |does it|can i do it)/.test(q)
  const entries=new Map()
  function add(id,title,body,chip){
    if(!entries.has(id))entries.set(id,{title,body,chip})
  }
  const privacy=confidential.test(q)
  const registration=signup.test(q)
  const fee=money.test(q)
  const compare=comparison.test(q)
  const campus=role==='college', hiring=role==='employer'
  const org=campus||hiring
  const needsAI=explicitAI.test(q)||follow&&fee&&!registration&&!privacy&&!org&&previous?.explored?.includes('interview')
  const clauses=q.split(/\s*(?:[?;!\n]|,(?!\d)|\b(?:and|also|plus|as well as)\b)\s*/).filter(Boolean)
  const intro=overview.test(q)||audiences.test(q)||compare
  const securityOnly=part=>confidential.test(part)||/^(?:my )?(?:videos?|video resumes?|recordings?|personal details)$/.test(part)&&privacy
  if(intro&&q!=="what is cjn"){
    add('overview','CJN','Continuous Job Network is a 24/7 video channel for careers. Watch a job show and scan its QR code to see the next step, such as an application or assessment.','Try CJN TV')
    if(audiences.test(q)||overview.test(q))add('audience','Who uses it','Students and job seekers can show their work, employers can present roles, colleges can run drives, and alumni can mentor candidates.')
    if(compare&&/coursera|udemy|learning|courses?/.test(q))add('learning','Use what you learned','Try a coding or aptitude exercise in Practice, then use Find a Mentor to ask for feedback on your solution.','Find a mentor')
    if(compare)add('difference','Why try it','Pick a role in Browse Jobs and find one skill the employer wants. Show that skill in a video résumé or a Project Showcase demo. For example, if the role calls for Python, walk through a bug you fixed and show the result.','Show a project')
  }
  if(/contact (?:the )?(?:cjn|team|support)|technical issue|complaint|can.t log in/.test(q))
    add('help','Support','Open the CJN contact form and describe the page and issue. Never send a password or verification code.')
  if(privacy)add('privacy','Privacy','CJN publishes a privacy policy and a data request process. I can’t verify who can download your video, how long copies remain or whether a particular employer can see it. Check visibility and retention before uploading.','How can I contact the CJN team?')
  if(/bias|discriminat|accent|disabilit/.test(q))add('bias','Accessibility','I can’t verify scoring fairness or accommodations. Ask CJN about human review and accessible options before an assessment.')
  if(guarantees.test(q))add('guarantee','Placement','CJN cannot guarantee selection or a salary. Verify offers directly with the employer.')
  const unavailable=/(?:my|our) college (?:isn.t|is not|has not|hasn.t).*(?:registered|partner|joined|part of)/.test(q)
  if(unavailable)add('access','College access','Check whether your college is listed during registration. My Drives depends on invitations from a placement officer. Ask CJN about eligibility before relying on campus services.')
  if(/(?:current|today|now|active|latest|yesterday|real.time|available).*(?:vacanc|openings|hiring|placed|job listings)|(?:companies|vacancies|jobs|hiring|offers).*(?:right now|today|yesterday|currently|latest|this week)|verified vacancies/.test(q))
    add('current','Live availability','I can’t verify live openings, deadlines or placement counts here. Check the employer, closing date and eligibility in Browse Jobs.','Find a role that fits')
  if(campus&&!unavailable){
    const rate=q.match(/(\d{1,3})\s*%\s*(?:placement|placed)/)?.[1]
    add('campus','Placement planning',rate?'With your reported '+rate+'% placement rate, start by finding where students drop out of the process.':'Start with one department and compare applications, interviews and offers for the last drive.','Explore campus tools')
    add('department','Attract employers','Use a College Infomercial to show a lab or student project. In TPO Showcase, explain how the department prepares students for that role.','Showcase a department')
    add('drives','Campus drives','Use the placement office to maintain an employer roster, organize a drive and invite eligible students. They can check My Drives.')
    add('readiness','TPO dashboard','Track readiness and results by stage. If interviews rarely lead to offers, try alumni mock interviews and compare the next cohort.')
  }else if(hiring){
    const count=q.match(/hire\s+([\d,]+)\s+(?:freshers|people|graduates|candidates)/)?.[1]
    const days=q.match(/(\d+)[ -]days?/)?.[1]
    const goal=count?'For '+count+' hires'+(days?' in '+days+' days':'')+', start with one role. ':''
    add('employer','Advertise',goal+'Turn a job description into a video job show with a QR application. State location and essential skills up front.','Hire on CJN')
    if(/post|list|advertise|publish/.test(q))add('posting','Publish','In the Employer portal open Jobs → + Post. Enter the role, type, location, salary, vacancies, description and skills. Set eligibility if needed, then click Post Job and open Pipeline.')
    add('screen','Screen and assess','Compare video résumés against the same criteria. Use AI interviews or coding assessments and have a recruiter review the shortlist.','Compare candidates')
    add('cost','Measure results','Compare recruiter hours and cost per qualified applicant with the last campaign. Hiring volume, timing and savings aren’t guaranteed.')
  }
  if(registration&&!org&&!unavailable)add('signup','Register','Choose Join as a candidate. Complete personal details, academics and skills, then open Browse Jobs. Enter verification codes only on the official CJN site.','Join as a candidate')
  if(!org&&(needsAI||/interview preparation|prepare for interviews/.test(q)||fee&&genericInterest.test(q))){
    add('interview','AI practice','AI Interview is paid per session and gives feedback. Choose a domain and difficulty, then check the fee before paying.','Practice an interview')
  }
  if(fee&&(!needsAI||genericInterest.test(q)||/coding|aptitude|mock|group discussion|which of/.test(q))){
    if(org)add('pricing','Pricing','Ask CJN for a quote covering the services and volume you need.')
    else add('pricing','Other fees','I can’t confirm which other services are free. Check each feature before enrolling. To practise without spending, record a response on your phone.')
  }
  if(!org){
    const eligible=clauses.filter(part=>!securityOnly(part))
    const multiple=/multiple|several|different versions/.test(q)&&/resumes|cvs|versions of (?:my )?resume/.test(q)
    if(multiple)add('versions','Résumé versions','I can’t verify support for multiple résumé versions. Keep separate local copies and check Resume & Docs.')
    if(concern&&!privacy&&!plan){
      if(/backlog|cgpa|eligib|placement/.test(q))add('eligibility','Eligibility','Each employer sets eligibility. Confirm exceptions with the placement officer before applying.')
      if(/communication|english|nervous|camera|shy/.test(q))add('practice','Confidence','Start off camera. Record a voice note describing a problem, your decision and the result.')
      else add('fit','Getting noticed','Pick a role in Browse Jobs. Choose one requirement and use the same real example across your résumé, video and pitch.','Try Resume Lab')
    }
    for(const [id,pattern,title,body,chip] of candidateTopics){
      if(plan&&(['project','mentor','applications'].includes(id)||id==='intern'&&/no internship|without an internship/.test(q)))continue
      if(eligible.some(part=>pattern.test(part)))add(id,title,body,chip)
    }
    if(/how .*evaluat|scoring|fail(?:ed)? (?:an? )?assessment/.test(q))
      add('scores','Assessment rules','I can’t confirm scoring rules or what happens after a failed assessment. Check with CJN before starting.')
  }
  // Retrieve specific additional questions even when another clause already
  // has a curated answer. Avoid using incidental nouns as FAQ lookups.
  if(entries.size){
    for(const part of clauses){
      if(!/^(what|how|where|when|can|does|do|which|explain|tell me)/.test(part))continue
      if(/contact|complaint|technical issue/.test(part))continue
      if([confidential,signup,guarantees,money,comparison,overview,audiences,explicitAI].some(re=>re.test(part)))continue
      if(candidateTopics.some(([,re])=>re.test(part))&&!/how many|how long|what does .* mean/.test(part))continue
      for(const row of retrieve(part)){
        if(!role||row.audience==='all'||row.audience===role)add(row.question,'CJN guide',row.answer)
      }
    }
  }
  if(plan){
    for(const key of ['guarantee','interview'])entries.delete(key)
    if(!entries.size)return plan
    if(!privacy&&!registration&&!entries.has('help'))return {...plan,content:plan.content+'\n'+[...entries.values()].map(e=>e.body).join('\n')}
  }
  const priority=['help','current','access','privacy','pricing','bias','guarantee','interview','signup','fit','eligibility','practice','versions','scores']
  if(!org&&!plan&&entries.size<2&&!priority.some(id=>entries.has(id)))return null
  const topicIds=[...entries.keys()]
  let destination='candidate'
  if(privacy||entries.has('bias'))destination='privacy'
  else if(unavailable||entries.has('help'))destination='help'
  else if(org)destination=role
  else if(registration)destination='signup'
  else if(intro)destination='live'
  else if(entries.has('pricing')&&!needsAI)destination='help'
  const labels=new Set([...entries.values()].map(e=>e.chip).filter(Boolean))
  const primary=org?role:destination==='signup'?'candidate':destination
  const chips=org||privacy||primary==='help'?audienceChips[primary]:[...new Set([...labels,...audienceChips[primary]])].slice(0,3)
  const lines=[...entries.values()].map(({title,body})=>title+' · '+body)
  if(plan)lines.push(plan.content)
  return {lines,destination,chips,topicIds,role:role||'candidate'}
}
