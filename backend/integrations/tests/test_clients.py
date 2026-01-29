"""
Tests for integration clients.

Tests for Prometheus, Grafana, and Huawei Cloud clients.
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from integrations.clients.base import (
    ClientConfig,
    AlertPayload,
    CircuitBreaker,
    CircuitState,
    BaseAlertClient,
)
from integrations.clients.prometheus import PrometheusClient
from integrations.clients.grafana import GrafanaClient


class TestCircuitBreaker:
    """Tests for CircuitBreaker."""

    def setup_method(self):
        """Set up test fixtures."""
        self.cb = CircuitBreaker(
            failure_threshold=3,
            recovery_timeout=60,
            success_threshold=2
        )

    def test_initial_state_closed(self):
        """Test initial state is closed."""
        assert self.cb.state == CircuitState.CLOSED

    def test_record_success_in_closed_state(self):
        """Test recording success in closed state."""
        self.cb.record_success()
        assert self.cb.failures == 0

    def test_record_failure_opens_circuit(self):
        """Test recording failures opens circuit."""
        for _ in range(3):
            self.cb.record_failure()
        assert self.cb.state == CircuitState.OPEN

    def test_can_proceed_returns_false_when_open(self):
        """Test can_proceed returns False when open."""
        for _ in range(3):
            self.cb.record_failure()
        assert self.cb.can_proceed() is False

    def test_can_proceed_returns_true_after_recovery(self):
        """Test can_proceed returns True after recovery timeout."""
        for _ in range(3):
            self.cb.record_failure()
        self.cb.last_failure_time = datetime.utcnow()
        self.cb.recovery_timeout = 0  # Immediate recovery
        
        # After recovery, should be half-open
        result = self.cb.can_proceed()
        assert result is True
        assert self.cb.state == CircuitState.HALF_OPEN


class TestAlertPayload:
    """Tests for AlertPayload dataclass."""

    def test_create_alert_payload(self):
        """Test creating AlertPayload."""
        alert = AlertPayload(
            source='prometheus',
            external_id='test-123',
            fingerprint='abc123',
            title='High CPU Usage',
            description='CPU usage above 90%',
            severity='critical',
            status='firing',
            starts_at=datetime.utcnow(),
            labels={'host': 'server-1'},
            annotations={'summary': 'High CPU detected'}
        )
        
        assert alert.source == 'prometheus'
        assert alert.external_id == 'test-123'
        assert alert.severity == 'critical'
        assert alert.status == 'firing'

    def test_default_values(self):
        """Test default values for optional fields."""
        alert = AlertPayload(
            source='grafana',
            external_id='grafana-123',
            fingerprint='def456',
            title='Memory Warning',
            description='Memory usage high',
            severity='warning',
            status='pending',
            starts_at=datetime.utcnow()
        )
        
        assert alert.ends_at is None
        assert alert.labels == {}
        assert alert.annotations == {}
        assert alert.raw_data == {}


class TestPrometheusClient:
    """Tests for PrometheusClient."""

    def test_client_initialization(self):
        """Test client initialization."""
        client = PrometheusClient(
            base_url='http://localhost:9093',
            username='admin',
            password='secret'
        )
        
        assert client.config.base_url == 'http://localhost:9093'
        assert client.auth == ('admin', 'secret')

    def test_severity_mapping(self):
        """Test severity mapping."""
        client = PrometheusClient(base_url='http://localhost:9093')
        
        assert client._map_severity('critical') == 'critical'
        assert client._map_severity('warning') == 'warning'
        assert client._map_severity('high') == 'critical'
        assert client._map_severity('unknown') == 'unknown'

    def test_status_mapping(self):
        """Test status mapping."""
        client = PrometheusClient(base_url='http://localhost:9093')
        
        assert client._map_status('firing') == 'firing'
        assert client._map_status('resolved') == 'resolved'
        assert client._map_status('pending') == 'pending'


class TestGrafanaClient:
    """Tests for GrafanaClient."""

    def test_client_initialization(self):
        """Test client initialization."""
        client = GrafanaClient(
            base_url='http://localhost:3000',
            api_token='grafana-token-123'
        )
        
        assert client.config.base_url == 'http://localhost:3000'
        assert client.api_token == 'grafana-token-123'

    def test_headers_include_authorization(self):
        """Test headers include authorization token."""
        client = GrafanaClient(
            base_url='http://localhost:3000',
            api_token='test-token'
        )
        
        headers = client._get_headers()
        assert 'Authorization' in headers
        assert headers['Authorization'] == 'Bearer test-token'


class TestClientConfig:
    """Tests for ClientConfig."""

    def test_default_values(self):
        """Test default configuration values."""
        config = ClientConfig(base_url='http://localhost:9093')
        
        assert config.timeout == 30
        assert config.max_retries == 3
        assert config.retry_delay == 1.0
        assert config.verify_ssl is True
        assert config.enabled is True

    def test_custom_values(self):
        """Test custom configuration values."""
        config = ClientConfig(
            base_url='http://localhost:9093',
            timeout=60,
            max_retries=5,
            verify_ssl=False
        )
        
        assert config.timeout == 60
        assert config.max_retries == 5
        assert config.verify_ssl is False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
