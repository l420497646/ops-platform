"""
Pytest configuration file for backend tests.
This file will be populated with fixtures in Task 1.
"""

import pytest
from django.utils import timezone

from alerts.models import Alert, User, IntegrationConfig, AlertSeverity, AlertStatus, AlertSource
from integrations.models import WebhookEndpoint


@pytest.fixture
def alert_fixture(db):
    return Alert.objects.create(
        fingerprint='test-alert-fingerprint',
        title='Test Alert',
        description='This is a test alert',
        severity=AlertSeverity.CRITICAL,
        status=AlertStatus.FIRING,
        source=AlertSource.PROMETHEUS,
        source_id='test-source-id',
        starts_at=timezone.now(),
    )


@pytest.fixture
def user_fixture(db):
    return User.objects.create_user(
        email='admin@example.com',
        role='admin',
    )


@pytest.fixture
def integration_fixture(db):
    return IntegrationConfig.objects.create(
        source='prometheus',
        name='Test Integration',
        credentials={'base_url': 'http://localhost:9090'},
        is_enabled=True,
    )


@pytest.fixture
def webhook_fixture(db):
    return WebhookEndpoint.objects.create(
        source='prometheus',
        name='Test Webhook',
        endpoint_url='http://example.com/webhook',
        secret_key='test-secret',
        is_enabled=True,
    )