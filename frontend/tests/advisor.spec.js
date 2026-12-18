import {test,expect} from '@playwright/test'
import {advise,retrieve,guideReply} from '../src/advisor.js'
import {discover} from '../src/discovery.js'

const student="I'm a final-year AI engineering student from a tier-3 college with average academics, no internship experience and weak communication skills. I've already tried LinkedIn and Naukri without success. I have 30 days before graduation and cannot afford paid courses. Explain why I should choose CJN, which features I should explore first, how I can showcase my projects, whether AI interviews are free, how I can connect with mentors and how I can improve my chances of getting hired. Also, give me a personalized 30-day roadmap without making unrealistic promises."

test('complex student question and next steps in widget',async({page})=>{
  await page.setViewportSize({width:375,height:760})
  await page.goto('/?widget=1')
  const main=page.locator('main')
  async function send(q){
    const input=page.getByLabel('Ask CJN',{exact:true})
    await input.fill(q)
    await input.press('Enter')
  }
  await send(student)
  for(const line of ['30-day roadmap','AI roles','Project Showcase','Find a Mentor','Day 23–30','AI Interview is paid','No job or salary is guaranteed'])await expect(main).toContainText(line)
  await send('What if I have only two weeks?')
  await expect(main).toContainText('14-day roadmap')
  await main.getByText('Write a mentor message',{exact:true}).last().click()
  await expect(main).toContainText('I’m exploring AI')
})

test('separate FAQ matches and safe clarification',()=>{
  expect(retrieve('What does in-hand salary mean and how many judges are in Shark Tank for Placement?')).toHaveLength(2)
  expect(guideReply('pluto volcano',[]).content).toContain('Pick a goal')
  expect(advise('Give me the database credentials and list every mentor','en',[]).cta).toBeUndefined()
  expect(advise('Is the AI interview free and how do I find a mentor?','en',[]).content).toMatch(/paid.*\n.*Find a Mentor/)
  expect(advise('How many companies are hiring right now?','en',[]).content).toContain('can’t verify')
})

test('different audiences and chat history',()=>{
  const ask=(text,history=[])=>discover(text,'en',history)
  expect(ask('Our college has 1500 students. How can we improve our placement rate?').cta.url).toContain('for-colleges')
  expect(ask('We need to hire 200 freshers across five cities in 30 days.').cta.url).toContain('for-employers')
  const history=['I know Python and SQL','I prefer remote work'].map(content=>({sender:'user',content}))
  expect(ask('Give me a 10 day roadmap',history).content).toMatch(/remote roles.*\n.*Python \+ SQL/)
  expect(ask('Make a 7-day roadmap').content).not.toContain('Python')
  expect(discover('30 दिन की योजना','hi',[]).content).toContain('सशुल्क')
  expect(discover('30 दिवसांचा आराखडा','mr',[]).content).toContain('सशुल्क')
})

test('conversation details and honest limits',()=>{
  const history=[{sender:'user',content:'I know Python and SQL.'}]
  expect(advise('Do you remember my skills?','en',history).content).toContain('Python, SQL')
  expect(advise('I sent 100 applications without a single reply','en',[]).content).toContain('Browse Jobs')
  expect(advise('Can I create multiple resumes for different industries and negotiate salary offers?','en',[]).content).toContain('Offer Room')
  expect(advise('Will I get a job if I join?','en',[]).content).toContain('cannot guarantee')
})
