import { test, expect } from '@playwright/test';

test.describe('Integration Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:3000/integrations');
  });

  test('displays integration list', async ({ page }) => {
    const grid = page.locator('.integrations-grid');
    await expect(grid).toBeVisible();
    
    const cards = page.locator('.integration-card');
    const cardCount = await cards.count();
    expect(cardCount).toBeGreaterThanOrEqual(0);
  });

  test('clicking add integration opens modal', async ({ page }) => {
    const addBtn = page.locator('button:has-text("添加集成")');
    await addBtn.click();
    
    const modal = page.locator('.modal');
    await expect(modal).toBeVisible();
    
    const modalTitle = modal.locator('h2:has-text("添加新集成")');
    await expect(modalTitle).toBeVisible();
  });

  test('adding new integration works', async ({ page }) => {
    await page.click('button:has-text("添加集成")');
    
    await page.fill('input[type="text"]', 'Test Integration');
    
    const select = page.locator('select');
    await select.selectOption('prometheus');
    
    const jsonEditor = page.locator('textarea');
    const jsonValue = await jsonEditor.inputValue();
    expect(jsonValue).toContain('base_url');
    
    await page.click('button:has-text("添加")');
    
    await expect(page.locator('.modal')).not.toBeVisible();
    
    const cards = page.locator('.integration-card');
    const cardCount = await cards.count();
    expect(cardCount).toBeGreaterThan(0);
  });

  test('enable/disable toggle works', async ({ page }) => {
    const firstCard = page.locator('.integration-card').first();
    const toggle = firstCard.locator('.toggle-switch input[type="checkbox"]');
    
    const initialChecked = await toggle.isChecked();
    await toggle.click();
    await page.waitForTimeout(500);
    
    const newChecked = await toggle.isChecked();
    expect(newChecked).not.toBe(initialChecked);
  });

  test('delete integration works', async ({ page }) => {
    const firstCard = page.locator('.integration-card').first();
    const cardsBefore = await page.locator('.integration-card').count();
    
    const deleteBtn = firstCard.locator('button:has-text("删除")');
    await deleteBtn.click();
    
    page.on('dialog', async dialog => {
      await dialog.accept();
    });
    
    await page.waitForTimeout(1000);
    
    const cardsAfter = await page.locator('.integration-card').count();
    
    if (cardsBefore > 0) {
      expect(cardsAfter).toBeLessThan(cardsBefore);
    }
  });
});