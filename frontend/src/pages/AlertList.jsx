/**
 * AI Ops Platform - Alert List Page
 * 智能运维平台 - 告警列表页面
 * 
 * 功能描述 / Function Description:
 * - 告警列表展示 / Alert List Display
 * - 多维度过滤 / Multi-dimensional Filtering
 * - 分页导航 / Pagination Navigation
 * - 状态批量操作 / Bulk Status Operations
 * - 实时数据更新 / Real-time Data Update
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
import AlertTable from '../components/AlertTable';
import './AlertList.css';

function AlertList() {
  const { loading, filters, setFilters } = useAlerts();
  const [alerts, setAlerts] = useState([]);
  const [pagination, setPagination] = useState({ page: 1, page_size: 20, total: 0 });

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await alertsAPI.list({
          page: pagination.page,
          page_size: pagination.page_size,
          ...Object.fromEntries(
            Object.entries(filters).filter(([_, v]) => v)
          ),
        });
        setAlerts(response.data.results || []);
        setPagination(prev => ({ ...prev, total: response.data.count || 0 }));
      } catch (error) {
        console.error('Failed to fetch alerts:', error);
        setAlerts([]);
      }
    };
    fetchData();
  }, [pagination.page, filters]);

  const handleFilterChange = (key, value) => {
    setFilters({ [key]: value });
    setPagination({ ...pagination, page: 1 });
  };

  const handleBulkAcknowledge = async () => {
    const selectedIds = alerts.filter(a => a.status === 'firing').map(a => a.id);
    if (selectedIds.length > 0) {
      await alertsAPI.bulkAcknowledge(selectedIds);
      // 重新获取数据
      const response = await alertsAPI.list({
        page: pagination.page,
        page_size: pagination.page_size,
        ...Object.fromEntries(
          Object.entries(filters).filter(([_, v]) => v)
        ),
      });
      setAlerts(response.data.results || []);
    }
  };

  return (
    <div className="alert-list-page">
      <div className="page-header">
        <div>
          <h1>告警列表</h1>
          <p>查看和管理所有告警信息</p>
        </div>
        <div className="header-actions">
          <button className="btn btn-secondary" onClick={handleBulkAcknowledge}>
            批量确认
          </button>
        </div>
      </div>

      <div className="filters-bar">
        <select
          className="filter-select"
          value={filters.status}
          onChange={(e) => handleFilterChange('status', e.target.value)}
        >
          <option value="">所有状态</option>
          <option value="firing">触发中</option>
          <option value="pending">待处理</option>
          <option value="acknowledged">已确认</option>
          <option value="resolved">已解决</option>
        </select>

        <select
          className="filter-select"
          value={filters.severity}
          onChange={(e) => handleFilterChange('severity', e.target.value)}
        >
          <option value="">所有级别</option>
          <option value="critical">严重</option>
          <option value="warning">警告</option>
          <option value="info">信息</option>
        </select>

        <select
          className="filter-select"
          value={filters.source}
          onChange={(e) => handleFilterChange('source', e.target.value)}
        >
          <option value="">所有来源</option>
          <option value="prometheus">Prometheus</option>
          <option value="grafana">Grafana</option>
          <option value="huawei_cloud">Huawei Cloud</option>
        </select>

        <input
          type="text"
          className="filter-input"
          placeholder="搜索告警..."
          value={filters.search}
          onChange={(e) => handleFilterChange('search', e.target.value)}
        />
      </div>

      <AlertTable alerts={alerts} loading={loading} />

      {pagination.total > pagination.page_size && (
        <div className="pagination">
          <button
            className="btn btn-secondary"
            disabled={pagination.page === 1}
            onClick={() => setPagination({ ...pagination, page: pagination.page - 1 })}
          >
            上一页
          </button>
          <span className="pagination-info">
            第 {pagination.page} 页 / 共 {Math.ceil(pagination.total / pagination.page_size)} 页
          </span>
          <button
            className="btn btn-secondary"
            disabled={pagination.page * pagination.page_size >= pagination.total}
            onClick={() => setPagination({ ...pagination, page: pagination.page + 1 })}
          >
            下一页
          </button>
        </div>
      )}
    </div>
  );
}

export default AlertList;
