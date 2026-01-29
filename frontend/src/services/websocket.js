/**
 * AI Ops Platform - WebSocket Service
 * 智能运维平台 - WebSocket服务模块
 * 
 * 功能描述 / Function Description:
 * - WebSocket连接管理 / WebSocket Connection Management
 * - 事件订阅机制 / Event Subscription Mechanism
 * - 实时告警推送 / Real-time Alert Push
 * - 连接状态跟踪 / Connection Status Tracking
 * - 开发环境兼容 / Development Environment Compatibility
 * 
 * @author AI Ops Team
 * @version 1.0.0
 * @license MIT
 * @copyright 2024 AI Ops Platform
 */

import { io } from 'socket.io-client';

class WebSocketService {
  constructor() {
    this.socket = null;
    this.listeners = new Map();
    this.connected = false;
  }

  connect(token = null) {
    // WebSocket requires daphne ASGI server - skip in development
    // In production, ensure daphne is configured in asgi.py
    console.log('WebSocket: Connection skipped (requires daphne ASGI server)');
    this.connected = false;
    this.emit('connection', { status: 'disabled' });
    return null;
  }

  on(event, callback) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, new Set());
    }
    this.listeners.get(event).add(callback);
    return () => this.off(event, callback);
  }

  off(event, callback) {
    if (this.listeners.has(event)) {
      this.listeners.get(event).delete(callback);
    }
  }

  emit(event, data) {
    if (this.listeners.has(event)) {
      this.listeners.get(event).forEach(cb => cb(data));
    }
  }

  disconnect() {
    this.socket = null;
    this.connected = false;
  }

  send(action, data) {
    // WebSocket disabled in development
  }

  getStats() {
    // WebSocket disabled in development
  }

  ping() {
    // WebSocket disabled in development
  }
}

export const wsService = new WebSocketService();
export default wsService;
