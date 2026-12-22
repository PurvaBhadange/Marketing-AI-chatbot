import {test,expect} from '@playwright/test'
import {discover} from '../src/discovery.js'

test('tour to personalised roles on mobile',async({page})=>{
  await page.setViewportSize({width:375,height:790})
  await page.goto('/?widget=1&v=fit9')
  const last=page.locator('main > div:not(:empty)').last()
  const click=name=>last.getByRole('button',{name,exact:true}).click()
  await page.locator('main .roles button').last().click()
  await expect(last).toContainText('TPO dashboard')
  for(const name of ['Hire on CJN','Explore campus tools','Find a role that fits'])
    await expect(last.getByRole('button',{name,exact:true})).toBeVisible()
  await click('Find a role that fits')
  await expect(last.locator('a')).toHaveCount(0)
  await expect(last).toContainText('Customer Support Associate')
  const input=page.getByLabel('Ask CJN',{exact:true})
  await input.fill('I know Python and Excel')
  await input.press('Enter')
  for(const term of ['Junior BI Analyst','Excel and Python','sales','SQL','My Projects'])
    await expect(last).toContainText(term)
  await click('Find a mentor')
  await expect(last).toContainText('college')
})

test('repeat tours preserve choices, skills and language',()=>{
  for(const lang of ['en','hi','mr']){
    const tour=discover('Give me a 30-second tour',lang,[{explored:['employer','jobs','campus','tour']}],'tour')
    expect(tour.follow_up_chips).toHaveLength(3)
    const [jobs,hire,campus]=tour.follow_up_chips
    expect(discover(hire,lang,[tour]).cta.url).toContain('for-employers')
    expect(discover(campus,lang,[tour]).cta.url).toContain('for-colleges')
    const ask=discover(jobs,lang,[tour])
    for(const [i,title] of ['Data Analyst','Web Developer','Customer Support'].entries())
      expect(discover(ask.follow_up_chips[i],lang,[tour,ask]).content).toContain(title)
    expect(discover(jobs,lang,[{sender:'user',content:'I know Figma'},tour]).content).toContain('UI/UX')
  }
})
