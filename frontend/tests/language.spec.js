import {test,expect} from '@playwright/test'

for (const width of [375,1280]) test('Switch language during chat '+width, async ({page})=>{
  await page.setViewportSize({width,height:812})
  await page.goto('/?widget=1')
  const picker=page.locator('header').getByRole('combobox',{name:'Language / भाषा'})
  const choose = label=>picker.selectOption({label})
  await expect(picker).toBeVisible()
  await expect(picker.locator('option')).toHaveText(['English','हिंदी','मराठी'])
  const titleBox=await page.locator('header h1').boundingBox()
  const pickerBox=await picker.boundingBox()
  expect(Math.abs(titleBox.y-pickerBox.y)).toBeLessThan(25)
  const main=page.locator('main')
  const ask=async text=>{
    const input=page.locator('form input').first()
    await input.fill(text)
    await input.press('Enter')
  }
  await choose('हिंदी')
  await expect(main).toContainText('आपका स्वागत है')
  await ask('मुझे इंटर्नशिप कैसे मिलेगी?')
  await expect(main).toContainText('फ़िल्टर चुनें')
  await choose('मराठी')
  await expect(main).toContainText('तुमचे स्वागत')
  await ask('मुलाखतीची तयारी कशी करू?')
  await expect(main).toContainText('अभिप्राय मिळतो')
  await expect(main).toContainText('फ़िल्टर चुनें')
  await ask('नोकरीची हमी आहे का?')
  await expect(main).toContainText('हमी देत नाही')
  await choose('English')
  await expect(main).toContainText('Welcome to CJN')
  await choose('मराठी')
  await page.reload()
  await expect(main).toContainText('तुमचे स्वागत')
  await main.getByText('मला भरती करायची आहे').click()
  await expect(main).toContainText('विद्यार्थ्यांपर्यंत पोहोचा')
  expect(await page.evaluate(()=>document.body.scrollWidth)).toBeLessThanOrEqual(width)
})

test('registration, privacy and placement in a single message',async({page})=>{
  await page.goto('/?widget=1')
  for (const [label,text,terms] of [
    ['हिंदी','पंजीकरण कैसे करें और गोपनीयता और नौकरी की गारंटी?',['गोपनीयता','गारंटी']],
    ['मराठी','नोंदणी कशी करू आणि गोपनीयता आणि नोकरीची हमी?',['गोपनीयता','हमी']]
  ]){
    await page.locator('header select').selectOption({label})
    const input=page.locator('form input').first()
    await input.fill(text)
    await input.press('Enter')
    const answer=page.locator('main > div:not(:empty)').last()
    for(const term of terms)await expect(answer).toContainText(term)
    await expect(answer).toContainText('Join as a candidate')
  }
})
