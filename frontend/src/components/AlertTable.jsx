/**
 * AI Ops Platform - Alert Table Component
 * 智能运维平台 - 告警表格组件
 * 
 * 功能描述 / Function Description:
 * - 告警列表展示 / Alert List Display
 * - 严重级别可视化 / Severity Level Visualization
 * - 状态标签显示 / Status Label Display
 * - 分页和排序 / Pagination and Sorting
 * - 时间格式化 / Time Formatting
 * 
 * @author AI Ops Team
 * @version 1.0.0
 * @license MIT
 * @copyright 2024 AI Ops Platform
 */

import React from 'react';
import { Link } from 'react-router-dom';
import { formatDistanceToNow } from 'date-fns';
import './AlertTable.css';

const severityConfig = {
  critical: { color: '#ef4444', label: '严重' },
  warning: { color: '#f59e0b', label: '警告' },
  info: { color: '#3b82f6', label: '信息' },
  unknown: { color: '#6b7280', label: '未知' },
};

const statusConfig = {
  firing: { color: '#ef4444', label: '触发中' },
  pending: { color: '#f59e0b', label: '待处理' },
  resolved: { color: '#10b981', label: '已解决' },
  acknowledged: { color: '#6366f1', label: '已确认' },
};

function AlertTable({ alerts, loading, compact = false }) {
  if (loading) {
    return (
      <div className="alert-table-loading">
        <div className="loading-spinner"></div>
        <span>加载中...</span>
      </div>
    );
  }

  if (!alerts || alerts.length === 0) {
    return (
      <div className="alert-table-empty">
        <span className="empty-icon">📭</span>
        <p>暂无告警</p>
      </div>
    );
  }

  return (
    <div className={`alert-table ${compact ? 'compact' : ''}`}>
      {alerts.map((alert) => {
        const severity = severityConfig[alert.severity] || severityConfig.unknown;
        const status = statusConfig[alert.status] || statusConfig.firing;

        return (
          <div key={alert.id} className="alert-row">
            <div className="alert-severity" style={{ background: severity.color }}>
              {severity.label}
            </div>
            <div className="alert-content">
              <Link to={`/alerts/${alert.id}`} className="alert-title">
                {alert.title}
              </Link>
              <div className="alert-meta">
                <span className="alert-source">{alert.source}</span>
                {alert.entity_type && (
                  <span className="alert-entity">
                    {alert.entity_type}: {alert.entity_id}
                  </span>
                )}
                <span className="alert-time">
                  {formatDistanceToNow(new Date(alert.created_at), { addSuffix: true })}
                </span>
              </div>
            </div>
            <div className="alert-status" style={{ background: status.color }}>
              {status.label}
            </div>
          </div>
        );
      })}
    </div>
  );
}

export default AlertTable;
