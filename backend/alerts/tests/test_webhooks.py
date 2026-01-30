"""
AI Ops Platform - Webhook Views Tests
AI Ops Platform - Webhook视图测试

Tests for webhook receiver endpoints (Prometheus, Grafana, Huawei, Generic).

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

import pytest
from rest_framework.test import APIClient
from rest_framework import status
from alerts.models import Alert, AlertSeverity, AlertStatus, AlertSource


class TestPrometheusWebhook:
    """Test suite for Prometheus webhook receiver."""

    @pytest.fixture
    def api_client(self):
        """Return API client instance."""
        return APIClient()

    def test_prometheus_webhook_valid_payload(self, api_client, db):
        """Test Prometheus webhook with valid payload creates alert."""
        url = '/api/v1/alerts/webhook/prometheus/'
        payload = {
            'status': 'firing',
            'commonLabels': {
                'alertname': 'HighCPU',
                'severity': 'critical',
                'instance': 'server-01',
            },
            'commonAnnotations': {
                'summary': 'High CPU usage detected',
                'description': 'CPU usage is above 90%',
            },
            'alerts': [
                {
                    'labels': {
                        'alertname': 'HighCPU',
                        'severity': 'critical',
                        'instance': 'server-01',
                    },
                    'annotations': {
                        'summary': 'High CPU usage detected',
                    },
                    'startsAt': '2024-01-30T10:00:00Z',
                    'fingerprint': 'prometheus-fp-001',
                }
            ],
        }

        response = api_client.post(url, payload, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['status'] == 'success'
        assert response.data['received'] == 1
        assert response.data['saved'] == 1

        # Verify alert was created in database
        alerts = Alert.objects.filter(source='prometheus')
        assert alerts.count() == 1
        alert = alerts.first()
        assert alert.title == 'High CPU usage detected'
        assert alert.severity == AlertSeverity.CRITICAL
        assert alert.status == AlertStatus.FIRING


class TestGrafanaWebhook:
    """Test suite for Grafana webhook receiver."""

    @pytest.fixture
    def api_client(self):
        """Return API client instance."""
        return APIClient()

    def test_grafana_webhook_valid_payload(self, api_client, db):
        """Test Grafana webhook with valid payload creates alert."""
        url = '/api/v1/alerts/webhook/grafana/'
        payload = {
            'state': 'alerting',
            'title': 'Grafana Alert',
            'annotations': {
                'summary': 'Memory usage high',
                'description': 'Memory usage exceeded threshold',
            },
            'matches': [
                {
                    'labels': {
                        'alertname': 'HighMemory',
                        'severity': 'warning',
                        'instance': 'server-02',
                    }
                }
            ],
            'id': 'grafana-alert-001',
            'activeAt': '2024-01-30T10:00:00Z',
        }

        response = api_client.post(url, payload, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['status'] == 'success'
        assert response.data['received'] == 1
        assert response.data['saved'] == 1

        # Verify alert was created in database
        alerts = Alert.objects.filter(source='grafana')
        assert alerts.count() == 1
        alert = alerts.first()
        assert alert.title == 'Memory usage high'
        assert alert.severity == AlertSeverity.WARNING
        assert alert.status == AlertStatus.FIRING


class TestHuaweiWebhook:
    """Test suite for Huawei Cloud webhook receiver."""

    @pytest.fixture
    def api_client(self):
        """Return API client instance."""
        return APIClient()

    def test_huawei_webhook_valid_payload(self, api_client, db):
        """Test Huawei Cloud webhook with valid payload creates alert."""
        url = '/api/v1/alerts/webhook/huawei/'
        payload = {
            'id': 'huawei-alarm-001',
            'name': 'DiskSpaceLow',
            'namespace': 'SYS.ECS',
            'metric': 'disk_used_percent',
            'resource_type': 'instance',
            'resource_id': 'i-12345678',
            'severity': 2,
            'status': 'ALARM',
            'timestamp': 1706626800000,
        }

        response = api_client.post(url, payload, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['status'] == 'success'
        assert response.data['received'] == 1
        assert response.data['saved'] == 1

        # Verify alert was created in database
        alerts = Alert.objects.filter(source='huawei_cloud')
        assert alerts.count() == 1
        alert = alerts.first()
        assert alert.title == 'DiskSpaceLow'
        assert alert.severity == AlertSeverity.WARNING
        assert alert.status == AlertStatus.FIRING


class TestGenericWebhook:
    """Test suite for generic webhook receiver."""

    @pytest.fixture
    def api_client(self):
        """Return API client instance."""
        return APIClient()

    def test_generic_webhook_valid_payload(self, api_client, db):
        """Test generic webhook with valid JSON payload creates alert."""
        url = '/api/v1/alerts/webhook/generic/'
        payload = {
            'title': 'Custom Alert',
            'description': 'This is a custom alert from generic webhook',
            'severity': 'critical',
            'status': 'firing',
            'entity_type': 'service',
            'entity_id': 'my-service-01',
        }

        response = api_client.post(url, payload, format='json')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['status'] == 'success'
        assert response.data['received'] == 1
        assert response.data['saved'] == 1

        # Verify alert was created in database
        alerts = Alert.objects.filter(source='generic')
        assert alerts.count() == 1
        alert = alerts.first()
        assert alert.title == 'Custom Alert'
        assert alert.severity == AlertSeverity.CRITICAL
        assert alert.status == AlertStatus.FIRING


class TestInvalidPayloadHandling:
    """Test suite for invalid payload handling."""

    @pytest.fixture
    def api_client(self):
        """Return API client instance."""
        return APIClient()

    def test_invalid_payload_returns_400(self, api_client, db):
        """Test webhook with invalid payload returns 400 Bad Request."""
        url = '/api/v1/alerts/webhook/prometheus/'
        payload = {
            'invalid': 'data',
            'no': 'alerts',
        }

        response = api_client.post(url, payload, format='json')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'error' in response.data

        # Verify no alert was created
        assert Alert.objects.count() == 0


class TestDeduplication:
    """Test suite for alert deduplication."""

    @pytest.fixture
    def api_client(self):
        """Return API client instance."""
        return APIClient()

    def test_same_fingerprint_updates_existing_alert(self, api_client, db):
        """Test that same fingerprint updates existing alert instead of creating duplicate."""
        url = '/api/v1/alerts/webhook/prometheus/'
        fingerprint = 'dedup-fp-001'

        # First webhook call
        payload = {
            'status': 'firing',
            'commonLabels': {
                'alertname': 'DeduplicationTest',
                'severity': 'warning',
            },
            'commonAnnotations': {
                'summary': 'First alert',
            },
            'alerts': [
                {
                    'labels': {'alertname': 'DeduplicationTest'},
                    'annotations': {'summary': 'First alert'},
                    'startsAt': '2024-01-30T10:00:00Z',
                    'fingerprint': fingerprint,
                }
            ],
        }

        response = api_client.post(url, payload, format='json')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['saved'] == 1
        assert Alert.objects.filter(fingerprint=fingerprint).count() == 1

        # Second webhook call with same fingerprint
        payload['commonAnnotations']['summary'] = 'Updated alert'
        payload['alerts'][0]['annotations']['summary'] = 'Updated alert'

        response = api_client.post(url, payload, format='json')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['saved'] == 1

        # Verify only one alert exists with updated data
        alerts = Alert.objects.filter(fingerprint=fingerprint)
        assert alerts.count() == 1
        alert = alerts.first()
        assert alert.title == 'Updated alert'
