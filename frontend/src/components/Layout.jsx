/**
 * AI Ops Platform - Layout Component
 * 智能运维平台 - 布局组件
 * 
 * 功能描述 / Function Description:
 * - 应用主布局结构 / Main layout structure
 * - 侧边栏导航 / Sidebar navigation
 * - 顶部栏 / Top bar
 * - 深色主题支持 / Dark theme support
 * 
 * @author AI Ops Team
 * @version 1.0.0
 * @license MIT
 * @copyright 2024 AI Ops Platform
 */

import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import './Layout.css';

/**
 * 导航菜单配置 / Navigation Menu Configuration
 * 包含所有主要功能页面的路由信息
 */
const navItems = [
  { path: '/', icon: '📊', label: '仪表盘' },      // Dashboard
  { path: '/alerts', icon: '🔔', label: '告警列表' }, // Alert List
  { path: '/integrations', icon: '🔗', label: '集成管理' }, // Integration Management
  { path: '/analytics', icon: '📈', label: '分析报告' }, // Analytics Report
  { path: '/settings', icon: '⚙️', label: '系统设置' }, // System Settings
];

/**
 * Layout Component / 布局组件
 * 
 * 功能 / Function:
 * - 渲染侧边栏导航 / Render sidebar navigation
 * - 渲染顶部栏 / Render top bar
 * - 渲染页面内容 / Render page content
 * - 支持侧边栏收起展开 / Support sidebar collapse/expand
 * 
 * @param {React.ReactNode} children - 子组件 / Child components
 * @returns {JSX.Element} 布局组件 / Layout component
 */
function Layout({ children }) {
  // 当前路由 / Current route
  const location = useLocation();
  // 侧边栏收起状态 / Sidebar collapsed state
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  return (
    <div className="layout">
      {/* 侧边栏 / Sidebar */}
      <aside className={`sidebar ${sidebarCollapsed ? 'collapsed' : ''}`}>
        {/* 侧边栏头部 / Sidebar Header */}
        <div className="sidebar-header">
          <h1 className="logo">AI Ops</h1>
          <button
            className="collapse-btn"
            onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
            title={sidebarCollapsed ? '展开侧边栏' : '收起侧边栏'}
          >
            {sidebarCollapsed ? '→' : '←'}
          </button>
        </div>
        
        {/* 导航菜单 / Navigation Menu */}
        <nav className="sidebar-nav">
          {navItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              className={`nav-item ${location.pathname === item.path ? 'active' : ''}`}
            >
              <span className="nav-icon">{item.icon}</span>
              {!sidebarCollapsed && <span className="nav-label">{item.label}</span>}
            </Link>
          ))}
        </nav>
        
        {/* 侧边栏底部 / Sidebar Footer */}
        <div className="sidebar-footer">
          {!sidebarCollapsed && (
            <div className="user-info">
              <span className="user-name">Admin</span>
            </div>
          )}
        </div>
      </aside>
      
      {/* 主内容区 / Main Content */}
      <main className="main-content">
        {/* 顶部栏 / Top Bar */}
        <header className="top-bar">
          <div className="breadcrumb">
            AI Ops Platform / {navItems.find(i => i.path === location.pathname)?.label || '首页'}
          </div>
          <div className="top-bar-actions">
            <Link to="/alerts" className="btn-icon" title="告警列表">🔔</Link>
            <Link to="/settings" className="btn-icon" title="系统设置">⚙️</Link>
          </div>
        </header>
        
        {/* 页面内容 / Page Content */}
        <div className="content-wrapper">
          {children}
        </div>
      </main>
    </div>
  );
}

export default Layout;
