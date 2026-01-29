/**
 * AI Ops Platform - Main Application Component
 * 智能运维平台 - 主应用组件
 * 
 * 功能描述 / Function Description:
 * - 应用路由配置 / Application routing configuration
 * - 页面组件集成 / Page component integration
 * 
 * @author AI Ops Team
 * @version 1.0.0
 * @license MIT
 * @copyright 2024 AI Ops Platform
 */

import React from 'react';
import { Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import AlertList from './pages/AlertList';
import AlertDetail from './pages/AlertDetail';
import Integration from './pages/Integration';
import Analytics from './pages/Analytics';
import Settings from './pages/Settings';

/**
 * Main Application Component / 主应用组件
 * 
 * 功能 / Function:
 * - 配置应用路由 / Configure application routes
 * - 集成所有页面组件 / Integrate all page components
 */
function App() {
  return (
    <Layout>
      <Routes>
        {/* 仪表盘首页 / Dashboard Home */}
        <Route path="/" element={<Dashboard />} />
        {/* 告警列表 / Alert List */}
        <Route path="/alerts" element={<AlertList />} />
        {/* 告警详情 / Alert Detail */}
        <Route path="/alerts/:id" element={<AlertDetail />} />
        {/* 集成管理 / Integration Management */}
        <Route path="/integrations" element={<Integration />} />
        {/* 分析报告 / Analytics Report */}
        <Route path="/analytics" element={<Analytics />} />
        {/* 系统设置 / System Settings */}
        <Route path="/settings" element={<Settings />} />
      </Routes>
    </Layout>
  );
}

export default App;
