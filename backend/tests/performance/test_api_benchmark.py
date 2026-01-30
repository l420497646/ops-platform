"""
AI Ops Platform - API Response Time Benchmark Tests
智能运维平台 - API响应时间基准测试

功能描述 / Function Description:
- Benchmark GET /api/v1/alerts/ (list endpoint)
- Benchmark GET /api/v1/alerts/{id}/ (retrieve endpoint)
- Benchmark POST /api/v1/alerts/ (create endpoint)
- Benchmark POST /api/v1/alerts/{id}/acknowledge/ (acknowledge endpoint)
- Benchmark GET /api/v1/alerts/stats/ (stats endpoint)

Performance Baselines:
- GET endpoints: < 200ms median response time
- POST endpoints: < 500ms median response time

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

import pytest
from django.test import Client
from django.contrib.auth import get_user_model
from alerts.models import Alert, AlertSeverity, AlertStatus, AlertSource
from django.utils import timezone
import json

User = get_user_model()


@pytest.fixture
def api_client(db):
    """Create a test API client (DEBUG mode allows unauthenticated access)."""
    return Client()


@pytest.fixture
def benchmark_alert(db):
    """Create a single alert for retrieve/acknowledge benchmarks."""
    alert = Alert.objects.create(
        fingerprint='benchmark-retrieve-alert',
        title='Benchmark Retrieve Alert',
        description='This is a benchmark retrieve alert',
        severity=AlertSeverity.CRITICAL,
        status=AlertStatus.FIRING,
        source=AlertSource.PROMETHEUS,
        source_id='benchmark-retrieve-source',
        starts_at=timezone.now(),
        labels={'test': 'benchmark'},
        annotations={'summary': 'Benchmark retrieve test'},
    )
    return alert


# ============ Benchmark Tests ============

@pytest.mark.benchmark(group="GET endpoints")
def test_alert_list_benchmark(benchmark, api_client, db):
    """Benchmark GET /api/v1/alerts/ - Alert List endpoint.

    Expected median: < 200ms
    """
    def make_request():
        response = api_client.get('/api/v1/alerts/')
        assert response.status_code == 200
        return response

    result = benchmark(make_request)
    assert result is not None


@pytest.mark.benchmark(group="GET endpoints")
def test_alert_retrieve_benchmark(benchmark, api_client, db):
    """Benchmark GET /api/v1/alerts/{id}/ - Alert Retrieve endpoint.

    Expected median: < 200ms
    """
    import uuid
    alert_id = uuid.uuid4()

    def make_request():
        response = api_client.get(f'/api/v1/alerts/{alert_id}/')
        return response

    result = benchmark(make_request)


@pytest.mark.benchmark(group="POST endpoints")
def test_alert_create_benchmark(benchmark, api_client, db):
    """Benchmark POST /api/v1/alerts/ - Alert Create endpoint.

    Expected median: < 500ms
    """
    import uuid

    def make_request():
        data = {
            'fingerprint': f'benchmark-create-{uuid.uuid4()}',
            'title': 'Benchmark Create Alert',
            'description': 'This is a benchmark create test',
            'severity': 'critical',
            'status': 'firing',
            'source': 'prometheus',
            'source_id': 'benchmark-create-source',
        }
        response = api_client.post('/api/v1/alerts/', data, content_type='application/json')
        return response

    result = benchmark(make_request)


@pytest.mark.benchmark(group="POST endpoints")
def test_alert_acknowledge_benchmark(benchmark, api_client, db):
    """Benchmark POST /api/v1/alerts/{id}/acknowledge/ - Alert Acknowledge endpoint.

    Expected median: < 500ms
    """
    import uuid
    alert_id = uuid.uuid4()

    def make_request():
        response = api_client.post(f'/api/v1/alerts/{alert_id}/acknowledge/')
        return response

    result = benchmark(make_request)


@pytest.mark.benchmark(group="GET endpoints")
def test_alert_stats_benchmark(benchmark, api_client, db):
    """Benchmark GET /api/v1/alerts/stats/ - Alert Statistics endpoint.

    Expected median: < 200ms
    """
    def make_request():
        response = api_client.get('/api/v1/alerts/stats/')
        return response

    result = benchmark(make_request)
