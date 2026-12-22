import {test,expect} from '@playwright/test'
import {discover} from '../src/discovery.js'
import cases from './operations.json' with {type:'json'}

test('manual workflows across all portals',()=>{
  for(const [q,term] of cases){
    const reply=discover(q,'en',[])
    expect(reply?.content.toLowerCase(),q).toContain(term.toLowerCase())
    expect(reply.content).not.toMatch(/localhost|@|operations manual|guide source|naukri|linkedin/i)
  }
})
test('mobile role changes and detailed explanations',async({page})=>{
  await page.setViewportSize({width:375,height:780})
  await page.goto('/?widget=1&v=ops211b')
  const input=page.getByLabel('Ask CJN',{exact:true})
  const answer=page.locator('main > div:not(:empty)').last()
  for(const [q,term] of [
    ['How can I find a mentor?','dashboard demo'],
    ['Explain that in detail','specific question'],
    ['Can our TPO create custom alumni request types?','+ Add type'],
    ['How can a group admin delegate state management access?','manager'],
    ['Why is Create Ad locked?','Razorpay'],
    ['How can I fix rejected rows before processing?','Revert'],
    ['How do I set up hidden test cases?','expected output'],
    ['Can I print my membership card?','Save as PDF']
  ]){
    await input.fill(q)
    await input.press('Enter')
    await expect(answer,q).toContainText(term)
    await expect(answer).not.toContainText(/operations manual|guide sources|localhost|@/i)
  }
})
