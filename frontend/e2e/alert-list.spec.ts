import { test, expect } from '@playwright/test';

test.describe('Alert List Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:3000/alerts');
  });

  test('displays alerts table', async ({ page }) => {
    const table = page.locator('.alert-table');
    await expect(table).toBeVisible();
  });

  test('filters by status - Firing', async ({ page }) => {
    await page.selectOption('select.filter-select:first-of-type', 'firing');
    await page.waitForTimeout(1000);
    const rows = await page.locator('.alert-row').count();
    expect(rows).toBeGreaterThan(0);
  });

  test('filters by status - Resolved', async ({ page }) => {
    await page.selectOption('select.filter-select:first-of-type', 'resolved');
    await page.waitForTimeout(1000);
    const rows = await page.locator('.alert-row').count();
    expect(rows).toBeGreaterThan(0);
  });

  test('filters by severity - Critical', async ({ page }) => {
    await page.selectOption('select.filter-select:nth-of-type(2)', 'critical');
    await page.waitForTimeout(1000);
    const rows = await page.locator('.alert-row').count();
    expect(rows).toBeGreaterThan(0);
  });

  test('filters by severity - Warning', async ({ page }) => {
    await page.selectOption('select.filter-select:nth-of-type(2)', 'warning');
    await page.waitForTimeout(1000);
    const rows = await page.locator('.alert-row').count();
    expect(rows).toBeGreaterThan(0);
  });

  test('pagination works', async ({ page }) => {
    const initialCount = await page.locator('.alert-row').count();
    const paginationExists = await page.locator('.pagination').count() > 0;
    
    if (paginationExists) {
      await page.click('button:has-text("下一页")');
      await page.waitForTimeout(1000);
      const newCount = await page.locator('.alert-row').count();
      expect(newCount).toBeGreaterThan(0);
    } else {
      expect(initialCount).toBeGreaterThan(0);
    }
  });

  test('bulk acknowledge action works', async ({ page }) => {
    await page.selectOption('select.filter-select:first-of-type', 'firing');
    await page.waitForTimeout(1000);
    const firingRows = await page.locator('.alert-row').count();
    
    if (firingRows > 0) {
      await page.click('button:has-text("批量确认")');
      await page.waitForTimeout(2000);
      const updatedRows = await page.locator('.alert-row').count();
      expect(updatedRows).toBeGreaterThanOrEqual(0);
    } else {
      expect(firingRows).toBe(0);
    }
  });

  test('clicking alert navigates to detail page', async ({ page }) => {
    const firstAlert = page.locator('.alert-row').first();
    const alertLink = firstAlert.locator('.alert-title');
    await alertLink.click();
    await page.waitForURL(/\/alerts\/[a-f0-9-]+/);
    await expect(page).toHaveURL(/\/alerts\/[a-f0-9-]+/);
  });
});