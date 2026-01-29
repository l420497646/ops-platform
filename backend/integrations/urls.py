"""
AI Ops Platform - 集成API路由配置
AI Ops Platform - Integration API URL Configuration

功能描述 / Function Description:
- 集成源ViewSet路由 / Integration Source ViewSet Routing
- Webhook端点路由 / Webhook Endpoint Routes
- 同步历史路由 / Sync History Routes

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""


from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'sources', views.IntegrationSourceViewSet, basename='integration-source')
router.register(r'webhooks', views.WebhookEndpointViewSet, basename='webhook')
router.register(r'sync', views.SyncHistoryViewSet, basename='sync')

urlpatterns = [
    path('', include(router.urls)),
]
