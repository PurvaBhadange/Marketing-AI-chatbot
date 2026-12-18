import {test,expect} from '@playwright/test'

test('Explore a new feature and follow an unseen suggestion',async({page})=>{
  await page.goto('/?widget=1')
  const main=page.locator('main')
  await page.getByRole('button',{name:'Surprise me',exact:true}).click()
  await expect(main).toContainText('Alumni Stories')
  await expect(main.getByRole('link',{name:'Open candidate sign-in'})).toHaveAttribute('href','https://cjnnow.com/candidate-login')
  await main.getByRole('button',{name:'Find a mentor'}).click()
  await expect(main).toContainText('first month')
  const ask=async text=>{
    const input=page.getByLabel('Ask CJN',{exact:true})
    await input.fill(text)
    await input.press('Enter')
  }
  await ask('What else?')
  await expect(main).toContainText('hardest part')
  await ask('Try Resume Lab')
  await expect(main).toContainText('rewriting one line')
  await ask('Try Resume Lab')
  await expect(main).toContainText('current file')
  await ask('How do I advertise on CJN?')
  await expect(main.getByRole('link',{name:'Explore advertiser registration'})).toHaveAttribute('href','https://cjnnow.com/advertiser-register')
})
