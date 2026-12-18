import {test,expect} from '@playwright/test'

test('public forms, hiring network and homepage guidance',async({page})=>{
  await page.goto((process.env.DEMO_URL||'/')+'?widget=1')
  const input=page.getByLabel('Ask CJN',{exact:true})
  for(const [q,terms,path] of [
    ['How can I register as a candidate?',['Personal → Academic → Skills','Send OTP'],'candidate-register'],
    ['How do I request a demo?',['company','WhatsApp','Request a demo'],'for-employers'],
    ['How can our college join CJN?',['designation','Request a partnership call'],'for-colleges'],
    ['How do I register as an advertiser?',['Contact','Brand','Razorpay'],'advertiser-register'],
    ['Which companies and sectors are on CJN?',['BFSI','RBL Bank','active vacancy'],''],
    ['Are the homepage counters live?',['illustrate','live totals'],''],
    ['What are the QR codes?',['Video JD','Assessment','Job Offer'],''],
    ['Why video?',['24/7','live chat'],'']
  ]){
    await input.fill(q)
    await input.press('Enter')
    const reply=page.locator('main > div:not(:empty)').last()
    for(const term of terms)await expect(reply,q).toContainText(term)
    await expect(reply.locator('a').first()).toHaveAttribute('href','https://cjnnow.com/'+path)
    await expect(reply.locator('details,summary')).toHaveCount(0)
  }
})
