/**
 * AI Ops Platform - Alert Detail Page
 * 智能运维平台 - 告警详情页面
 * 
 * 功能描述 / Function Description:
 * - 告警详细信息展示 / Alert Detail Display
 * - 告警元数据 / Alert Metadata
 * - 告警确认操作 / Alert Acknowledge Action
 * - 相关告警链接 / Related Alert Links
 * - 时间线展示 / Timeline Display
 * 
 * @author AI Ops Team
 * @version 1.0.0
 * @license MIT
 * @copyright 2024 AI Ops Platform
 */

import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { alertsAPI } from '../services/api';
import { format } from 'date-fns';
import './AlertDetail.css';

function AlertDetail() {
  const { id } = useParams();
  const [alert, setAlert] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAlert();
  }, [id]);

  const loadAlert = async () => {
    try {
      const response = await alertsAPI.get(id);
      setAlert(response.data);
    } catch (error) {
      console.error('Failed to load alert:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAcknowledge = async () => {
    try {
      await alertsAPI.acknowledge(id);
      loadAlert();
    } catch (error) {
      console.error('Failed to acknowledge:', error);
    }
  };

  if (loading) {
    return <div className="loading">加载中...</div>;
  }

  if (!alert) {
    return <div className="error">告警不存在</div>;
  }

  const severityColors = {
    critical: '#ef4444',
    warning: '#f59e0b',
    info: '#3b82f6',
    unknown: '#6b7280',
  };

  return (
    <div className="alert-detail-page">
      <div className="detail-header">
        <Link to="/alerts" className="back-link">← 返回列表</Link>
        <div className="header-content">
          <span
            className="severity-badge"
            style={{ background: severityColors[alert.severity] }}
          >
            {alert.severity}
          </span>
          <h1>{alert.title}</h1>
          <p className="alert-id">ID: {alert.id}</p>
        </div>
        <div className="header-actions">
          {alert.status === 'firing' && (
            <button className="btn btn-primary" onClick={handleAcknowledge}>
              确认告警
            </button>
          )}
        </div>
      </div>

      <div className="detail-grid">
        <div className="detail-section">
          <h3>基本信息</h3>
          <div className="info-grid">
            <div className="info-item">
              <label>来源</label>
              <span>{alert.source}</span>
            </div>
            <div className="info-item">
              <label>状态</label>
              <span>{alert.status}</span>
            </div>
            <div className="info-item">
              <label>实体类型</label>
              <span>{alert.entity_type || '-'}</span>
            </div>
            <div className="info-item">
              <label>实体ID</label>
              <span>{alert.entity_id || '-'}</span>
            </div>
            <div className="info-item">
              <label>开始时间</label>
              <span>
                {alert.starts_at ? format(new Date(alert.starts_at), 'yyyy-MM-dd HH:mm:ss') : '-'}
              </span>
            </div>
            <div className="info-item">
              <label>结束时间</label>
              <span>
                {alert.ends_at ? format(new Date(alert.ends_at), 'yyyy-MM-dd HH:mm:ss') : '-'}
              </span>
            </div>
          </div>
        </div>

        <div className="detail-section">
          <h3>描述</h3>
          <p className="description">{alert.description || '暂无描述'}</p>
        </div>

        {alert.labels && Object.keys(alert.labels).length > 0 && (
          <div className="detail-section">
            <h3>标签</h3>
            <div className="labels-list">
              {Object.entries(alert.labels).map(([key, value]) => (
                <span key={key} className="label-tag">
                  {key}: {value}
                </span>
              ))}
            </div>
          </div>
        )}

        {alert.annotations && Object.keys(alert.annotations).length > 0 && (
          <div className="detail-section">
            <h3>注解</h3>
            <div className="annotations-list">
              {Object.entries(alert.annotations).map(([key, value]) => (
                <div key={key} className="annotation-item">
                  <label>{key}</label>
                  <span>{value}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {alert.raw_data && (
          <div className="detail-section">
            <h3>原始数据</h3>
            <pre className="raw-data">
              {JSON.stringify(alert.raw_data, null, 2)}
            </pre>
          </div>
        )}
      </div>
    </div>
  );
}

export default AlertDetail;
