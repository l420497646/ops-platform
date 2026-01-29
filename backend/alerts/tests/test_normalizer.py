"""
Tests for alert schema and normalizer.
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from alerts.schema import (
    NormalizedAlert,
    AlertSeverity,
    AlertStatus,
    AlertSource,
    AlertGroup,
    SeverityLevel,
)
from alerts.normalizers import (
    AlertNormalizer,
    Deduplicator,
    PrometheusTransformer,
    GrafanaTransformer,
    HuaweiTransformer,
)


class TestAlertSeverity:
    """Tests for AlertSeverity enum."""

    def test_from_string_critical(self):
        """Test mapping critical severity."""
        assert AlertSeverity.from_string('critical') == AlertSeverity.CRITICAL
        assert AlertSeverity.from_string('CRITICAL') == AlertSeverity.CRITICAL
        assert AlertSeverity.from_string('high') == AlertSeverity.CRITICAL

    def test_from_string_warning(self):
        """Test mapping warning severity."""
        assert AlertSeverity.from_string('warning') == AlertSeverity.WARNING
        assert AlertSeverity.from_string('warn') == AlertSeverity.WARNING

    def test_from_string_info(self):
        """Test mapping info severity."""
        assert AlertSeverity.from_string('info') == AlertSeverity.INFO
        assert AlertSeverity.from_string('low') == AlertSeverity.INFO

    def test_from_string_unknown(self):
        """Test mapping unknown severity."""
        assert AlertSeverity.from_string('unknown') == AlertSeverity.UNKNOWN
        assert AlertSeverity.from_string('none') == AlertSeverity.UNKNOWN
        assert AlertSeverity.from_string('invalid') == AlertSeverity.UNKNOWN

    def test_from_number(self):
        """Test mapping from number."""
        assert AlertSeverity.from_number(1) == AlertSeverity.CRITICAL
        assert AlertSeverity.from_number(2) == AlertSeverity.WARNING
        assert AlertSeverity.from_number(3) == AlertSeverity.INFO
        assert AlertSeverity.from_number(4) == AlertSeverity.UNKNOWN


class TestAlertStatus:
    """Tests for AlertStatus enum."""

    def test_from_string_firing(self):
        """Test mapping firing status."""
        assert AlertStatus.from_string('firing') == AlertStatus.FIRING
        assert AlertStatus.from_string('active') == AlertStatus.FIRING

    def test_from_string_resolved(self):
        """Test mapping resolved status."""
        assert AlertStatus.from_string('resolved') == AlertStatus.RESOLVED
        assert AlertStatus.from_string('ok') == AlertStatus.RESOLVED

    def test_from_string_pending(self):
        """Test mapping pending status."""
        assert AlertStatus.from_string('pending') == AlertStatus.PENDING


class TestNormalizedAlert:
    """Tests for NormalizedAlert dataclass."""

    def test_create_alert(self):
        """Test creating a normalized alert."""
        alert = NormalizedAlert(
            id='test-123',
            fingerprint='abc123',
            source='prometheus',
            source_id='prom-123',
            title='High CPU Usage',
            description='CPU above 90%',
            severity='critical',
            status='firing',
            entity_type='host',
            entity_id='server-01',
            starts_at=datetime.utcnow(),
        )
        
        assert alert.id == 'test-123'
        assert alert.source == 'prometheus'
        assert alert.severity == 'critical'
        assert alert.status == 'firing'

    def test_to_dict(self):
        """Test converting alert to dictionary."""
        alert = NormalizedAlert(
            id='test-123',
            fingerprint='abc123',
            source='prometheus',
            source_id='prom-123',
            title='Test Alert',
            description='Test description',
            severity='warning',
            status='pending',
            entity_type='',
            entity_id='',
            starts_at=datetime(2024, 1, 1, 12, 0, 0),
        )
        
        data = alert.to_dict()
        assert data['id'] == 'test-123'
        assert data['source'] == 'prometheus'
        assert data['severity'] == 'warning'

    def test_from_dict(self):
        """Test creating alert from dictionary."""
        data = {
            'id': 'test-456',
            'fingerprint': 'def456',
            'source': 'grafana',
            'source_id': 'graf-456',
            'title': 'Grafana Alert',
            'description': 'Test',
            'severity': 'info',
            'status': 'firing',
            'entity_type': '',
            'entity_id': '',
            'starts_at': '2024-01-01T12:00:00',
        }
        
        alert = NormalizedAlert.from_dict(data)
        assert alert.id == 'test-456'
        assert alert.source == 'grafana'

    def test_is_active(self):
        """Test is_active method."""
        firing_alert = NormalizedAlert(
            id='1', fingerprint='f1', source='prometheus', source_id='s1',
            title='Test', description='', severity='critical', status='firing',
            entity_type='', entity_id='', starts_at=datetime.utcnow()
        )
        resolved_alert = NormalizedAlert(
            id='2', fingerprint='f2', source='prometheus', source_id='s2',
            title='Test', description='', severity='warning', status='resolved',
            entity_type='', entity_id='', starts_at=datetime.utcnow()
        )
        
        assert firing_alert.is_active() is True
        assert resolved_alert.is_active() is False


class TestPrometheusTransformer:
    """Tests for PrometheusTransformer."""

    def setup_method(self):
        """Set up test fixtures."""
        self.transformer = PrometheusTransformer()

    def test_can_transform_prometheus_format(self):
        """Test can_transform with Prometheus format."""
        alert_data = {
            'labels': {'alertname': 'HighCPU', 'severity': 'critical'},
            'annotations': {'summary': 'CPU high'},
            'startsAt': '2024-01-01T12:00:00Z',
        }
        assert self.transformer.can_transform(alert_data) is True

    def test_cannot_transform_other_format(self):
        """Test can_transform rejects non-Prometheus format."""
        alert_data = {'state': 'alerting'}
        assert self.transformer.can_transform(alert_data) is False

    def test_transform_prometheus_alert(self):
        """Test transforming Prometheus alert."""
        alert_data = {
            'labels': {'alertname': 'HighCPU', 'severity': 'warning', 'instance': 'server-01'},
            'annotations': {'summary': 'CPU usage high'},
            'startsAt': '2024-01-01T12:00:00Z',
            'endsAt': None,
            'status': 'firing',
            'fingerprint': 'abc123',
        }
        
        alert = self.transformer.transform(alert_data)
        
        assert alert.source == 'prometheus'
        assert alert.severity == 'warning'
        assert alert.entity_type == 'instance'
        assert alert.entity_id == 'server-01'
        assert alert.title == 'CPU usage high'

    def test_extract_entity_from_labels(self):
        """Test entity extraction from labels."""
        alert_data = {
            'labels': {'pod': 'my-pod-123', 'namespace': 'default'},
            'annotations': {},
            'startsAt': '2024-01-01T12:00:00Z',
        }
        
        alert = self.transformer.transform(alert_data)
        assert alert.entity_type == 'pod'
        assert alert.entity_id == 'my-pod-123'


class TestGrafanaTransformer:
    """Tests for GrafanaTransformer."""

    def setup_method(self):
        """Set up test fixtures."""
        self.transformer = GrafanaTransformer()

    def test_can_transform_grafana_format(self):
        """Test can_transform with Grafana format."""
        alert_data = {'state': 'alerting', 'dashboardUid': 'test-123'}
        assert self.transformer.can_transform(alert_data) is True

    def test_transform_grafana_alert(self):
        """Test transforming Grafana alert."""
        alert_data = {
            'id': 'graf-123',
            'state': 'alerting',
            'labels': {'alertname': 'Memory', 'severity': 'critical'},
            'annotations': {'summary': 'Memory usage high'},
            'activeAt': '2024-01-01T12:00:00Z',
        }
        
        alert = self.transformer.transform(alert_data)
        
        assert alert.source == 'grafana'
        assert alert.severity == 'critical'
        assert alert.status == 'firing'


class TestHuaweiTransformer:
    """Tests for HuaweiTransformer."""

    def setup_method(self):
        """Set up test fixtures."""
        self.transformer = HuaweiTransformer()

    def test_can_transform_huawei_format(self):
        """Test can_transform with Huawei format."""
        alert_data = {
            'name': 'CPU_Alarm',
            'namespace': 'SYSTEM',
            'severity': 2,
            'timestamp': 1704110400000,
        }
        assert self.transformer.can_transform(alert_data) is True

    def test_transform_huawei_alarm(self):
        """Test transforming Huawei Cloud alarm."""
        alert_data = {
            'id': 'huawei-123',
            'name': 'CPU_Alarm',
            'namespace': 'SYSTEM',
            'severity': 2,  # Warning
            'status': 'ALARM',
            'resource_type': 'ECS',
            'resource_id': 'ecs-001',
            'timestamp': 1704110400000,
        }
        
        alert = self.transformer.transform(alert_data)
        
        assert alert.source == 'huawei_cloud'
        assert alert.severity == 'warning'
        assert alert.status == 'firing'
        assert alert.entity_type == 'ECS'


class TestAlertNormalizer:
    """Tests for AlertNormalizer."""

    def setup_method(self):
        """Set up test fixtures."""
        self.normalizer = AlertNormalizer()

    def test_normalize_prometheus_alert(self):
        """Test normalizing Prometheus alert."""
        alert_data = {
            'labels': {'alertname': 'Test', 'severity': 'critical'},
            'annotations': {'summary': 'Test alert'},
            'startsAt': '2024-01-01T12:00:00Z',
        }
        
        alert = self.normalizer.normalize(alert_data)
        assert alert is not None
        assert alert.source == 'prometheus'

    def test_normalize_grafana_alert(self):
        """Test normalizing Grafana alert."""
        alert_data = {
            'state': 'alerting',
            'labels': {'alertname': 'Test'},
            'annotations': {},
        }
        
        alert = self.normalizer.normalize(alert_data)
        assert alert is not None
        assert alert.source == 'grafana'

    def test_normalize_batch(self):
        """Test normalizing batch of alerts."""
        alerts = [
            {'labels': {'alertname': 'A'}, 'annotations': {}, 'startsAt': '2024-01-01T12:00:00Z'},
            {'state': 'alerting', 'labels': {'alertname': 'B'}, 'annotations': {}},
        ]
        
        normalized = self.normalizer.normalize_batch(alerts)
        assert len(normalized) == 2


class TestDeduplicator:
    """Tests for Deduplicator."""

    def setup_method(self):
        """Set up test fixtures."""
        self.deduplicator = Deduplicator(time_window_seconds=300)

    def test_first_alert_not_duplicate(self):
        """Test first alert is not duplicate."""
        alert = self._create_alert('fingerprint-1')
        assert self.deduplicator.is_duplicate(alert) is False

    def test_duplicate_within_time_window(self):
        """Test duplicate detection within time window."""
        alert1 = self._create_alert('same-fingerprint')
        alert2 = self._create_alert('same-fingerprint')
        
        assert self.deduplicator.is_duplicate(alert1) is False
        assert self.deduplicator.is_duplicate(alert2) is True

    def test_deduplicate(self):
        """Test deduplicate method."""
        alerts = [
            self._create_alert('fp-1'),
            self._create_alert('fp-2'),
            self._create_alert('fp-1'),  # duplicate
            self._create_alert('fp-3'),
        ]
        
        unique = self.deduplicator.deduplicate(alerts)
        assert len(unique) == 3

    def _create_alert(self, fingerprint: str) -> NormalizedAlert:
        """Create test alert."""
        return NormalizedAlert(
            id=fingerprint,
            fingerprint=fingerprint,
            source='prometheus',
            source_id=fingerprint,
            title='Test',
            description='',
            severity='warning',
            status='firing',
            entity_type='',
            entity_id='',
            starts_at=datetime.utcnow(),
        )


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
