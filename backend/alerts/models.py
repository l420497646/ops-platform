"""
AI Ops Platform - Alert Data Models
智能运维平台 - 告警数据模型

功能描述 / Function Description:
- 告警实体定义 / Alert entity definition
- 告警历史记录 / Alert history tracking
- 集成配置模型 / Integration configuration model
- 用户模型扩展 / Extended user model

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.conf import settings
from django.utils import timezone
import uuid


class UserManager(BaseUserManager):
    """Custom user manager for the User model."""

    def create_user(self, email, password=None, **extra_fields):
        """Create and return a regular user."""
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """Create and return a superuser."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Custom user model for the ops platform."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, unique=True)
    role = models.CharField(
        max_length=20,
        choices=[
            ('admin', 'Administrator'),
            ('analyst', 'Analyst'),
            ('viewer', 'Viewer'),
        ],
        default='viewer'
    )
    preferences = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Reset username field and use email as primary identifier
    username = None
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.email


class AlertSource(models.TextChoices):
    """Enum for alert source types."""
    PROMETHEUS = 'prometheus', 'Prometheus Alertmanager'
    GRAFANA = 'grafana', 'Grafana Alerting'
    HUAWEI_CLOUD = 'huawei_cloud', 'Huawei Cloud CES'


class AlertSeverity(models.TextChoices):
    """Enum for alert severity levels."""
    CRITICAL = 'critical', 'Critical'
    WARNING = 'warning', 'Warning'
    INFO = 'info', 'Info'
    UNKNOWN = 'unknown', 'Unknown'


class AlertStatus(models.TextChoices):
    """Enum for alert status."""
    FIRING = 'firing', 'Firing'
    PENDING = 'pending', 'Pending'
    RESOLVED = 'resolved', 'Resolved'
    ACKNOWLEDGED = 'acknowledged', 'Acknowledged'


class Alert(models.Model):
    """Main alert model for storing normalized alerts."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    fingerprint = models.CharField(max_length=256, db_index=True)
    title = models.CharField(max_length=500)
    description = models.TextField(blank=True)

    source = models.CharField(
        max_length=20,
        choices=AlertSource.choices,
        db_index=True
    )
    source_id = models.CharField(max_length=256, blank=True)

    severity = models.CharField(
        max_length=20,
        choices=AlertSeverity.choices,
        default=AlertSeverity.UNKNOWN,
        db_index=True
    )
    status = models.CharField(
        max_length=20,
        choices=AlertStatus.choices,
        default=AlertStatus.FIRING,
        db_index=True
    )

    entity_type = models.CharField(max_length=100, blank=True)
    entity_id = models.CharField(max_length=256, blank=True)

    labels = models.JSONField(default=dict)
    annotations = models.JSONField(default=dict)

    starts_at = models.DateTimeField(db_index=True)
    ends_at = models.DateTimeField(null=True, blank=True)

    # AI Analysis Results
    ai_classification = models.CharField(max_length=50, blank=True)
    ai_confidence = models.FloatField(null=True, blank=True)
    ai_correlation_group = models.CharField(max_length=100, blank=True)
    ai_root_cause = models.TextField(blank=True)
    ai_summary = models.TextField(blank=True)
    analyzed_at = models.DateTimeField(null=True, blank=True)

    # Audit fields
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    acknowledged_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='acknowledged_alerts'
    )
    acknowledged_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'alerts'
        ordering = ['-starts_at']
        indexes = [
            models.Index(fields=['status', 'severity', '-created_at']),
            models.Index(fields=['source', '-created_at']),
            models.Index(fields=['fingerprint']),
        ]

    def __str__(self):
        return f"{self.title} ({self.severity})"


class AlertAcknowledgment(models.Model):
    """Tracks alert acknowledgments."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, related_name='acknowledgments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'alert_acknowledgments'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.alert.title} acknowledged by {self.user.email}"


class AlertHistory(models.Model):
    """Tracks alert status changes."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, related_name='history')
    previous_status = models.CharField(max_length=20, choices=AlertStatus.choices)
    new_status = models.CharField(max_length=20, choices=AlertStatus.choices)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'alert_history'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.alert.title}: {self.previous_status} -> {self.new_status}"


class IntegrationConfig(models.Model):
    """Stores configuration for external alert sources."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source = models.CharField(max_length=20, choices=AlertSource.choices, unique=True)
    name = models.CharField(max_length=100)
    is_enabled = models.BooleanField(default=True)
    config = models.JSONField(default=dict)
    credentials = models.JSONField(default=dict, blank=True)

    last_poll_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'integration_configs'
        verbose_name = 'Integration Configuration'
        verbose_name_plural = 'Integration Configurations'

    def __str__(self):
        return f"{self.name} ({self.source})"
