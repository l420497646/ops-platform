"""
Tests for alert normalizers (transformers and deduplicator).
Tests webhook transformations and database-level deduplication.
"""

import pytest
from datetime import datetime
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient

from alerts.models import Alert, AlertSource, AlertSeverity
from alerts.normalizers import (
    PrometheusTransformer,
    GrafanaTransformer,
    HuaweiTransformer,
    Deduplicator,
)
from alerts.schema import NormalizedAlert


class TestPrometheusTransformer(APITestCase):
    """Tests for PrometheusTransformer webhook transformation."""

    def test_prometheus_webhook_transformation(self):
        """Test Prometheus webhook payload transformation."""
        webhook_data = {
            'status': 'firing',
            'receiver': 'test-receiver',
            'alerts': [{
                'status': 'firing',
                'labels': {'alertname': 'testalert', 'severity': 'critical', 'instance': 'server-01'},
                'annotations': {'summary': 'Test alert summary', 'description': 'test annotation'},
                'generatorURL': 'http://prometheus.example.com',
                'startsAt': '2024-01-01T12:00:00Z',
                'fingerprint': 'test-fingerprint',
            }]
        }

        normalized = PrometheusTransformer().transform_webhook(webhook_data)

        self.assertIsNotNone(normalized)
        self.assertEqual(normalized.fingerprint, 'test-fingerprint')
        self.assertEqual(normalized.status, 'firing')
        self.assertEqual(normalized.source, 'prometheus')
        self.assertEqual(normalized.severity, 'critical')
        self.assertEqual(normalized.title, 'Test alert summary')
        self.assertEqual(normalized.entity_type, 'instance')
        self.assertEqual(normalized.entity_id, 'server-01')


class TestGrafanaTransformer(APITestCase):
    """Tests for GrafanaTransformer webhook transformation."""

    def test_grafana_webhook_transformation(self):
        """Test Grafana webhook payload transformation."""
        webhook_data = {
            'status': 'resolved',
            'alertName': 'Test Grafana Alert',
            'dashboardId': 1,
            'dashboardUid': 'dash-123',
            'evalMatches': [{'id': 1, 'evalState': 'alerting'}],
            'orgId': 1,
            'id': 'grafana-alert-id',
            'state': 'ok',
            'labels': {'alertname': 'TestAlert', 'severity': 'warning'},
            'annotations': {'summary': 'Grafana test summary'},
            'activeAt': '2024-01-01T12:00:00Z',
        }

        normalized = GrafanaTransformer().transform(webhook_data)

        self.assertIsNotNone(normalized)
        # Fingerprint is generated if not provided
        self.assertIsInstance(normalized.fingerprint, str)
        self.assertEqual(normalized.status, 'resolved')
        self.assertEqual(normalized.title, 'Grafana test summary')
        self.assertEqual(normalized.source, 'grafana')
        self.assertEqual(normalized.severity, 'warning')


class TestHuaweiTransformer(APITestCase):
    """Tests for HuaweiTransformer webhook transformation."""

    def test_huawei_webhook_transformation(self):
        """Test Huawei Cloud webhook payload transformation."""
        webhook_data = {
            'status': 'ALARM',
            'alert_type': 'event',
            'alert_id': 'huawei-123',
            'name': 'CPU_Alarm',
            'resource_id': 'res-456',
            'resource_type': 'ECS',
            'severity': 1,  # Critical
            'metric': {'name': 'cpu_usage', 'unit': 'percent'},
            'namespace': 'SYS.ECS',
            'timestamp': 1704110400000,
        }

        normalized = HuaweiTransformer().transform(webhook_data)

        self.assertIsNotNone(normalized)
        # Fingerprint is generated from labels
        self.assertIsInstance(normalized.fingerprint, str)
        self.assertEqual(normalized.status, 'firing')
        self.assertEqual(normalized.source, 'huawei_cloud')
        self.assertEqual(normalized.severity, 'critical')
        self.assertEqual(normalized.title, 'CPU_Alarm')
        self.assertEqual(normalized.entity_type, 'ECS')
        self.assertEqual(normalized.entity_id, 'res-456')


class TestDeduplicator(APITestCase):
    """Tests for Deduplicator fingerprint logic."""

    def setUp(self):
        """Set up test client and deduplicator."""
        self.client = APIClient()
        self.deduplicator = Deduplicator(time_window_seconds=300)

    def test_deduplicate_same_fingerprint(self):
        """Test that same fingerprint is detected as duplicate."""
        deduplicator = Deduplicator(time_window_seconds=300)

        alert1 = self._create_normalized_alert('dup-test', 'Test Alert 1')
        alert2 = self._create_normalized_alert('dup-test', 'Test Alert 2')

        alerts = [alert1, alert2]
        unique_alerts = deduplicator.deduplicate(alerts)
        self.assertEqual(len(unique_alerts), 1)
        self.assertEqual(unique_alerts[0].title, 'Test Alert 1')

    def test_deduplicate_different_fingerprint(self):
        """Test that different fingerprints create separate alerts."""
        deduplicator = Deduplicator(time_window_seconds=300)

        alert1 = self._create_normalized_alert('unique-1', 'Test Alert 1')
        alert2 = self._create_normalized_alert('unique-2', 'Test Alert 2')

        alerts = [alert1, alert2]
        unique_alerts = deduplicator.deduplicate(alerts)
        self.assertEqual(len(unique_alerts), 2)

    def _create_normalized_alert(self, fingerprint: str, title: str) -> NormalizedAlert:
        """Helper to create a NormalizedAlert for testing."""
        return NormalizedAlert(
            id=f'test-{fingerprint}',
            fingerprint=fingerprint,
            source='prometheus',
            source_id=fingerprint,
            title=title,
            description=f'Description for {title}',
            severity='warning',
            status='firing',
            entity_type='instance',
            entity_id=f'server-{fingerprint}',
            starts_at=datetime.utcnow(),
        )
