import {tvReply} from '../src/tv.js'
import {test,expect} from '@playwright/test'
import {discover} from '../src/discovery.js'

test('channel answers in the existing conversation',async({page})=>{
  await page.goto((process.env.DEMO_URL||'/')+'?widget=1')
  const input=page.getByLabel('Ask CJN',{exact:true})
  for(const [question,ids] of [['Which channels are on CJN TV?','012345678'],['Campus channels','156'],['What about Corporate?','23'],['Preparation channels','378'],['Job News channels','4']]){
    await input.fill(question)
    await input.press('Enter')
    const reply=page.locator('main > div:not(:empty)').last()
    await expect(reply.getByRole('link',{name:'Open CJN TV'})).toHaveAttribute('href','https://cjnnow.com/live')
    for(let i=0;i<9;i++){
      expect((await reply.innerText()).includes(i+' · '),question).toBe(ids.includes(String(i)))
    }
    await expect(reply.locator('details,summary')).toHaveCount(0)
  }
})
test('channel numbers, translations and broadcast limits',()=>{
  const ask=(q,l='en')=>discover(q,l,[])?.content
  expect(ask('What is live on CJN TV?')).toContain('can’t verify')
  expect(ask('Which channel covers résumé building?')).toContain('8 · Resume Building')
  expect(ask('What is on channel 0?')).toContain('0 · CJN Career Studio')
  expect(ask('Channel 12')).toContain('isn’t listed')
  expect(ask('टीवी गाइड','hi')).toContain('CJN Career Studio')
  expect(ask('टीव्ही गाईड','mr')).toContain('TPO Showcase')
  expect(tvReply('how can i prepare for a group discussion?',0)).toBeUndefined()
})
