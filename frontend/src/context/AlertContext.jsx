/**
 * AI Ops Platform - Alert Context
 * 智能运维平台 - 告警上下文
 * 
 * 功能描述 / Function Description:
 * - 全局告警状态管理 / Global Alert State Management
 * - API服务集成 / API Service Integration
 * - WebSocket实时更新 / WebSocket Real-time Update
 * - 过滤器管理 / Filter Management
 * - 告警数据分发 / Alert Data Distribution
 * 
 * @author AI Ops Team
 * @version 1.0.0
 * @license MIT
 * @copyright 2024 AI Ops Platform
 */

import React, { createContext, useContext, useReducer, useEffect } from 'react';
import { alertsAPI, healthCheck } from '../services/api';
import wsService from '../services/websocket';

const AlertContext = createContext();

const initialState = {
  alerts: [],
  stats: null,
  activeAlerts: [],
  loading: false,
  error: null,
  wsConnected: false,
  filters: {
    status: '',
    severity: '',
    source: '',
    search: '',
  },
};

function alertReducer(state, action) {
  switch (action.type) {
    case 'SET_LOADING':
      return { ...state, loading: action.payload };
    case 'SET_ERROR':
      return { ...state, error: action.payload, loading: false };
    case 'SET_ALERTS':
      return { ...state, alerts: action.payload, loading: false };
    case 'SET_STATS':
      return { ...state, stats: action.payload };
    case 'SET_ACTIVE_ALERTS':
      return { ...state, activeAlerts: action.payload };
    case 'ADD_ALERT':
      return { ...state, alerts: [action.payload, ...state.alerts] };
    case 'UPDATE_ALERT':
      return {
        ...state,
        alerts: state.alerts.map(a =>
          a.id === action.payload.id ? action.payload : a
        ),
      };
    case 'SET_WS_CONNECTED':
      return { ...state, wsConnected: action.payload };
    case 'SET_FILTERS':
      return { ...state, filters: { ...state.filters, ...action.payload } };
    default:
      return state;
  }
}

export function AlertProvider({ children }) {
  const [state, dispatch] = useReducer(alertReducer, initialState);

  // WebSocket connection
  useEffect(() => {
    wsService.connect();

    const unsubConnect = wsService.on('connection', (data) => {
      dispatch({ type: 'SET_WS_CONNECTED', payload: data.status === 'connected' });
    });

    const unsubCreated = wsService.on('alert_created', (data) => {
      if (data.data) {
        dispatch({ type: 'ADD_ALERT', payload: data.data });
      }
    });

    const unsubStats = wsService.on('stats', (data) => {
      if (data.data) {
        dispatch({ type: 'SET_STATS', payload: data.data });
      }
    });

    return () => {
      unsubConnect();
      unsubCreated();
      unsubStats();
      wsService.disconnect();
    };
  }, []);

  // Load initial stats
  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await alertsAPI.stats();
        dispatch({ type: 'SET_STATS', payload: response.data });
      } catch (error) {
        console.error('Failed to fetch stats:', error);
      }
    };
    fetchStats();
  }, []);

  const value = {
    ...state,
    fetchAlerts: async (params = {}) => {
      dispatch({ type: 'SET_LOADING', payload: true });
      try {
        const response = await alertsAPI.list(params);
        dispatch({ type: 'SET_ALERTS', payload: response.data });
      } catch (error) {
        dispatch({ type: 'SET_ERROR', payload: error.message });
      }
    },
    fetchActiveAlerts: async (params = {}) => {
      try {
        const response = await alertsAPI.active(params);
        dispatch({ type: 'SET_ACTIVE_ALERTS', payload: response.data.alerts || [] });
      } catch (error) {
        console.error('Failed to fetch active alerts:', error);
      }
    },
    acknowledgeAlert: async (id) => {
      try {
        await alertsAPI.acknowledge(id);
      } catch (error) {
        console.error('Failed to acknowledge alert:', error);
      }
    },
    bulkAcknowledge: async (ids) => {
      try {
        await alertsAPI.bulkAcknowledge(ids);
      } catch (error) {
        console.error('Failed to bulk acknowledge:', error);
      }
    },
    setFilters: (filters) => dispatch({ type: 'SET_FILTERS', payload: filters }),
  };

  return (
    <AlertContext.Provider value={value}>
      {children}
    </AlertContext.Provider>
  );
}

export function useAlerts() {
  const context = useContext(AlertContext);
  if (!context) {
    throw new Error('useAlerts must be used within AlertProvider');
  }
  return context;
}
