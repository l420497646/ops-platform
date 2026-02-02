/**
 * AI Ops Platform - Integration Management Page
 * 智能运维平台 - 集成管理页面
 * 
 * 功能描述 / Function Description:
 * - 集成源列表 / Integration Source List
 * - 集成源配置 / Integration Source Configuration
 * - 启用/禁用控制 / Enable/Disable Control
 * - 连接测试 / Connectivity Testing
 * - 新增集成表单 / New Integration Form
 * 
 * @author AI Ops Team
 * @version 1.0.0
 * @license MIT
 * @copyright 2024 AI Ops Platform
 */

import React, { useState, useEffect } from 'react';
import { integrationsAPI } from '../services/api';
import './Integration.css';

const sourceTypes = [
  { value: 'prometheus', label: 'Prometheus', icon: '📊' },
  { value: 'grafana', label: 'Grafana', icon: '📈' },
  { value: 'huawei_cloud', label: 'Huawei Cloud', icon: '☁️' },
];

// 数据源配置模板
const configTemplates = {
  prometheus: {
    base_url: 'http://alertmanager:9093',
    api_version: 'v2',
    verify_ssl: true,
    timeout: 10,
  },
  grafana: {
    base_url: 'http://grafana:3000',
    api_token: 'your-grafana-api-token',
    org_id: 1,
    folder_uid: 'alerts',
    verify_ssl: true,
  },
  huawei_cloud: {
    region: 'cn-north-4',
    access_key: 'your-access-key',
    secret_key: 'your-secret-key',
    project_id: 'your-project-id',
    endpoint: 'https://ces.cn-north-4.myhuaweicloud.com',
  },
};

function Integration() {
  const [integrations, setIntegrations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [configJson, setConfigJson] = useState('{}');
  const [jsonError, setJsonError] = useState('');
  const [formData, setFormData] = useState({
    name: '',
    source_type: 'prometheus',
    config: {},
    is_enabled: true,
  });

  useEffect(() => {
    loadIntegrations();
  }, []);

  const loadIntegrations = async () => {
    try {
      const response = await integrationsAPI.list();
      // 后端返回对象格式，需要转换为数组
      const data = response.data;
      const integrationList = Object.entries(data).map(([key, value]) => ({
        id: value.id || key,
        source_type: key,
        name: value.name || sourceTypes.find(s => s.value === key)?.label || key,
        is_enabled: value.enabled !== false,
        ...value
      }));
      setIntegrations(integrationList);
    } catch (error) {
      console.error('Failed to load integrations:', error);
      setIntegrations([]);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // 验证 JSON 格式
    try {
      JSON.parse(configJson);
    } catch (err) {
      setJsonError('JSON 格式错误: ' + err.message);
      return;
    }
    
    try {
      await integrationsAPI.create({
        ...formData,
        config: JSON.parse(configJson),
      });
      setShowModal(false);
      setFormData({ name: '', source_type: 'prometheus', config: {}, is_enabled: true });
      setConfigJson('{}');
      setJsonError('');
      loadIntegrations();
    } catch (error) {
      console.error('Failed to create integration:', error);
    }
  };

  const handleToggle = async (integration) => {
    try {
      await integrationsAPI.update(integration.id, {
        is_enabled: !integration.is_enabled,
      });
      loadIntegrations();
    } catch (error) {
      console.error('Failed to toggle integration:', error);
    }
  };

  const handleDelete = async (id) => {
    if (window.confirm('确定要删除此集成吗？')) {
      try {
        await integrationsAPI.delete(id);
        loadIntegrations();
      } catch (error) {
        console.error('Failed to delete integration:', error);
      }
    }
  };

  const handleConfigChange = (e) => {
    const value = e.target.value;
    setConfigJson(value);
    try {
      const parsed = JSON.parse(value);
      setFormData({ ...formData, config: parsed });
      setJsonError('');
    } catch (err) {
      setJsonError('JSON 格式错误');
    }
  };

  // 重置为当前数据源的默认模板
  const resetToTemplate = () => {
    const template = configTemplates[formData.source_type] || {};
    setConfigJson(JSON.stringify(template, null, 2));
    setFormData({ ...formData, config: template });
    setJsonError('');
  };

  // 切换数据源类型时自动填充模板
  const handleSourceTypeChange = (e) => {
    const newType = e.target.value;
    const template = configTemplates[newType] || {};
    setConfigJson(JSON.stringify(template, null, 2));
    setFormData({ ...formData, source_type: newType, config: template });
    setJsonError('');
  };

  const openModal = () => {
    const defaultTemplate = configTemplates.prometheus || {};
    setFormData({ name: '', source_type: 'prometheus', config: defaultTemplate, is_enabled: true });
    setConfigJson(JSON.stringify(defaultTemplate, null, 2));
    setJsonError('');
    setShowModal(true);
  };

  const getSourceInfo = (type) => sourceTypes.find(s => s.value === type) || { label: type, icon: '❓' };

  return (
    <div className="integration-page">
      <div className="page-header">
        <div>
          <h1>集成管理</h1>
          <p>配置和管理告警数据源集成</p>
        </div>
        <button className="btn btn-primary" onClick={openModal}>
          添加集成
        </button>
      </div>

      <div className="integrations-grid">
        {integrations.map((integration) => {
          const sourceInfo = getSourceInfo(integration.source_type);
          return (
            <div key={integration.id} className={`integration-card ${!integration.is_enabled ? 'disabled' : ''}`}>
              <div className="card-header">
                <span className="source-icon">{sourceInfo.icon}</span>
                <div className="source-info">
                  <h3>{integration.name}</h3>
                  <span className="source-type">{sourceInfo.label}</span>
                </div>
                <label className="toggle-switch">
                  <input
                    type="checkbox"
                    checked={integration.is_enabled}
                    onChange={() => handleToggle(integration)}
                  />
                  <span className="toggle-slider"></span>
                </label>
              </div>
              <div className="card-body">
                <p className="integration-status">
                  状态: {integration.is_enabled ? '已启用' : '已禁用'}
                </p>
                {integration.last_successful_poll && (
                  <p className="last-sync">
                    最后同步: {new Date(integration.last_successful_poll).toLocaleString()}
                  </p>
                )}
              </div>
              <div className="card-actions">
                <button className="btn btn-secondary btn-sm">测试</button>
                <button className="btn btn-danger btn-sm" onClick={() => handleDelete(integration.id)}>
                  删除
                </button>
              </div>
            </div>
          );
        })}
      </div>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>添加新集成</h2>
              <button className="close-btn" onClick={() => setShowModal(false)}>×</button>
            </div>
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label>名称</label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>数据源类型</label>
                <select
                  value={formData.source_type}
                  onChange={handleSourceTypeChange}
                >
                  {sourceTypes.map((type) => (
                    <option key={type.value} value={type.value}>
                      {type.icon} {type.label}
                    </option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>
                  配置 (JSON)
                  <button type="button" className="btn-link" onClick={resetToTemplate}>
                    重置模板
                  </button>
                </label>
                <textarea
                  value={configJson}
                  onChange={handleConfigChange}
                  rows={8}
                  className={jsonError ? 'error' : ''}
                />
                {jsonError && <span className="error-message">{jsonError}</span>}
                <small>修改配置或点击"重置模板"恢复默认配置</small>
              </div>
              <div className="form-actions">
                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>
                  取消
                </button>
                <button type="submit" className="btn btn-primary">
                  添加
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default Integration;
