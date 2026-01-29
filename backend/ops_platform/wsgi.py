"""
AI Ops Platform - WSGI配置
AI Ops Platform - WSGI Configuration

功能描述 / Function Description:
- WSGI应用入口配置 / WSGI Application Entry
- 生产环境HTTP服务器支持 / Production HTTP Server Support
- 与Gunicorn/uWSGI服务器集成 / Integration with Gunicorn/uWSGI

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ops_platform.settings')

application = get_wsgi_application()
