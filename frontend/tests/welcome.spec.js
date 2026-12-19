import {test,expect} from '@playwright/test'

for(const [language,tour] of [['English','Give me a 30-second tour'],['हिंदी','30 सेकंड में समझें'],['मराठी','३० सेकंदांत ओळख']]){
  test('Welcome choices and tour in '+language, async({page})=>{
    await page.goto('/?widget=1&v=welcome4')
    await page.locator('header select').selectOption({label:language})
    const buttons=page.locator('main .roles button')
    await expect(buttons).toHaveCount(4)
    await expect(buttons.last()).toHaveText(tour)
    await expect(page.locator('main')).not.toContainText(/Just exploring CJN|CJN को जानें|CJN जाणून घ्या/)
    await buttons.last().click()
    await expect(page.locator('main a[href="https://cjnnow.com/live"]').first()).toBeVisible()
  })
}
