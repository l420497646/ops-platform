/**
 * AI Ops Platform - Severity Chart Component
 * 智能运维平台 - 严重级别图表组件
 * * 
 * 功能描述 / Function Description:
 * - 告警严重级别分布 / Alert Severity Distribution
 * - 饼图可视化 / Pie Chart Visualization
 * - 数据映射和转换 / Data Mapping and Transformation
 * - 响应式图表 / Responsive Chart
 * 
 * @author AI Ops Team
 * @version 1.0.0
 * @license MIT
 * @copyright 2024 AI Ops Platform
 */

import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';

const COLORS = {
  critical: '#ef4444',
  warning: '#f59e0b',
  info: '#3b82f6',
  unknown: '#6b7280',
};

function SeverityChart({ data }) {
  const chartData = Object.entries(data || {}).map(([name, value]) => ({
    name: {
      critical: '严重',
      warning: '警告',
      info: '信息',
      unknown: '未知',
    }[name] || name,
    value,
    color: COLORS[name] || COLORS.unknown,
  }));

  if (chartData.length === 0) {
    return (
      <div className="chart-empty">
        <p>暂无数据</p>
      </div>
    );
  }

  return (
    <div style={{ width: '100%', height: 250 }}>
      <ResponsiveContainer>
        <PieChart>
          <Pie
            data={chartData}
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={90}
            paddingAngle={2}
            dataKey="value"
          >
            {chartData.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.color} />
            ))}
          </Pie>
          <Tooltip
            formatter={(value) => [`${value} 个`, '告警数']}
            contentStyle={{
              borderRadius: 8,
              border: 'none',
              boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
            }}
          />
          <Legend
            formatter={(value) => <span style={{ color: '#666' }}>{value}</span>}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}

export default SeverityChart;
