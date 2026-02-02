"""
AI Ops Platform - 集成序列化器
AI Ops Platform - Integration Serializers

功能描述 / Function Description:
- 集成源凭证序列化器 / Source Credential Serializer
- Webhook端点序列化器 / Webhook Endpoint Serializer

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

from rest_framework import serializers
from .models import SourceCredential, WebhookEndpoint


class SourceCredentialSerializer(serializers.ModelSerializer):
    """集成源凭证序列化器"""
    
    class Meta:
        model = SourceCredential
        fields = [
            'id',
            'name',
            'source',
            'credentials',
            'is_active',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_credentials(self, value):
        """验证凭证数据"""
        if not isinstance(value, dict):
            raise serializers.ValidationError("凭证数据必须是JSON对象")
        return value


class WebhookEndpointSerializer(serializers.ModelSerializer):
    """Webhook端点序列化器"""
    
    class Meta:
        model = WebhookEndpoint
        fields = [
            'id',
            'name',
            'source',
            'endpoint_url',
            'secret_key',
            'is_enabled',
            'verify_ssl',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_url(self, value):
        """验证URL格式"""
        if not value.startswith(('http://', 'https://')):
            raise serializers.ValidationError("URL必须以http://或https://开头")
        return value