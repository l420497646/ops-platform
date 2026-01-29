"""
AI Ops Platform - 告警序列化器
AI Ops Platform - Alert Serializers

功能描述 / Function Description:
- 告警数据序列化 / Alert Data Serialization
- 创建/更新/验证序列化 / Create/Update/Validation Serialization
- 集成配置序列化 / Integration Configuration Serialization
- 统计数据序列化 / Statistics Serialization
- Webhook负载验证 / Webhook Payload Validation
- AI分析结果序列化 / AI Analysis Result Serialization

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

from rest_framework import serializers
from django.utils import timezone
from .models import Alert, IntegrationConfig


class AlertSerializer(serializers.ModelSerializer):
    """Serializer for Alert model."""
    is_active = serializers.BooleanField(read_only=True)
    duration_seconds = serializers.SerializerMethodField()
    
    class Meta:
        model = Alert
        fields = [
            'id', 'fingerprint', 'source', 'source_id', 'title', 'description',
            'severity', 'status', 'entity_type', 'entity_id',
            'starts_at', 'ends_at', 'acknowledged_at', 'acknowledged_by',
            'labels', 'annotations', 'raw_data',
            'ai_classification', 'ai_confidence', 'ai_root_cause',
            'ai_summary', 'correlation_group_id',
            'is_active', 'duration_seconds',
            'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'fingerprint', 'created_at', 'updated_at',
            'ai_classification', 'ai_confidence', 'ai_root_cause',
            'ai_summary', 'correlation_group_id',
        ]
    
    def get_duration_seconds(self, obj):
        """Calculate alert duration in seconds."""
        if obj.ends_at:
            return (obj.ends_at - obj.starts_at).total_seconds()
        elif obj.starts_at:
            return (timezone.now() - obj.starts_at).total_seconds()
        return None


class AlertCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating alerts via webhook."""
    
    class Meta:
        model = Alert
        fields = [
            'source', 'source_id', 'title', 'description',
            'severity', 'status', 'entity_type', 'entity_id',
            'starts_at', 'ends_at', 'labels', 'annotations', 'raw_data',
        ]
    
    def validate_severity(self, value):
        valid_severities = ['critical', 'warning', 'info', 'unknown']
        if value not in valid_severities:
            raise serializers.ValidationError(
                f"Invalid severity. Must be one of: {valid_severities}"
            )
        return value
    
    def validate_status(self, value):
        valid_statuses = ['firing', 'resolved', 'pending', 'unknown']
        if value not in valid_statuses:
            raise serializers.ValidationError(
                f"Invalid status. Must be one of: {valid_statuses}"
            )
        return value


class AlertUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating alerts."""
    
    class Meta:
        model = Alert
        fields = ['status', 'acknowledged_at', 'acknowledged_by', 'labels', 'annotations']


class IntegrationConfigSerializer(serializers.ModelSerializer):
    """Serializer for IntegrationConfig model."""
    password = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = IntegrationConfig
        fields = [
            'id', 'name', 'source_type', 'is_enabled',
            'config', 'headers',
            'last_successful_poll', 'poll_errors',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'last_successful_poll', 'poll_errors', 'created_at', 'updated_at']


class AlertStatisticsSerializer(serializers.Serializer):
    """Serializer for alert statistics."""
    total_alerts = serializers.IntegerField()
    active_alerts = serializers.IntegerField()
    resolved_alerts = serializers.IntegerField()
    by_severity = serializers.DictField()
    by_source = serializers.DictField()
    by_status = serializers.DictField()


class WebhookPayloadSerializer(serializers.Serializer):
    """Serializer for webhook payload validation."""
    source = serializers.CharField(required=True)
    alerts = serializers.ListField(
        child=serializers.DictField(),
        required=True,
        min_length=1
    )


class AIAnalysisResultSerializer(serializers.Serializer):
    """Serializer for AI analysis results."""
    analysis_id = serializers.CharField()
    classification = serializers.CharField(required=False)
    priority = serializers.IntegerField(required=False)
    confidence = serializers.FloatField(required=False)
    root_causes = serializers.ListField(child=serializers.CharField(), required=False)
    suggested_actions = serializers.ListField(child=serializers.CharField(), required=False)
    summary = serializers.CharField(required=False)
