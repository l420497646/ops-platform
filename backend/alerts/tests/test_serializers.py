"""
Backend Unit Tests - Serializers

Tests for serializers validation
"""

import pytest
from rest_framework import serializers as drf_serializers
from alerts.serializers import (
    AlertSerializer,
    AlertCreateSerializer,
    WebhookPayloadSerializer,
)
from alerts.models import Alert, User, AlertSeverity, AlertStatus, AlertSource
from django.utils import timezone


class TestAlertSerializer:
    """Test cases for AlertSerializer."""

    def test_alert_serializer_serialization(self, alert_fixture):
        """Test that AlertSerializer correctly serializes an Alert object."""
        alert = alert_fixture
        serializer = AlertSerializer(alert)
        data = serializer.data

        assert data['id'] == str(alert.id)
        assert data['fingerprint'] == alert.fingerprint
        assert data['title'] == alert.title
        assert data['severity'] == alert.severity
        assert data['status'] == alert.status
        assert 'duration_seconds' in data

    def test_alert_serializer_read_only_fields(self):
        """Test that read-only fields cannot be set during deserialization."""
        data = {
            'source': 'prometheus',
            'fingerprint': 'new-fingerprint',
            'title': 'New Alert',
            'id': 'should-be-ignored',
            'starts_at': '2024-01-01T00:00:00Z',
        }
        serializer = AlertSerializer(data=data)

        # Should validate successfully despite read-only fields in data
        assert serializer.is_valid()


class TestAlertCreateSerializer:
    """Test cases for AlertCreateSerializer."""

    def test_alert_create_serializer_required_fields(self):
        """Test that required fields are validated."""
        serializer = AlertCreateSerializer(data={})

        assert not serializer.is_valid()
        assert 'title' in serializer.errors or 'This field is required' in str(serializer.errors)

    def test_alert_create_serializer_valid_severity(self):
        """Test that valid severity values are accepted."""
        for severity in ['critical', 'warning', 'info', 'unknown']:
            data = {
                'source': 'prometheus',
                'source_id': 'test-123',
                'title': 'Test Alert',
                'severity': severity,
                'status': 'firing',
                'starts_at': '2024-01-01T00:00:00Z',
            }
            serializer = AlertCreateSerializer(data=data)
            assert serializer.is_valid(), f"Failed for severity: {severity}"

    def test_alert_create_serializer_invalid_severity(self):
        """Test that invalid severity values are rejected."""
        data = {
            'source': 'prometheus',
            'source_id': 'test-123',
            'title': 'Test Alert',
            'severity': 'invalid',
            'status': 'firing',
            'starts_at': '2024-01-01T00:00:00Z',
        }
        serializer = AlertCreateSerializer(data=data)

        assert not serializer.is_valid()
        assert 'severity' in serializer.errors

    def test_alert_create_serializer_valid_status(self):
        """Test that valid status values are accepted."""
        for status in ['firing', 'resolved', 'pending']:
            data = {
                'source': 'prometheus',
                'source_id': 'test-123',
                'title': 'Test Alert',
                'severity': 'critical',
                'status': status,
                'starts_at': '2024-01-01T00:00:00Z',
            }
            serializer = AlertCreateSerializer(data=data)
            assert serializer.is_valid(), f"Failed for status: {status}"

    def test_alert_create_serializer_invalid_status(self):
        """Test that invalid status values are rejected."""
        data = {
            'source': 'prometheus',
            'source_id': 'test-123',
            'title': 'Test Alert',
            'severity': 'critical',
            'status': 'invalid',
            'starts_at': '2024-01-01T00:00:00Z',
        }
        serializer = AlertCreateSerializer(data=data)

        assert not serializer.is_valid()
        assert 'status' in serializer.errors


class TestWebhookPayloadSerializer:
    """Test cases for WebhookPayloadSerializer."""

    def test_webhook_payload_valid(self):
        """Test that valid webhook payload is accepted."""
        data = {
            'source': 'prometheus',
            'alerts': [
                {
                    'title': 'Test Alert',
                    'severity': 'critical',
                }
            ],
        }
        serializer = WebhookPayloadSerializer(data=data)
        assert serializer.is_valid()

    def test_webhook_payload_missing_source(self):
        """Test that missing source field is rejected."""
        data = {
            'alerts': [
                {
                    'title': 'Test Alert',
                }
            ],
        }
        serializer = WebhookPayloadSerializer(data=data)
        assert not serializer.is_valid()
        assert 'source' in serializer.errors

    def test_webhook_payload_missing_alerts(self):
        """Test that missing alerts field is rejected."""
        data = {
            'source': 'prometheus',
        }
        serializer = WebhookPayloadSerializer(data=data)
        assert not serializer.is_valid()
        assert 'alerts' in serializer.errors

    def test_webhook_payload_empty_alerts(self):
        """Test that empty alerts list is rejected."""
        data = {
            'source': 'prometheus',
            'alerts': [],
        }
        serializer = WebhookPayloadSerializer(data=data)
        assert not serializer.is_valid()
        # min_length=1 should trigger error
