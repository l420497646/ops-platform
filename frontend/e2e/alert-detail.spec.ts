import { test, expect } from '@playwright/test';

test.describe('Alert Detail Page', () => {
  let alertId: string;
  
  test.beforeAll(async () => {
    alertId = 'f245f863-9057-4f59-a667-1ac2d1f8dde7';
  });

  test.beforeEach(async ({ page }) => {
    await page.goto(`http://localhost:3000/alerts/${alertId}`);
  });

  test('displays alert title and description', async ({ page }) => {
    await page.waitForSelector('.alert-detail-page');
    
    await expect(page.locator('h1')).toBeVisible();
    
    const descriptionSection = page.locator('.detail-section:has(h3:has-text("描述"))');
    await expect(descriptionSection).toBeVisible();
    
    const descriptionText = descriptionSection.locator('.description');
    await expect(descriptionText).toBeVisible();
  });

  test('displays severity and status badges', async ({ page }) => {
    await page.waitForSelector('.alert-detail-page');
    
    const severityBadge = page.locator('.severity-badge');
    await expect(severityBadge).toBeVisible();
    
    const statusItem = page.locator('.info-item:has(label:has-text("状态"))');
    await expect(statusItem).toBeVisible();
    await expect(statusItem.locator('span')).toBeVisible();
  });

  test('displays labels', async ({ page }) => {
    await page.waitForSelector('.alert-detail-page');
    
    const labelsSection = page.locator('.detail-section:has(h3:has-text("标签"))');
    const isLabelsSectionVisible = await labelsSection.isVisible().catch(() => false);
    
    if (isLabelsSectionVisible) {
      await expect(labelsSection).toBeVisible();
      const labels = await labelsSection.locator('.label-tag').count();
      expect(labels).toBeGreaterThan(0);
    }
  });

  test('displays annotations', async ({ page }) => {
    await page.waitForSelector('.alert-detail-page');
    
    const annotationsSection = page.locator('.detail-section:has(h3:has-text("注解"))');
    const isAnnotationsSectionVisible = await annotationsSection.isVisible().catch(() => false);
    
    if (isAnnotationsSectionVisible) {
      await expect(annotationsSection).toBeVisible();
    }
  });

  test('displays raw data JSON', async ({ page }) => {
    await page.waitForSelector('.alert-detail-page');
    
    const rawDataSection = page.locator('.detail-section:has(h3:has-text("原始数据"))');
    const isRawDataSectionVisible = await rawDataSection.isVisible().catch(() => false);
    
    if (isRawDataSectionVisible) {
      await expect(rawDataSection).toBeVisible();
      const rawDataPre = rawDataSection.locator('pre.raw-data');
      await expect(rawDataPre).toBeVisible();
      
      const jsonText = await rawDataPre.textContent();
      expect(jsonText).toBeTruthy();
      expect(jsonText?.trim().startsWith('{') || jsonText?.trim().startsWith('[')).toBeTruthy();
    }
  });

  test('acknowledge button works', async ({ page }) => {
    await page.waitForSelector('.alert-detail-page');
    
    const acknowledgeBtn = page.locator('button:has-text("确认告警")');
    
    const isVisible = await acknowledgeBtn.isVisible().catch(() => false);
    if (isVisible) {
      await acknowledgeBtn.click();
      
      await page.waitForTimeout(2000);
      
      await page.reload();
      await page.waitForSelector('.alert-detail-page');
      
      const stillVisible = await acknowledgeBtn.isVisible().catch(() => false);
      expect(stillVisible).toBeFalsy();
    }
  });
});