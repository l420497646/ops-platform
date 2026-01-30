import { test, expect } from '@playwright/test';

test.describe('Analytics Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:3000/analytics');
  });

  test('page displays without errors', async ({ page }) => {
    await expect(page).not.toHaveURL(/error/);
    await expect(page.locator('h1:has-text("分析报告")')).toBeVisible();
  });

  test('displays system availability metric', async ({ page }) => {
    const metricValue = page.locator('text=99.9%');
    await expect(metricValue).toBeVisible();
    await expect(page.locator('text=系统可用性')).toBeVisible();
  });

  test('displays alert response rate metric', async ({ page }) => {
    const metricValue = page.locator('text=95%');
    await expect(metricValue).toBeVisible();
    await expect(page.locator('text=告警响应率')).toBeVisible();
  });

  test('displays issue resolution rate metric', async ({ page }) => {
    const metricValue = page.locator('text=88%');
    await expect(metricValue).toBeVisible();
    await expect(page.locator('text=问题解决率')).toBeVisible();
  });
});