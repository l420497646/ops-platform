import { test, expect } from '@playwright/test';

test.describe('Settings Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:3000/settings');
  });

  test('displays refresh interval control', async ({ page }) => {
    const control = page.locator('input[type="number"]').first();
    await expect(control).toBeVisible();
    await expect(control).toHaveAttribute('min', '10');
    await expect(control).toHaveAttribute('max', '300');
  });

  test('changing refresh interval works', async ({ page }) => {
    const control = page.locator('input[type="number"]').first();
    const initialValue = await control.inputValue();
    
    await control.fill('60');
    
    const newValue = await control.inputValue();
    expect(newValue).toBe('60');
    
    const saveBtn = page.locator('button:has-text("保存设置")');
    await expect(saveBtn).not.toBeDisabled();
  });

  test('theme toggle displays', async ({ page }) => {
    const toggle = page.locator('select.setting-input').first();
    await expect(toggle).toBeVisible();
    
    const options = await toggle.locator('option').all();
    expect(options).toHaveLength(3);
    
    const optionTexts = await toggle.locator('option').allTextContents();
    expect(optionTexts).toContain('浅色');
    expect(optionTexts).toContain('深色');
    expect(optionTexts).toContain('跟随系统');
  });

  test('changing theme works', async ({ page }) => {
    const toggle = page.locator('select.setting-input').first();
    
    await toggle.selectOption('dark');
    
    const body = page.locator('body');
    await expect(body).toHaveClass(/dark-theme/);
    
    await toggle.selectOption('light');
    await expect(body).not.toHaveClass(/dark-theme/);
  });

  test('save settings button works', async ({ page }) => {
    const control = page.locator('input[type="number"]').first();
    await control.fill('45');
    
    const saveBtn = page.locator('button:has-text("保存设置")');
    await saveBtn.click();
    
    await expect(page.locator('button:has-text("✓ 已保存")')).toBeVisible({ timeout: 5000 });
    
    await expect(saveBtn).toBeDisabled({ timeout: 5000 });
  });

  test('restore defaults works', async ({ page }) => {
    const control = page.locator('input[type="number"]').first();
    await control.fill('100');
    
    const restoreBtn = page.locator('button:has-text("恢复默认")');
    await restoreBtn.click();
    
    page.on('dialog', async dialog => {
      expect(dialog.message()).toBe('确定要恢复默认设置吗？');
      await dialog.accept();
    });
    
    await restoreBtn.click();
    
    await page.waitForTimeout(1000);
    
    const value = await control.inputValue();
    expect(value).toBe('30');
    
    const toggle = page.locator('select.setting-input').first();
    const themeValue = await toggle.inputValue();
    expect(themeValue).toBe('light');
  });

  test('notification toggle displays', async ({ page }) => {
    const toggle = page.locator('input[type="checkbox"]').first();
    await expect(toggle).toBeVisible();
    
    await expect(page.locator('text=启用桌面通知')).toBeVisible();
  });

  test('email notification section shows when enabled', async ({ page }) => {
    const emailToggle = page.locator('input[type="checkbox"]').nth(1);
    await emailToggle.check();
    
    const emailInput = page.locator('input[type="email"]');
    await expect(emailInput).toBeVisible();
    
    await emailInput.fill('test@example.com');
    const emailValue = await emailInput.inputValue();
    expect(emailValue).toBe('test@example.com');
  });

  test('data status shows unsaved when changes made', async ({ page }) => {
    await expect(page.locator('text=已保存')).toBeVisible();
    
    const control = page.locator('input[type="number"]').first();
    await control.fill('50');
    
    await expect(page.locator('text=未保存')).toBeVisible();
  });
});