"""
AI Ops Platform - 集成视图单元测试
AI Ops Platform - Integration Views Unit Tests

功能描述 / Function Description:
- IntegrationSourceViewSet 测试 / IntegrationSourceViewSet Tests
- WebhookEndpointViewSet 测试 / WebhookEndpointViewSet Tests
- SyncHistoryViewSet 测试 / SyncHistoryViewSet Tests

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

import pytest
from rest_framework.test import APITestCase, APIClient
from integrations.models import SourceCredential, WebhookEndpoint, SyncHistory, AlertSource


class TestIntegrationSourceViewSet(APITestCase):
    """Test cases for IntegrationSourceViewSet."""

    def setUp(self):
        """Set up test fixtures."""
        self.client = APIClient()

    def test_list_integrations(self):
        """Test listing all integration sources."""
        # Create test credential
        SourceCredential.objects.create(
            source=AlertSource.PROMETHEUS,
            name='Test Prometheus',
            credentials={'base_url': 'http://localhost:9090'},
            is_active=True
        )

        response = self.client.get('/api/v1/integrations/sources/')
        self.assertEqual(response.status_code, 200)
        # Response should include default configs
        self.assertIn('prometheus', response.data)
        self.assertIn('grafana', response.data)
        self.assertIn('huawei_cloud', response.data)

    def test_create_integration(self):
        """Test creating a new integration source."""
        response = self.client.post('/api/v1/integrations/sources/', {
            'source': 'prometheus',
            'name': 'Test Integration',
            'credentials': {'base_url': 'http://localhost:9090'},
            'is_enabled': True
        }, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertIn('id', response.data)
        self.assertEqual(response.data['source'], 'prometheus')

    def test_retrieve_integration(self):
        """Test retrieving a specific integration."""
        integration = SourceCredential.objects.create(
            source=AlertSource.PROMETHEUS,
            name='Test Integration',
            credentials={'base_url': 'http://localhost:9090'},
            is_active=True
        )

        response = self.client.get(f'/api/v1/integrations/sources/{integration.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('source', response.data)
        self.assertEqual(response.data['source'], 'prometheus')

    def test_update_integration(self):
        """Test updating an integration source."""
        integration = SourceCredential.objects.create(
            source=AlertSource.PROMETHEUS,
            name='Test Integration',
            credentials={'base_url': 'http://localhost:9090'},
            is_active=True
        )

        response = self.client.put(f'/api/v1/integrations/sources/{integration.id}/', {
            'name': 'Updated Integration'
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['name'], 'Updated Integration')

    def test_delete_integration(self):
        """Test deleting an integration source."""
        integration = SourceCredential.objects.create(
            source=AlertSource.PROMETHEUS,
            name='Test Integration',
            credentials={'base_url': 'http://localhost:9090'},
            is_active=True
        )

        response = self.client.delete(f'/api/v1/integrations/sources/{integration.id}/')
        self.assertEqual(response.status_code, 204)
        # Verify it's deleted
        self.assertEqual(SourceCredential.objects.count(), 0)

    def test_test_integration_connection(self):
        """Test testing integration connection."""
        response = self.client.post('/api/v1/integrations/sources/test/', {
            'source_type': 'prometheus',
            'config': {'base_url': 'http://localhost:9090'}
        }, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'success')
        self.assertIn('tested_url', response.data)


class TestWebhookEndpointViewSet(APITestCase):
    """Test cases for WebhookEndpointViewSet."""

    def setUp(self):
        """Set up test fixtures."""
        self.client = APIClient()

    def test_list_webhooks(self):
        """Test listing all webhook endpoints."""
        WebhookEndpoint.objects.create(
            source=AlertSource.PROMETHEUS,
            name='Test Webhook',
            endpoint_url='http://example.com/webhook',
            secret_key='test-secret'
        )

        response = self.client.get('/api/v1/integrations/webhooks/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'Test Webhook')

    def test_create_webhook(self):
        """Test creating a new webhook endpoint."""
        response = self.client.post('/api/v1/integrations/webhooks/', {
            'source': 'prometheus',
            'name': 'Test Webhook',
            'endpoint_url': 'http://example.com/webhook',
            'secret_key': 'test-secret',
            'is_enabled': True
        })
        self.assertEqual(response.status_code, 201)
        self.assertIn('id', response.data)
        self.assertEqual(response.data['source'], 'prometheus')

    def test_webhooks_by_source(self):
        """Test filtering webhooks by source type."""
        # Create multiple webhooks
        WebhookEndpoint.objects.create(
            source=AlertSource.PROMETHEUS,
            name='Prometheus Webhook',
            endpoint_url='http://example.com/prometheus',
            is_enabled=True
        )
        WebhookEndpoint.objects.create(
            source=AlertSource.GRAFANA,
            name='Grafana Webhook',
            endpoint_url='http://example.com/grafana',
            is_enabled=True
        )

        response = self.client.get('/api/v1/integrations/webhooks/by_source/?source=prometheus')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['source'], 'prometheus')


class TestSyncHistoryViewSet(APITestCase):
    """Test cases for SyncHistoryViewSet."""

    def setUp(self):
        """Set up test fixtures."""
        self.client = APIClient()

    def test_list_sync_history(self):
        """Test listing sync history."""
        response = self.client.get('/api/v1/integrations/sync/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('message', response.data)

    def test_retrieve_sync_history(self):
        """Test retrieving a specific sync history record."""
        # Create test sync history
        from django.utils import timezone
        import uuid

        history = SyncHistory.objects.create(
            id=uuid.uuid4(),
            source=AlertSource.PROMETHEUS,
            sync_type='webhook',
            status='success',
            started_at=timezone.now()
        )

        response = self.client.get(f'/api/v1/integrations/sync/{history.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('message', response.data)
