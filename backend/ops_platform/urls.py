"""
AI Ops Platform - URL路由配置
AI Ops Platform - URL Routing Configuration

功能描述 / Function Description:
- Django管理后台路由 / Django Admin Routes
- JWT认证端点配置 / JWT Authentication Endpoints
- 告警管理路由 / Alert Management Routes
- AI分析路由 / AI Analysis Routes
- 集成管理路由 / Integration Management Routes

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

urlpatterns = [
    # Django Admin
    path('admin/', admin.site.urls),

    # JWT Authentication Endpoints
    path('api/v1/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/v1/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/v1/auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),

    # Local Apps
    path('api/v1/alerts/', include('alerts.urls')),
    path('api/v1/ai/', include('ai_analysis.urls')),
    path('api/v1/integrations/', include('integrations.urls')),
]
