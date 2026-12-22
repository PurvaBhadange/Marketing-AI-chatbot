import {test,expect} from '@playwright/test'
import {discover} from '../src/discovery.js'

test('guided recovery, topic switch and career advice',async({page})=>{
  await page.setViewportSize({width:375,height:790})
  await page.goto('/?widget=1&v=assist4')
  const input=page.getByLabel('Ask CJN',{exact:true})
  const bubble=page.locator('main > div:not(:empty)').last()
  for(const [text,answer,click] of [
    ['Nothng is working','stuck'],['OTP not received','spam',true],['Still no code','CJN Contact',true],
    ['Tell me about your pyhton course','expense tracker'],['What about its fees?','no CJN Python course',true],
    ['Is it available online?','TV Guide',true],['Can I pay in instalments?','instalment'],
    ['I want to become a data scientist but I don’t know where to start','repeat purchases'],
    ['I know Excel','SQL joins',true],['Where is my certificate?','Certificates'],
    ['I am from commerce. Can I learn AI, and will I get a job after completing your course?','doesn’t offer'],
    ['Which one is better?','weighing'],['AI Interview vs mock interview','mentor',true],
    ['How much does it cost?','paid per session'],['I can’t afford it','phone',true]
  ]){
    if(click)await bubble.getByRole('button',{name:text,exact:true}).click()
    else {await input.fill(text);await input.press('Enter')}
    await expect(bubble,text).toContainText(answer)
    if(text==='Still no code')await expect(bubble.locator('a').first()).toHaveAttribute('href','https://cjnnow.com/contact')
  }
})

test('new chats, typos and multilingual troubleshooting',()=>{
  expect(discover('How much does it cost?','en',[]).content).toContain('Which CJN service')
  expect(discover('OTP नहीं मिला','hi',[]).content).toContain('स्पैम')
  expect(discover('OTP आला नाही','mr',[]).content).toContain('नेटवर्क')
  expect(discover('What can I do after 12th?','en',[]).follow_up_chips).toContain('Commerce')
  expect(discover('How do I find a mentr?','en',[]).content).toContain('Find a Mentor')
})
