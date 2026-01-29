/**
 * AI Ops Platform - Settings Page
 * 智能运维平台 - 系统设置页面
 * 
 * 功能描述 / Function Description:
 * - 刷新间隔设置 / Refresh Interval Setting
 * - 主题切换 / Theme Switching
 * - 通知设置 / Notification Settings
 * - 邮件配置 / Email Configuration
 * - 设置持久化 / Settings Persistence
 * 
 * @author AI Ops Team
 * @version 1.0.0
 * @license MIT
 * @copyright 2024 AI Ops Platform
 */

import React, { useState, useEffect } from 'react';
import './Settings.css';

const STORAGE_KEY = 'ops_platform_settings';

const defaultSettings = {
  refreshInterval: 30,
  theme: 'light',
  enableNotifications: true,
  enableEmail: false,
  email: '',
};

function Settings() {
  const [settings, setSettings] = useState(defaultSettings);
  const [originalSettings, setOriginalSettings] = useState(defaultSettings);
  const [saved, setSaved] = useState(false);
  const [notificationPermission, setNotificationPermission] = useState('default');

  // 加载设置
  useEffect(() => {
    const savedSettings = localStorage.getItem(STORAGE_KEY);
    if (savedSettings) {
      try {
        const parsed = JSON.parse(savedSettings);
        setSettings({ ...defaultSettings, ...parsed });
        setOriginalSettings({ ...defaultSettings, ...parsed });
      } catch (e) {
        console.error('Failed to parse settings:', e);
      }
    }
  }, []);

  // 请求通知权限
  useEffect(() => {
    if ('Notification' in window) {
      setNotificationPermission(Notification.permission);
    }
  }, []);

  // 主题即时预览
  useEffect(() => {
    const body = document.body;
    if (settings.theme === 'dark') {
      body.classList.add('dark-theme');
    } else if (settings.theme === 'light') {
      body.classList.remove('dark-theme');
    } else {
      // 跟随系统 - 检测系统主题
      const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
      if (isDark) {
        body.classList.add('dark-theme');
      } else {
        body.classList.remove('dark-theme');
      }
    }
  }, [settings.theme]);

  const handleChange = (key, value) => {
    setSettings({ ...settings, [key]: value });
    setSaved(false);
  };

  const handleSave = () => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(settings));
    setOriginalSettings(settings);
    setSaved(true);

    // 请求通知权限
    if (settings.enableNotifications && notificationPermission !== 'granted') {
      Notification.requestPermission().then(permission => {
        setNotificationPermission(permission);
      });
    }

    setTimeout(() => setSaved(false), 3000);
  };

  const handleReset = () => {
    if (window.confirm('确定要恢复默认设置吗？')) {
      setSettings(defaultSettings);
      setOriginalSettings(defaultSettings);
      localStorage.removeItem(STORAGE_KEY);
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
    }
  };

  const isDirty = JSON.stringify(settings) !== JSON.stringify(originalSettings);

  return (
    <div className="settings-page">
      <div className="page-header">
        <h1>系统设置</h1>
        <p>配置系统参数和用户偏好</p>
      </div>

      <div className="settings-sections">
        <div className="settings-section">
          <h2>基本设置</h2>
          <div className="setting-item">
            <div className="setting-label">
              <label>刷新间隔 (秒)</label>
              <span className="setting-hint">告警列表自动刷新间隔</span>
            </div>
            <input
              type="number"
              value={settings.refreshInterval}
              onChange={(e) => handleChange('refreshInterval', parseInt(e.target.value) || 30)}
              min="10"
              max="300"
              className="setting-input"
            />
          </div>
          <div className="setting-item">
            <div className="setting-label">
              <label>主题</label>
              <span className="setting-hint">立即预览效果</span>
            </div>
            <select
              value={settings.theme}
              onChange={(e) => handleChange('theme', e.target.value)}
              className="setting-input"
            >
              <option value="light">浅色</option>
              <option value="dark">深色</option>
              <option value="auto">跟随系统</option>
            </select>
          </div>
        </div>

        <div className="settings-section">
          <h2>通知设置</h2>
          <div className="setting-item">
            <div className="setting-label">
              <label>启用桌面通知</label>
              {notificationPermission === 'denied' && (
                <span className="setting-warning">浏览器通知已被禁用，请在浏览器设置中开启</span>
              )}
            </div>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={settings.enableNotifications}
                onChange={(e) => handleChange('enableNotifications', e.target.checked)}
                disabled={notificationPermission === 'denied'}
              />
              <span className="toggle-slider"></span>
            </label>
          </div>
          <div className="setting-item">
            <label>启用邮件通知</label>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={settings.enableEmail}
                onChange={(e) => handleChange('enableEmail', e.target.checked)}
              />
              <span className="toggle-slider"></span>
            </label>
          </div>
          {settings.enableEmail && (
            <div className="setting-item">
              <label>邮箱地址</label>
              <input
                type="email"
                value={settings.email}
                onChange={(e) => handleChange('email', e.target.value)}
                placeholder="your@email.com"
                className="setting-input"
              />
            </div>
          )}
        </div>

        <div className="settings-section">
          <h2>数据管理</h2>
          <div className="setting-item">
            <label>当前版本</label>
            <span className="setting-value">AI Ops Platform v1.0.0</span>
          </div>
          <div className="setting-item">
            <label>数据状态</label>
            <span className={`setting-value ${isDirty ? 'unsaved' : 'saved'}`}>
              {isDirty ? '未保存' : '已保存'}
            </span>
          </div>
        </div>

        <div className="settings-actions">
          <button className="btn btn-secondary" onClick={handleReset}>
            恢复默认
          </button>
          <button
            className={`btn ${isDirty ? 'btn-primary' : 'btn-disabled'}`}
            onClick={handleSave}
            disabled={!isDirty}
          >
            {saved ? '✓ 已保存' : '保存设置'}
          </button>
        </div>
      </div>
    </div>
  );
}

export default Settings;
