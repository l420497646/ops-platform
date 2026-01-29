"""
AI Ops Platform - ASGI配置
AI Ops Platform - ASGI Configuration

功能描述 / Function Description:
- ASGI应用入口配置 / ASGI Application Entry
- HTTP协议支持 / HTTP Protocol Support
- WebSocket协议支持 / WebSocket Protocol Support
- 认证中间件堆栈 / Authentication Middleware Stack

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ops_platform.settings')

# Initialize Django ASGI application early to ensure the AppRegistry
# is populated before importing code that may import ORM models.
django_asgi_app = get_asgi_application()

# Import after Django is initialized
from alerts.routing import websocket_urlpatterns

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AuthMiddlewareStack(
        URLRouter(
            websocket_urlpatterns
        )
    ),
})
