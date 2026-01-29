"""
AI Ops Platform - AI分析数据模型
AI Ops Platform - AI Analysis Data Models

功能描述 / Function Description:
- AI分析结果存储 / AI Analysis Result Storage
- 分类结果记录 / Classification Result Records
- 关联分析记录 / Correlation Analysis Records
- 根因分析记录 / Root Cause Analysis Records
- 分析配置存储 / Analysis Configuration Storage

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""



from django.db import models
import uuid


class AIAnalysisResult(models.Model):
    """Stores AI analysis results for alerts."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    alert_id = models.UUIDField(db_index=True)

    # Classification
    classification_type = models.CharField(max_length=50)
    classification_confidence = models.FloatField()
    classification_labels = models.JSONField(default=list)

    # Correlation
    correlation_group_id = models.CharField(max_length=100, blank=True)
    correlated_alerts = models.JSONField(default=list)
    correlation_score = models.FloatField(null=True, blank=True)

    # Root Cause Analysis
    root_cause = models.TextField(blank=True)
    root_cause_confidence = models.FloatField(null=True, blank=True)
    root_cause_evidence = models.JSONField(default=list)

    # Summary
    summary = models.TextField(blank=True)
    recommendations = models.JSONField(default=list)

    # Metadata
    model_used = models.CharField(max_length=100)
    processing_time_ms = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ai_analysis_results'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['alert_id']),
            models.Index(fields=['classification_type']),
        ]

    def __str__(self):
        return f"AI Analysis for {self.alert_id}"


class AlertCorrelationGroup(models.Model):
    """Groups of correlated alerts."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    group_hash = models.CharField(max_length=64, unique=True)
    representative_alert_id = models.UUIDField()

    # Group characteristics
    common_labels = models.JSONField(default=dict)
    common_pattern = models.TextField(blank=True)

    # Analysis
    root_cause_hypothesis = models.TextField(blank=True)
    affected_services = models.JSONField(default=list)

    # Statistics
    alert_count = models.IntegerField(default=0)
    first_alert_at = models.DateTimeField()
    last_alert_at = models.DateTimeField()

    # Status
    is_resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'alert_correlation_groups'
        ordering = ['-last_alert_at']
        indexes = [
            models.Index(fields=['group_hash']),
            models.Index(fields=['is_resolved']),
        ]

    def __str__(self):
        return f"Correlation Group {self.group_hash[:8]} ({self.alert_count} alerts)"


class AIModelConfig(models.Model):
    """Configuration for AI models."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    provider = models.CharField(max_length=50)  # 'openai', 'local', 'huggingface'
    model_type = models.CharField(max_length=50)  # 'classification', 'correlation', 'summary', 'root_cause'

    config = models.JSONField(default=dict)
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'ai_model_configs'
        verbose_name = 'AI Model Configuration'
        verbose_name_plural = 'AI Model Configurations'

    def __str__(self):
        return f"{self.name} ({self.provider})"
