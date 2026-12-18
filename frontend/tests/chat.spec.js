import { test, expect } from '@playwright/test';

test.beforeEach(async ({request}) => {
  await expect.poll(async () => {
    const response = await request.get('/api/health', {timeout: 8000}).catch(() => null);
    return response?.ok() && (await response.json()).database === 'healthy';
  }, { timeout: 20000 }).toBeTruthy();
});

for (const width of [375, 1280]) {
  test('Chat and evidence review at ' + width, async ({ page }) => {
    await page.setViewportSize({ width, height: 812 });
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.goto('/?widget=1');
    const input = page.getByLabel('Ask CJN', { exact: true });
    await expect(input).toBeEnabled({timeout: 15000});
    const greeting = page.getByText('Hello! 👋 Welcome to CJN (Continuous Job Network).', {exact:true});
    await expect(greeting).toBeInViewport();
    await expect(page.locator('main')).toContainText("I'm your CJN Assistant. How may I help you today?");
    await expect(page.locator('main')).toContainText("Feel free to ask me about jobs, internships, career opportunities, skill development, or anything related to CJN. 😊");
    await page.getByRole('button',{name:'Chat tools'}).click()
    await page.getByRole('button', { name: 'New Chat' }).click();
    await expect(input).toBeEnabled();
    await expect(greeting).toBeInViewport();
    await expect(page.locator('main')).toContainText("I'm your CJN Assistant. How may I help you today?");
    await expect(page.locator('main')).toContainText("Feel free to ask me about jobs, internships, career opportunities, skill development, or anything related to CJN. 😊");
    expect(await page.evaluate(() => document.body.scrollWidth)).toBeLessThanOrEqual(width);
    await page.getByRole('button',{name:'Chat tools'}).click()
    await page.getByText('Check copy', {exact:true}).click();
    const submit = page.getByRole('button', { name: 'Review claims' });
    await expect(submit).toBeDisabled();
    await page.locator('#draft').fill('CJN stands for Continuous Job Network.\nCJN guarantees a job.');
    await submit.click();
    await expect(page.getByText('Exact source match')).toBeVisible({timeout:15000});
    await expect(page.getByText('Revise before use')).toBeVisible();
    await page.keyboard.press('Escape');
    await input.fill('What is CJN?');
    const stream = page.waitForResponse(r => r.url().endsWith('/api/chat/stream'));
    await input.press('Enter');
    expect((await stream).ok()).toBeTruthy();
    await expect(input).toBeEnabled();
    await expect(page.locator('main')).toContainText(/short for Continuous Job Network/i);
    page.once('dialog', d => d.accept());
    const erased = page.waitForResponse(r => r.url().endsWith('/api/data'));
    await page.getByRole('button',{name:'Chat tools'}).click()
    await page.getByText('Erase chat').click();
    expect((await erased).ok()).toBeTruthy();
    await expect(input).toBeEnabled();
    await expect(page.locator('main')).not.toContainText('What is CJN?');
    expect(errors).toEqual([]);
  });
}

test('Zero score, card download, consented lead and erasure', async ({page}) => {
  test.setTimeout(60000);
  await page.setViewportSize({width: 390, height: 844});
  await page.goto('/?widget=1');
  await page.getByRole('button',{name:'Chat tools'}).click()
  await page.getByRole('button', {name:'Readiness Quiz'}).click();
  for (let i = 1; i <= 9; i++) {
    await expect(page.getByText('Question ' + i + ' of 9')).toBeVisible();
    await page.locator('button.w-full.text-left.p-3').first().click();
    await page.getByRole('button', {name:i === 9 ? 'Calculate Score' : 'Next', exact:true}).click();
  }
  await page.getByText('Generate Branded Share Card').click();
  await expect(page.getByText('0/100', {exact:true})).toBeVisible();
  const response = page.waitForResponse(r => r.url().endsWith('/api/card/generate'));
  await page.getByText('Generate 1200x630 Card').click();
  const card = await (await response).json();
  expect(card.score).toBe(0);
  expect((await page.request.get(card.card_url)).ok()).toBeTruthy();
  await page.getByRole('button',{name:'Close',exact:true}).click();
  await page.getByRole('button',{name:'Chat tools'}).click()
  await page.getByRole('button',{name:'Connect',exact:true}).click();
  await page.getByPlaceholder('e.g. Alex Johnson').fill('Integration Test');
  await page.getByPlaceholder('name@example.com').fill('integration@example.com');
  await page.getByRole('checkbox').check();
  await page.getByText('Submit Request').click();
  await page.getByText('Return to Chat').click();
  page.once('dialog', d => d.accept());
  const erased = page.waitForResponse(r => r.url().endsWith('/api/data'));
  await page.getByRole('button',{name:'Chat tools'}).click()
  await page.getByText('Erase chat').click();
  const result = await (await erased).json();
  expect(result.deleted_records.leads).toBe(1);
  expect(result.deleted_records.share_cards).toBe(1);
  expect((await page.request.get(card.card_url)).status()).toBe(404);
});
