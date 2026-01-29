"""
AI Ops Platform - WebSocket路由配置
AI Ops Platform - WebSocket Routing Configuration

功能描述 / Function Description:
- WebSocket URL路由定义 / WebSocket URL Routing Definition
- 告警实时更新路由 / Real-time Alert Update Routes
- 告警流式传输路由 / Alert Streaming Routes

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/alerts/$', consumers.AlertConsumer.as_asgi()),
    re_path(r'ws/alerts/stream/$', consumers.AlertStreamConsumer.as_asgi()),
]
