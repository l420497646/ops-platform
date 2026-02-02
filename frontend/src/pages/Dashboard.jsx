/**
 * AI Ops Platform - Dashboard Page
 * 智能运维平台 - 仪表盘页面
 * 
 * 功能描述 / Function Description:
 * - 系统概览显示 / System Overview Display
 * - 告警统计卡片 / Alert Statistics Cards
 * - 活跃告警列表 / Active Alert List
 * - 严重级别图表 / Severity Level Chart
 * - 快速操作入口 / Quick Action Entry
 * 
 * @author AI Ops Team
 * @version 1.0.0
 * @license MIT
 * @copyright 2024 AI Ops Platform
 */

import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAlerts } from '../context/AlertContext';
import { alertsAPI } from '../services/api';
import StatCard from '../components/StatCard';
import AlertTable from '../components/AlertTable';
import SeverityChart from '../components/SeverityChart';
import './Dashboard.css';

function Dashboard() {
  const { stats, activeAlerts, fetchActiveAlerts, loading } = useAlerts();
  const [recentAlerts, setRecentAlerts] = useState([]);

  useEffect(() => {
    fetchActiveAlerts({ page_size: 5 });
    loadRecentAlerts();
  }, []);

  const loadRecentAlerts = async () => {
    try {
      const response = await alertsAPI.list({ page_size: 5 });
      // API returns {count, results, ...}
      const alerts = response.data.results || response.data || [];
      setRecentAlerts(Array.isArray(alerts) ? alerts.slice(0, 5) : []);
    } catch (error) {
      console.error('Failed to load recent alerts:', error);
    }
  };

  const statCards = [
    {
      title: '总告警数',
      value: stats?.total || 0,
      icon: '🔔',
      color: '#667eea',
      trend: '+12%',
    },
    {
      title: '活跃告警',
      value: stats?.active || 0,
      icon: '⚠️',
      color: '#f59e0b',
      trend: '-5%',
    },
    {
      title: '已解决',
      value: stats?.resolved || 0,
      icon: '✅',
      color: '#10b981',
      trend: '+8%',
    },
    {
      title: '严重告警',
      value: stats?.critical || 0,
      icon: '🚨',
      color: '#ef4444',
      trend: '+3%',
    },
  ];

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1>运维仪表盘</h1>
        <p>实时监控系统状态和告警信息</p>
      </div>

      <div className="stats-grid" data-testid="dashboard-stats-grid">
        {statCards.map((stat, index) => (
          <StatCard key={index} {...stat} />
        ))}
      </div>

      <div className="dashboard-grid">
        <div className="dashboard-card" data-testid="dashboard-card-chart">
          <div className="card-header" data-testid="card-header-chart">
            <h3>实时告警分布</h3>
          </div>
          <div className="card-body" data-testid="card-header-table">
            <SeverityChart data-testid="severity-chart"> data={stats?.by_severity || {}} />
          </div>
        </div>

        <div className="dashboard-card" data-testid="dashboard-card-chart">
          <div className="card-header" data-testid="card-header-chart">
            <h3>最新告警</h3>
            <Link to="/alerts" className="view-all">查看全部 →</Link>
          </div>
          <div className="card-body" data-testid="card-header-table">
             data-testid="alert-table"> alerts={recentAlerts} loading={loading} compact />
          </div>
        </div>
      </div>

      <div className="quick-actions" data-testid="dashboard-quick-actions">
        <h3>快捷操作</h3>
        <div className="actions-grid">
          <Link to="/alerts" className="action-card">
            <span className="action-icon">📋</span>
            <span className="action-text">查看告警列表</span>
          </Link>
          <Link to="/integrations" className="action-card">
            <span className="action-icon">🔗</span>
            <span className="action-text">管理集成</span>
          </Link>
          <Link to="/analytics" className="action-card">
            <span className="action-icon">📊</span>
            <span className="action-text">查看分析报告</span>
          </Link>
          <Link to="/settings" className="action-card">
            <span className="action-icon">⚙️</span>
            <span className="action-text">系统设置</span>
          </Link>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
