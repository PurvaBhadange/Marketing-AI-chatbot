import {test,expect} from '@playwright/test'
import {discover} from '../src/discovery.js'

test('TPO outreach, draft and role change',async({page})=>{
  await page.goto((process.env.DEMO_URL||'/')+'?widget=1&v=outreach2')
  const input=page.getByLabel('Ask CJN',{exact:true})
  const reply=page.locator('main > div:not(:empty)').last()
  for(const [q,term,path] of [
    ['I am The TPO I have to interact with employer can you help me with that','Company Records','school-admin-login'],
    ['Draft an employer email','Subject','school-admin-login'],
    ['I am an employer. How do I post a job?','Post Job','employer-login']
  ]){
    if(q.startsWith('Draft'))await reply.getByRole('button',{name:q}).click()
    else {await input.fill(q);await input.press('Enter')}
    await expect(reply).toContainText(term)
    await expect(reply.locator('a').first()).toHaveAttribute('href','https://cjnnow.com/'+path)
    if(path==='school-admin-login')await expect(reply).not.toContainText('Jobs → + Post')
  }
})

test('speaker and recipient are distinct',()=>{
  for(const q of ['As a placement officer I need to reach out to HR','Our college wants to connect with recruiters','How can a TPO invite companies?'])
    expect(discover(q,'en',[]).explored,q).toContain('outreach')
  expect(discover('I am an employer and want to contact the TPO','en',[]).explored).toContain('contactTpo')
})
