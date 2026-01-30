import { test, expect } from '@playwright/test';

test.describe('Dashboard Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:3000');
  });

  test('displays stat cards', async ({ page }) => {
    await expect(page.locator('text=总告警数')).toBeVisible();
    await expect(page.locator('text=活跃告警')).toBeVisible();
    await expect(page.locator('text=已解决')).toBeVisible();
    await expect(page.locator('text=严重告警')).toBeVisible();
  });

  test('displays severity chart', async ({ page }) => {
    await expect(page.locator('text=实时告警分布')).toBeVisible();
    await expect(page.locator('.recharts-wrapper')).toBeVisible();
  });

  test('displays recent alerts table', async ({ page }) => {
    await expect(page.locator('text=最新告警')).toBeVisible();
    const rows = await page.locator('.alert-row').count();
    expect(rows).toBeGreaterThan(0);
  });

  test('clicking alert navigates to detail page', async ({ page }) => {
    const firstAlert = page.locator('.alert-row').first();
    const alertLink = firstAlert.locator('.alert-title');
    await alertLink.click();
    await expect(page).toHaveURL(/\/alerts\/[a-f0-9]+/);
  });

  test('quick action buttons navigate correctly', async ({ page }) => {
    await page.click('text=查看告警列表');
    await expect(page).toHaveURL('/alerts');
    
    await page.goto('http://localhost:3000');
    await page.click('text=管理集成');
    await expect(page).toHaveURL('/integrations');
  });
});