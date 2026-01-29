/**
 * AI Ops Platform - Statistics Card Component
 * 智能运维平台 - 统计卡片组件
 * 
 * 功能描述 / Function Description:
 * - 统计数值展示 / Statistics Value Display
 * - 图标和颜色配置 / Icon and Color Configuration
 * - 趋势指示器 / Trend Indicator
 * - 响应式布局 / Responsive Layout
 * 
 * @author AI Ops Team
 * @version 1.0.0
 * @license MIT
 * @copyright 2024 AI Ops Platform
 */

import React from 'react';
import './StatCard.css';

function StatCard({ title, value, icon, color, trend }) {
  const isPositive = trend?.startsWith('+');

  return (
    <div className="stat-card">
      <div className="stat-icon" style={{ background: `${color}20`, color }}>
        {icon}
      </div>
      <div className="stat-content">
        <span className="stat-title">{title}</span>
        <span className="stat-value">{value.toLocaleString()}</span>
        {trend && (
          <span className={`stat-trend ${isPositive ? 'positive' : 'negative'}`}>
            {trend}
          </span>
        )}
      </div>
    </div>
  );
}

export default StatCard;
