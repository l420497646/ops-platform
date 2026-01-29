"""
AI Ops Platform - AI分析API路由配置
AI Ops Platform - AI Analysis API URL Configuration

功能描述 / Function Description:
- AI分析ViewSet路由 / AI Analysis ViewSet Routing
- 分类端点 / Classification Endpoints
- 关联分析端点 / Correlation Analysis Endpoints
- 根因分析端点 / Root Cause Analysis Endpoints
- 摘要生成端点 / Summarization Endpoints

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""


from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'', views.AIAnalysisViewSet, basename='ai-analysis')

urlpatterns = [
    path('', include(router.urls)),
]
