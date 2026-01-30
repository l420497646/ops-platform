"""
AI Ops Platform - Alert Views Tests
AI Ops Platform - 告警视图测试

Tests for AlertViewSet and custom alert endpoints.

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

import pytest
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework import status
from alerts.models import Alert, AlertSeverity, AlertStatus, AlertSource


class TestAlertViewSetCRUD:
    """Test suite for AlertViewSet CRUD operations."""

    @pytest.fixture
    def api_client(self, db, user_fixture):
        """Return API client instance with authentication."""
        client = APIClient()
        client.force_authenticate(user=user_fixture)
        return client

    @pytest.fixture
    def multiple_alerts(self, db):
        """Create multiple test alerts."""
        alerts = [
            Alert.objects.create(
                fingerprint=f'alert-{i}',
                title=f'Alert {i}',
                description=f'Description for alert {i}',
                severity=AlertSeverity.CRITICAL if i % 2 == 0 else AlertSeverity.WARNING,
                status=AlertStatus.FIRING,
                source=AlertSource.PROMETHEUS,
                source_id=f'source-{i}',
                starts_at=timezone.now(),
            )
            for i in range(1, 4)
        ]
        return alerts

    # CRUD Tests

    def test_list_alerts(self, api_client, multiple_alerts):
        """Test listing all alerts."""
        url = '/api/v1/alerts/alerts/'
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 3

    def test_create_alert(self, api_client, db):
        """Test creating a new alert."""
        url = '/api/v1/alerts/alerts/'
        data = {
            'source': 'prometheus',
            'source_id': 'new-alert-123',
            'title': 'New Alert',
            'description': 'New alert description',
            'severity': 'critical',
            'status': 'firing',
            'entity_type': 'server',
            'entity_id': 'server-1',
            'starts_at': timezone.now().isoformat(),
        }
        response = api_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['title'] == 'New Alert'
        assert response.data['severity'] == 'critical'

    def test_retrieve_alert(self, api_client, alert_fixture):
        """Test retrieving a single alert by ID."""
        url = f'/api/v1/alerts/alerts/{alert_fixture.id}/'
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert str(response.data['id']) == str(alert_fixture.id)
        assert response.data['title'] == 'Test Alert'

    def test_update_alert(self, api_client, alert_fixture):
        """Test updating an alert."""
        url = f'/api/v1/alerts/alerts/{alert_fixture.id}/'
        data = {
            'source': alert_fixture.source,
            'source_id': alert_fixture.source_id,
            'title': 'Updated Alert',
            'description': 'Updated description',
            'severity': alert_fixture.severity,
            'status': alert_fixture.status,
            'starts_at': alert_fixture.starts_at.isoformat(),
            'labels': {'updated': 'true'},
        }
        response = api_client.put(url, data, format='json')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['title'] == 'Updated Alert'

    def test_partial_update_alert(self, api_client, alert_fixture):
        """Test partially updating an alert."""
        url = f'/api/v1/alerts/alerts/{alert_fixture.id}/'
        data = {'status': 'resolved'}
        response = api_client.patch(url, data, format='json')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['status'] == 'resolved'

    def test_destroy_alert(self, api_client, alert_fixture):
        """Test deleting an alert."""
        url = f'/api/v1/alerts/alerts/{alert_fixture.id}/'
        response = api_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Alert.objects.filter(id=alert_fixture.id).exists()


class TestAlertViewSetCustomActions:
    """Test suite for AlertViewSet custom actions."""

    @pytest.fixture
    def api_client(self, db, user_fixture):
        """Return API client instance with authentication."""
        client = APIClient()
        client.force_authenticate(user=user_fixture)
        return client

    @pytest.fixture
    def firing_alerts(self, db):
        """Create multiple firing alerts."""
        alerts = [
            Alert.objects.create(
                fingerprint=f'firing-{i}',
                title=f'Firing Alert {i}',
                description=f'Firing alert {i}',
                severity=AlertSeverity.CRITICAL,
                status=AlertStatus.FIRING,
                source=AlertSource.PROMETHEUS,
                source_id=f'firing-{i}',
                starts_at=timezone.now(),
            )
            for i in range(1, 3)
        ]
        return alerts

    @pytest.fixture
    def user_fixture(self, db):
        """Create a test user."""
        from alerts.models import User
        return User.objects.create_user(
            email='test@example.com',
            role='admin',
        )

    def test_acknowledge_alert(self, api_client, firing_alerts, user_fixture, db):
        """Test acknowledging a single alert."""
        alert = firing_alerts[0]
        url = f'/api/v1/alerts/alerts/{alert.id}/acknowledge/'
        response = api_client.post(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['status'] == 'acknowledged'

    def test_bulk_acknowledge_alerts(self, api_client, firing_alerts, user_fixture, db):
        """Test bulk acknowledging multiple alerts."""
        alert_ids = [alert.id for alert in firing_alerts]
        url = '/api/v1/alerts/alerts/bulk_acknowledge/'
        data = {'alert_ids': alert_ids}
        response = api_client.post(url, data, format='json')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['acknowledged_count'] == 2


class TestAlertViewSetFiltering:
    """Test suite for AlertViewSet filtering."""

    @pytest.fixture
    def api_client(self, db, user_fixture):
        """Return API client instance with authentication."""
        client = APIClient()
        client.force_authenticate(user=user_fixture)
        return client

    @pytest.fixture
    def filtered_alerts(self, db):
        """Create alerts with various properties for filtering."""
        alerts = [
            Alert.objects.create(
                fingerprint=f'alert-{i}',
                title=f'Alert {i}',
                description=f'Description {i}',
                severity=AlertSeverity.CRITICAL if i <= 2 else AlertSeverity.WARNING,
                status=AlertStatus.FIRING if i <= 2 else AlertStatus.RESOLVED,
                source=AlertSource.PROMETHEUS if i <= 2 else AlertSource.GRAFANA,
                source_id=f'source-{i}',
                starts_at=timezone.now(),
            )
            for i in range(1, 5)
        ]
        return alerts

    def test_filter_by_status(self, api_client, filtered_alerts):
        """Test filtering alerts by status."""
        url = '/api/v1/alerts/alerts/?status=firing'
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        for alert in response.data['results']:
            assert alert['status'] == 'firing'

    def test_filter_by_severity(self, api_client, filtered_alerts):
        """Test filtering alerts by severity."""
        url = '/api/v1/alerts/alerts/?severity=critical'
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        for alert in response.data['results']:
            assert alert['severity'] == 'critical'

    def test_filter_by_source(self, api_client, filtered_alerts):
        """Test filtering alerts by source."""
        url = '/api/v1/alerts/alerts/?source=prometheus'
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        for alert in response.data['results']:
            assert alert['source'] == 'prometheus'

    def test_filter_by_since(self, api_client, filtered_alerts):
        """Test filtering alerts by time since parameter."""
        from datetime import timedelta
        recent_time = timezone.now() - timedelta(minutes=5)
        Alert.objects.filter(id__in=[a.id for a in filtered_alerts[:2]]).update(starts_at=recent_time)

        url = '/api/v1/alerts/alerts/?since=10'
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) >= 2


class TestAlertViewSetPagination:
    """Test suite for AlertViewSet pagination."""

    @pytest.fixture
    def api_client(self, db, user_fixture):
        """Return API client instance with authentication."""
        client = APIClient()
        client.force_authenticate(user=user_fixture)
        return client

    @pytest.fixture
    def many_alerts(self, db):
        """Create multiple alerts for pagination testing."""
        alerts = [
            Alert.objects.create(
                fingerprint=f'alert-{i:03d}',
                title=f'Alert {i}',
                description=f'Description for alert {i}',
                severity=AlertSeverity.WARNING,
                status=AlertStatus.FIRING,
                source=AlertSource.PROMETHEUS,
                source_id=f'source-{i}',
                starts_at=timezone.now(),
            )
            for i in range(1, 26)
        ]
        return alerts

    def test_pagination_first_page(self, api_client, many_alerts):
        """Test pagination with first page."""
        url = '/api/v1/alerts/alerts/?page=1'
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] == 25

    def test_pagination_navigation(self, api_client, many_alerts):
        """Test pagination navigation between pages."""
        # Get first page
        url = '/api/v1/alerts/alerts/?page=1'
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert 'next' in response.data
        assert response.data['next'] is not None
        assert response.data['previous'] is None

        # Get second page
        url = '/api/v1/alerts/alerts/?page=2'
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['previous'] is not None
