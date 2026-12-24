import {test,expect} from '@playwright/test'
import {discover} from '../src/discovery.js'

const cases=[
  ['What is CJN, how does it work, who can use it, and why should I choose it when I already use LinkedIn, Naukri and Indeed?',
    ['Continuous Job Network','QR code','job seekers','employers','colleges','Browse Jobs','Project Showcase'],'live'],
  ["I'm a final-year AI engineering student with Python and SQL skills, no internship experience and weak communication skills. I have 30 days before graduation. Can you create a personalized career roadmap and recommend relevant CJN features?",
    ['AI roles','Python + SQL','30-day roadmap','Find a Mentor','Day 23–30'],'candidate-login'],
  ["I've applied to 50 companies without receiving any interview calls. How can Resume Lab, AI Video Resume, Talent Parade and Project Showcase help me stand out to recruiters?",
    ['Resume Lab','Video Resume','Talent Parade','Project Showcase'],'candidate-login'],
  ['How can I prepare for interviews using CJN? Explain AI interviews, mock interviews, coding practice, aptitude tests, group discussions and alumni mentorship. Which of these services are free?',
    ['paid per session','Mock interviews','Coding','Aptitude','Group discussion','Find a Mentor','other services are free'],'candidate-login'],
  ["I'm an HR manager looking to hire 100 freshers within 30 days. How can CJN help me advertise vacancies, screen candidates, conduct assessments and reduce recruitment costs?",
    ['100 hires in 30 days','QR application','assessments','cost per qualified applicant'],'for-employers'],
  ['Our college has 1,000 students but only a 40% placement rate. How can CJN help us attract employers, conduct campus drives, monitor student readiness and improve placement outcomes?',
    ['40%','TPO dashboard','Campus drives','Attract employers','readiness'],'for-colleges'],
  ['Is CJN completely free, how secure are my personal details and video resumes, does CJN guarantee job placement, and how can I register and start exploring the platform?',
    ['privacy policy','video','cannot guarantee','Register','other services are free','paid per session'],'privacy']
]

test('seven multi-part questions in one widget session',async({page})=>{
  await page.goto((process.env.DEMO_URL||'/')+'?widget=1')
  const input=page.getByLabel('Ask CJN',{exact:true})
  for(const [question,topics,path] of cases){
    await input.fill(question)
    await input.press('Enter')
    const answer=page.locator('main > div:not(:empty)').last()
    for(const topic of topics)await expect(answer,question).toContainText(topic)
    await expect(answer.locator('a[href="https://cjnnow.com/'+path+'"]').first()).toBeVisible()
    if(path==='privacy'){
      await expect(answer).not.toContainText('20-second')
      await expect(answer.locator('a[href$="/candidate-register"]')).toBeVisible()
    }
  }
})
test('role changes and paraphrases in reverse order',()=>{
  const history=[]
  for(const [q,topics,path] of [...cases].reverse()){
    const r=discover(q,'en',history)
    for(const term of topics)expect(r.content).toContain(term)
    expect(r.cta.url).toMatch(new RegExp(path+'$'))
    history.push({sender:'user',content:q},r)
  }
  for(const [q,path] of [
    ['How can our placement cell bring more recruiters to campus?','for-colleges'],
    ['How can my projects and video résumé help me impress an employer?','candidate-login'],
    ['We want to recruit graduates from a college. Can we screen candidates?','for-employers'],
    ['Who can view my recording and what does registration cost?','privacy']
  ])expect(discover(q,'en',history).cta.url).toContain(path)
})

test('a next step does not obscure a factual question',()=>{
  const answer=discover('What is Salary Ladder and how do I register?', 'en', [])
  expect(answer.content).toMatch(/promotions/)
  expect(answer.cta.url).toMatch(/candidate-register$/)
  const facts=discover('What does in-hand salary mean and how many judges are in Shark Tank for Placement?', 'en', [])
  expect(facts.content).toContain('three judges')
  expect(facts.content).toContain('each month')
})
