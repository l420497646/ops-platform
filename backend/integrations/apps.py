"""
AI Ops Platform - 集成模块配置
AI Ops Platform - Integration Module Configuration

功能描述 / Function Description:
- Django应用配置 / Django App Configuration
- 模块初始化 / Module Initialization
- 服务注册 / Service Registration

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

from django.apps import AppConfig


class IntegrationsConfig(AppConfig):
    """Configuration for the integrations application."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'integrations'
    verbose_name = 'External Integrations'
    description = 'Connect to external alert sources (Prometheus, Grafana, Huawei Cloud)'

    def ready(self):
        """Initialize app when Django starts."""
        pass
