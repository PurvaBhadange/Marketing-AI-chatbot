import data from './manual.json' with {type:'json'}
import trails from './trails.json' with {type:'json'}

const activities = [
  ['data analysis','Analysing numbers','आँकड़े समझना','आकडे समजून घेणे'],
  ['web development','Building websites','वेबसाइट बनाना','वेबसाइट बनवणे'],
  ['communication','Helping people','लोगों की मदद करना','लोकांना मदत करणे']
]
const prompt = [
  'What kind of work would you enjoy?\n- Finding patterns in sales figures → Data Analyst Intern\n- Building a website → Junior Web Developer\n- Helping customers solve problems → Customer Support Associate\nPick one or tell me what you know and enjoy. For example, “I know Python and Excel and like making charts.”',
  'आपको कौन सा काम पसंद है?\n- बिक्री के आँकड़े समझना → Data Analyst Intern\n- वेबसाइट बनाना → Junior Web Developer\n- ग्राहकों की मदद → Customer Support Associate\nएक विकल्प चुनें या अपने कौशल और रुचि बताएं।',
  'तुम्हाला कोणते काम आवडते?\n- विक्रीचे आकडे समजून घेणे → Data Analyst Intern\n- वेबसाइट बनवणे → Junior Web Developer\n- ग्राहकांना मदत करणे → Customer Support Associate\nएक पर्याय निवडा किंवा तुमची कौशल्ये आणि आवड सांगा.'
]
const tracks = data.tracks.map(([name,goal,skills,example])=>({
  name,goal:new RegExp('\\b(?:'+goal+')\\b','i'),skills:skills.split(','),example
}))
function match(text){
  const profile=text.toLowerCase().replace(/[-/]/g,' ').replace(/\bai ml\b/g,'aiml')
    .replace(/\b(?:no|without|don't know|do not know|never used) (?:any )?\w+/g,'')
  const activity=activities.find(row=>row.slice(1).some(label=>label.toLowerCase()===profile))
  return tracks.map(track=>{
    const known=track.skills.filter(skill=>new RegExp('\\b'+skill.replace('-',' ')+'\\b','i').test(profile))
    const goal=activity?.[0]===track.name||track.goal.test(profile)||
      (track.name==='web development'&&/websites?|web pages?/.test(profile))||
      (track.name==='communication'&&/helping (people|customers)|customer support/.test(profile))||
      (track.name==='data analysis'&&/charts?|spreadsheets?|numbers/.test(profile))
    return {...track,known,score:(goal?20:0)+known.length}
  }).filter(t=>t.score).sort((a,b)=>b.score-a.score)[0]
}

export function roleFit(q,lang,i,history,declined){
  const start=trails.jobs.labels.some(label=>label.toLowerCase()===q)||
    /^(?:help me )?find (?:me )?a (?:job|role) that (?:fits|suits|matches)(?: me| my skills)?$|^(?:which|what) (?:jobs?|roles?) (?:would )?(?:fit|suit|match)s? (?:me|my skills)$/.test(q)
  const last=history.at(-1)
  const choice=activities.some(row=>row.slice(1).some(label=>label.toLowerCase()===q))
  if(!start&&!choice&&(!last?.awaitingSkills||/[?]|\b(?:how|why|where|when|fees?|cost|guarantee|hire|employer|tpo|roadmap|mentor|login|register|interview|resume|instead)\b/.test(q)))return
  const reply={sender:'assistant',lang,audience:'candidate',explored:['jobs']}
  const recent=history.filter(m=>m.sender==='user').slice(-6).reverse()
  const best=start?recent.filter(m=>!/employer|our college|hiring|\btpo\b/i.test(m.content))
    .map(m=>match(m.content)).find(Boolean):match(q)
  if(!best){
    if(!start&&!/^(?:i (?:know|like|enjoy|have|am good at)|my skills|no experience|not sure|i don't know|i’m not sure)/.test(q))return
    if(!start&&lang==='en')return {...reply,awaitingSkills:true,
      content:'Which task sounds most interesting? You can try one without prior experience.\n- Compare two months of sales and explain what changed.\n- Make a page that filters jobs by city.\n- Explain how to apply for a job to a first-time applicant.',
      follow_up_chips:declined?[]:activities.map(row=>row[1])}
    return {...reply,awaitingSkills:true,content:prompt[i],follow_up_chips:declined?[]:activities.map(row=>row[i+1])}
  }
  const titles=data.roleSearch[best.name]
  const next=best.skills.find(s=>!best.known.includes(s))
  const basis=best.known.join(' and ')||best.name
  const content=[
    'Roles to explore · '+titles+'\nWhy they fit · '+(best.known.length?'You can use '+basis+' to ':'In '+best.name+', you could ')+best.example+'.\nTry it on CJN · '+(next?'Practise '+next+' with that task. ':'')+'Add a short demo in My Projects, then search these titles in Browse Jobs and check eligibility.',
    'संभावित पद · '+titles+'\nआपकी रुचि या कौशल · '+basis+'\nअगला कदम · '+(next?next+' का अभ्यास करें। ':'')+'My Projects में काम का छोटा डेमो डालें। Browse Jobs में इन पदों की पात्रता देखें।',
    'सुचवलेली पदे · '+titles+'\nआवड किंवा कौशल्ये · '+basis+'\nपुढचे पाऊल · '+(next?next+' चा सराव करा. ':'')+'My Projects मध्ये कामाचा छोटा डेमो जोडा. Browse Jobs मध्ये या पदांची पात्रता तपासा.'
  ][i]
  return {...reply,content,follow_up_chips:declined?[]:['project','mentor','intern'].map(id=>trails[id].labels[i])}
}
