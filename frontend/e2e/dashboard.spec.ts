import { test, expect } from '@playwright/test';

/**
 * Dashboard Page E2E Tests
 * 
 * 测试Dashboard页面的主要功能:
 * - 统计卡片显示 (4个cards: 总告警数、活跃告警、已解决、严重告警)
 * - 严重级别图表显示
 * - 最新告警表格显示
 * - 快速操作按钮导航
 */

test.describe('Dashboard Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:3000');
  });

  test('displays stat cards with correct titles', async ({ page }) => {
    // 检查4个stat cards是否正确显示
    const totalAlertsCard = page.getByTestId('stat-card-0');
    const activeAlertsCard = page.getByTestId('stat-card-1');
    const resolvedAlertsCard = page.getByTestId('stat-card-2');
    const criticalAlertsCard = page.getByTestId('stat-card-3');

    // 验证所有4个cards都存在
    await expect(totalAlertsCard).toBeVisible();
    await expect(activeAlertsCard).toBeVisible();
    await expect(resolvedAlertsCard).toBeVisible();
    await expect(criticalAlertsCard).toBeVisible();

    // 验证每个card的标题文本
    await expect(totalAlertsCard).toContainText('总告警数');
    await expect(activeAlertsCard).toContainText('活跃告警');
    await expect(resolvedAlertsCard).toContainText('已解决');
    await expect(criticalAlertsCard).toContainText('严重告警');
  });

  test('displays severity chart', async ({ page }) => {
    // 检查严重级别图表是否显示
    const chart = page.getByTestId('severity-chart');
    
    await expect(chart).toBeVisible();
    
    // 验证图表标题
    await expect(chart).toContainText('实时告警分布');
  });

  test('displays recent alerts table', async ({ page }) => {
    // 检查最新告警表格是否显示
    const table = page.getByTestId('alert-table');
    
    await expect(table).toBeVisible();
    
    // 验证表格标题
    await expect(table).toContainText('最新告警');
    
    // 验证表格中至少有一行数据
    const rows = page.locator('[data-testid^="alert-row"]');
    const rowCount = await rows.count();
    await expect(rowCount).toBeGreaterThan(0);
  });

  test('clicking alert in table navigates to detail page', async ({ page }) => {
    // 点击表格中的第一条告警,应该导航到详情页面
    
    // 先确保表格已加载
    const table = page.getByTestId('alert-table');
    await expect(table).toBeVisible();
    
    // 等待数据加载
    await page.waitForTimeout(3000, async () => {
      const rows = page.locator('[data-testid^="alert-row"]');
      const rowCount = await rows.count();
      return rowCount > 0;
    });
    
    // 点击第一条告警
    const firstAlert = page.locator('[data-testid^="alert-row"]').first();
    await firstAlert.click();
    
    // 验证导航到详情页面(以/alerts/开头)
    await page.waitForURL(/\/alerts\/[a-f0-9]+/, { timeout: 5000 });
  });

  test('quick action buttons navigate correctly', async ({ page }) => {
    // 测试快速操作按钮的正确导航
    
    // 测试"查看告警列表"按钮
    const viewAlertsBtn = page.getByTestId('quick-action-0');
    await expect(viewAlertsBtn).toBeVisible();
    await expect(viewAlertsBtn).toContainText('查看告警列表');
    await viewAlertsBtn.click();
    await expect(page).toHaveURL('/alerts');
    
    // 返回Dashboard
    await page.goto('http://localhost:3000');
    
    // 测试"管理集成"按钮
    const manageIntegrationsBtn = page.getByTestId('quick-action-1');
    await expect(manageIntegrationsBtn).toBeVisible();
    await expect(manageIntegrationsBtn).toContainText('管理集成');
    await manageIntegrationsBtn.click();
    await expect(page).toHaveURL('/integrations');
    
    // 返回Dashboard
    await page.goto('http://localhost:3000');
    
    // 测试"查看分析报告"按钮
    const viewAnalyticsBtn = page.getByTestId('quick-action-2');
    await expect(viewAnalyticsBtn).toBeVisible();
    await expect(viewAnalyticsBtn).toContainText('查看分析报告');
    await viewAnalyticsBtn.click();
    await expect(page).toHaveURL('/analytics');
    
    // 返回Dashboard
    await page.goto('http://localhost:3000');
    
    // 测试"系统设置"按钮
    const settingsBtn = page.getByTestId('quick-action-3');
    await expect(settingsBtn).toBeVisible();
    await expect(settingsBtn).toContainText('系统设置');
    await settingsBtn.click();
    await expect(page).toHaveURL('/settings');
  });
});
