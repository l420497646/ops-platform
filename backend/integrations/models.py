"""
AI Ops Platform - 集成数据模型
AI Ops Platform - Integration Data Models

功能描述 / Function Description:
- 告警源枚举定义 / Alert Source Enumeration
- Webhook端点配置 / Webhook Endpoint Configuration
- 源凭据管理 / Source Credential Management
- 同步历史记录 / Sync History Records

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""



from django.db import models
import uuid


class AlertSource(models.TextChoices):
    """Enum for alert source types."""
    PROMETHEUS = 'prometheus', 'Prometheus Alertmanager'
    GRAFANA = 'grafana', 'Grafana Alerting'
    HUAWEI_CLOUD = 'huawei_cloud', 'Huawei Cloud CES'


class WebhookEndpoint(models.Model):
    """Stores webhook endpoint configurations for receiving alerts."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source = models.CharField(max_length=20, choices=AlertSource.choices)
    name = models.CharField(max_length=100)
    endpoint_url = models.CharField(max_length=500)
    secret_key = models.CharField(max_length=256, blank=True)

    is_enabled = models.BooleanField(default=True)
    verify_ssl = models.BooleanField(default=True)

    # Statistics
    total_requests = models.IntegerField(default=0)
    failed_requests = models.IntegerField(default=0)
    last_request_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'webhook_endpoints'
        verbose_name = 'Webhook Endpoint'
        verbose_name_plural = 'Webhook Endpoints'

    def __str__(self):
        return f"{self.name} ({self.source})"


class SourceCredential(models.Model):
    """Stores credentials for external alert sources (encrypted)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source = models.CharField(max_length=20, choices=AlertSource.choices, unique=True)
    name = models.CharField(max_length=100)

    # Encrypted credentials stored as JSON
    credentials = models.JSONField(default=dict)

    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'source_credentials'
        verbose_name = 'Source Credential'
        verbose_name_plural = 'Source Credentials'

    def __str__(self):
        return f"{self.name} ({self.source})"


class SyncHistory(models.Model):
    """Tracks synchronization history with external sources."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source = models.CharField(max_length=20, choices=AlertSource.choices)

    sync_type = models.CharField(max_length=20)  # 'poll', 'webhook', 'manual'
    status = models.CharField(max_length=20)  # 'success', 'partial', 'failed'

    alerts_processed = models.IntegerField(default=0)
    alerts_failed = models.IntegerField(default=0)

    started_at = models.DateTimeField()
    completed_at = models.DateTimeField(null=True, blank=True)
    duration_ms = models.IntegerField(null=True, blank=True)

    error_message = models.TextField(blank=True)
    metadata = models.JSONField(default=dict)

    class Meta:
        db_table = 'sync_history'
        ordering = ['-started_at']
        indexes = [
            models.Index(fields=['source', '-started_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.source} sync at {self.started_at}"
