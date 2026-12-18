import {test,expect} from '@playwright/test'
import {discover} from '../src/discovery.js'
import {manualReply} from '../src/manual.js'

test('public workflows and personal follow-ups on mobile',async({page})=>{
  await page.setViewportSize({width:375,height:770})
  await page.goto((process.env.DEMO_URL||'/')+'?widget=1')
  const input=page.getByLabel('Ask CJN',{exact:true})
  for(const [q,terms,path] of [
    ['How will CJN be useful to me as a student?',['Browse Jobs','Practice','Find a Mentor','My Applications'],'candidate-login'],
    ['How can my company list a job opening?',['Jobs → + Post','salary','eligibility','Post Job','Pipeline'],'employer-login'],
    ['Does CJN show job statistics?',['Yes','shortlists','active jobs','Placement Stats'],'/'],
    ['My skills are HTML and CSS. What new should I learn?',['web development','JavaScript','React'],'candidate-login'],
    ['Which feature should I use?',['My Projects','job search page','Project Showcase'],'candidate-login'],
    ['As an alum, how can I post a job?',['Jobs I’ve posted'],'alumni-login'],
    ['How can our TPO invite alumni for guest lectures?',['Post & notify alumni','View interested'],'school-admin-login']
  ]){
    await input.fill(q)
    await input.press('Enter')
    const answer=page.locator('main > div:not(:empty)').last()
    for(const t of terms)await expect(answer,q).toContainText(t)
    await expect(answer).not.toContainText('contact the CJN team')
    await expect(answer.locator('a').first()).toHaveAttribute('href','https://cjnnow.com/'+(path==='/'?'':path))
    await expect(answer.locator('details,summary')).toHaveCount(0)
    await expect(page.locator('main')).not.toContainText(/CJN guide sources|October 2026 manuals|Learn more:/i)
    expect(await page.evaluate(()=>document.body.scrollWidth)).toBeLessThanOrEqual(375)
  }
})

test('intent boundaries and paraphrases',()=>{
  for(const [q,term] of [
    ['What can undergrads gain from this platform?', 'My Applications'],
    ['How can we advertise vacant positions?', '+ Post'],
    ['Are there hiring metrics for my company?', 'Dashboard'],
    ['How do I upload a project video?', 'YouTube'],
    ['Can I convert graduates into alumni?', 'CSV'],
    ['I know Python and SQL. What new should I learn?', 'Power BI'],
    ['What should I learn with React and TypeScript?', 'web development'],
    ['What do you recommend for a career in digital marketing?', 'campaign'],
  ])expect(discover(q,'en',[])?.content,q).toContain(term)
  const prior=[{sender:'user',content:'I know SEO and digital marketing'}]
  expect(manualReply('What should I learn with HTML and CSS?',prior).content).toContain('JavaScript')
  expect(manualReply('Show me a list of available jobs')).toBeUndefined()
  expect(manualReply('How can employers reach students?')?.explored).not.toContain('student')
})

test('translated workflow guidance and retrieval beyond named questions',()=>{
  expect(discover('विद्यार्थ्यांना CJN चा काय फायदा होतो?', 'mr', []).content).toContain('My Projects')
  expect(discover('नौकरी की पोस्ट कैसे डालें?', 'hi', []).content).toContain('+ Post')
  expect(discover('नोकरीची आकडेवारी दिसते का?', 'mr', []).content).toContain('Placement Stats')
  expect(manualReply('How do I upload a demo video with tech stack and links?').content).toContain('YouTube')
  expect(manualReply('What new should I learn?').content).toContain('two skills')
})
