"""
AI Ops Platform - AI分析模块配置
AI Ops Platform - AI Analysis Module Configuration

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


class AiAnalysisConfig(AppConfig):
    """Configuration for the AI analysis application."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ai_analysis'
    verbose_name = 'AI Analysis'
    description = 'AI-powered alert classification, correlation, and root cause analysis'

    def ready(self):
        """Initialize app when Django starts."""
        pass
