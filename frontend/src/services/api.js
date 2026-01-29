/**
 * AI Ops Platform - API Service
 * 智能运维平台 - API 服务模块
 * 
 * 功能描述 / Function Description:
 * - RESTful API 封装 / RESTful API wrapper
 * - 告警管理接口 / Alert management endpoints
 * - 集成管理接口 / Integration management endpoints
 * - AI 分析接口 / AI analysis endpoints
 * 
 * @author AI Ops Team
 * @version 1.0.0
 * @license MIT
 * @copyright 2024 AI Ops Platform
 */

import axios from 'axios';

// API 基础地址 / API Base URL
const API_BASE = '/api/v1';

/**
 * Axios 实例配置 / Axios Instance Configuration
 * - 超时时间: 10秒 / Timeout: 10 seconds
 * - 基础URL: /api/v1
 */
const api = axios.create({
  baseURL: API_BASE,
  timeout: 10000,
});

// ==================== 告警 API / Alerts API ====================
/**
 * 告警管理接口 / Alert Management Endpoints
 * 
 * 功能 / Functions:
 * - list: 获取告警列表 / Get alert list
 * - get: 获取单个告警 / Get single alert
 * - create: 创建告警 / Create alert
 * - acknowledge: 确认告警 / Acknowledge alert
 * - stats: 获取告警统计 / Get alert statistics
 * - active: 获取活跃告警 / Get active alerts
 */
export const alertsAPI = {
  list: (params = {}) => api.get('/alerts/', { params }),
  get: (id) => api.get(`/alerts/${id}/`),
  create: (data) => api.post('/alerts/', data),
  acknowledge: (id) => api.post(`/alerts/${id}/acknowledge/`),
  bulkAcknowledge: (ids) => api.post('/alerts/acknowledge/', { alert_ids: ids }),
  stats: () => api.get('/alerts/stats/'),
  active: (params = {}) => api.get('/alerts/active/', { params }),
};

// ==================== Webhooks API ====================
/**
 * Webhook 接收接口 / Webhook Reception Endpoints
 * 
 * 支持的告警源 / Supported Alert Sources:
 * - Prometheus Alertmanager
 * - Grafana Alerting
 * - Huawei Cloud CES
 */
export const webhooksAPI = {
  prometheus: (data) => api.post('/alerts/webhook/prometheus/', data),
  grafana: (data) => api.post('/alerts/webhook/grafana/', data),
  huawei: (data) => api.post('/alerts/webhook/huawei/', data),
};

// ==================== AI 分析 API / AI Analysis API ====================
/**
 * AI 智能分析接口 / AI Intelligent Analysis Endpoints
 * 
 * 功能 / Functions:
 * - analyze: 单个告警分析 / Single alert analysis
 * - batchAnalyze: 批量告警分析 / Batch alert analysis
 * - correlate: 告警关联分析 / Alert correlation analysis
 * - summarize: 告警摘要生成 / Alert summarization
 */
export const aiAPI = {
  analyze: (data) => api.post('/alerts/analyze/', data),
  batchAnalyze: (alerts) => api.post('/alerts/analyze/batch/', { alerts }),
  correlate: (alerts) => api.post('/alerts/correlate/', { alerts }),
  summarize: (alerts) => api.post('/alerts/summarize/', { alerts }),
};

// ==================== 集成管理 API / Integration Management API ====================
/**
 * 集成配置管理接口 / Integration Configuration Management
 * 
 * 支持的集成类型 / Supported Integration Types:
 * - prometheus: Prometheus Alertmanager
 * - grafana: Grafana Alerting
 * - huawei_cloud: Huawei Cloud CES
 */
export const integrationsAPI = {
  list: () => api.get('/integrations/'),
  get: (id) => api.get(`/integrations/${id}/`),
  create: (data) => api.post('/integrations/', data),
  update: (id, data) => api.patch(`/integrations/${id}/`, data),
  delete: (id) => api.delete(`/integrations/${id}/`),
  test: (id) => api.post(`/integrations/${id}/test/`),
};

// ==================== 健康检查 / Health Check ====================
/**
 * 健康检查接口 / Health Check Endpoint
 * 
 * @returns {Promise} 健康状态响应 / Health status response
 */
export const healthCheck = () => api.get('/alerts/health/');

// 默认导出 / Default Export
export default api;
