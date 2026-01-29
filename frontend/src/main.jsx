/**
 * AI Ops Platform - Application Entry Point
 * 智能运维平台 - 应用入口点
 * 
 * 功能描述 / Function Description:
 * - React应用初始化 / React Application Initialization
 * - 路由配置 / Router Configuration
 * - 全局状态提供者 / Global State Provider
 * - 样式导入 / Style Import
 * 
 * @author AI Ops Team
 * @version 1.0.0
 * @license MIT
 * @copyright 2024 AI Ops Platform
 */

import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import App from './App';
import { AlertProvider } from './context/AlertContext';
import './styles/index.css';

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <BrowserRouter>
      <AlertProvider>
        <App />
      </AlertProvider>
    </BrowserRouter>
  </React.StrictMode>
);
