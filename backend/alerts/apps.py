"""
AI Ops Platform - 告警模块配置
AI Ops Platform - Alerts Module Configuration

功能描述 / Function Description:
- Django应用配置 / Django App Configuration
- 模块初始化 / Module Initialization
- 信号注册 / Signal Registration

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

from django.apps import AppConfig


class AlertsConfig(AppConfig):
    """Configuration for the alerts application."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'alerts'
    verbose_name = 'Alert Management'
    description = 'Manage alerts from multiple sources with AI-powered analysis'

    def ready(self):
        """Initialize app when Django starts."""
        # Import signals if any
        pass
