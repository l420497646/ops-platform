"""
AI Ops Platform - 告警API路由配置
AI Ops Platform - Alert API URL Configuration

功能描述 / Function Description:
- 告警ViewSet路由 / Alert ViewSet Routing
- 统计和状态端点 / Statistics and Status Endpoints
- Webhook接收端点 / Webhook Receiver Endpoints
- AI分析端点 / AI Analysis Endpoints
- 健康检查端点 / Health Check Endpoints

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import permissions

from . import views

router = DefaultRouter()
router.register(r'alerts', views.AlertViewSet, basename='alert')
router.register(r'integrations', views.IntegrationConfigViewSet, basename='integration')

# API v1 urlpatterns
urlpatterns = [
    # Router URLs
    path('', include(router.urls)),
    
    # Custom endpoints
    path('stats/', views.AlertStatsView.as_view(), name='alert-stats'),
    path('active/', views.ActiveAlertsView.as_view(), name='active-alerts'),
    path('acknowledge/', views.BulkAcknowledgeView.as_view(), name='bulk-acknowledge'),
    
    # Webhook endpoints
    path('webhook/prometheus/', views.PrometheusWebhookView.as_view(), name='webhook-prometheus'),
    path('webhook/grafana/', views.GrafanaWebhookView.as_view(), name='webhook-grafana'),
    path('webhook/huawei/', views.HuaweiWebhookView.as_view(), name='webhook-huawei'),
    path('webhook/generic/', views.GenericWebhookView.as_view(), name='webhook-generic'),
    
    # AI Analysis endpoints
    path('analyze/', views.AnalyzeAlertView.as_view(), name='analyze-alert'),
    path('analyze/batch/', views.BatchAnalyzeView.as_view(), name='batch-analyze'),
    path('correlate/', views.CorrelateAlertsView.as_view(), name='correlate-alerts'),
    path('summarize/', views.SummarizeAlertsView.as_view(), name='summarize-alerts'),
    
    # Health check
    path('health/', views.AlertHealthCheckView.as_view(), name='alert-health'),
]
