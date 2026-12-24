import {test,expect} from '@playwright/test'

test('CJN-only suggestions through career advice, comparison and roadmap',async({page})=>{
  await page.goto((process.env.DEMO_URL||'/')+'?widget=1&v=cjnfocus1')
  const input=page.getByLabel('Ask CJN',{exact:true})
  for(const [question,topics] of [
    ['I am a final year student of CSE what skills should I learn',['SQL','Git','Practice']],
    ['why should I use CJN when I have naukri, indeed, and for learning I have coursera',['Practice','Browse Jobs','Project Showcase']],
    ['I know python , C++ , AIML and Data science what kind of job should I search for',['Machine Learning Intern','Junior Data Analyst']],
    ['I already use LinkedIn. Build a 30-day roadmap',['30-day roadmap','Browse Jobs']],
    ['Make it a 14-day roadmap',['14-day roadmap','Project Showcase']]
  ]){
    await input.fill(question)
    await input.press('Enter')
    const bubble=page.locator('main > div:not(:empty)').last()
    for(const term of topics)await expect(bubble,question).toContainText(term)
    await expect(bubble).not.toContainText(/linkedin|naukri|indeed|coursera|other job sites/i)
    await expect(bubble.locator('a:not([href^="https://cjnnow.com/"])')).toHaveCount(0)
  }
})
