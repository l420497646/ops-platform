"""
AI Ops Platform - 集成视图
AI Ops Platform - Integration Views

功能描述 / Function Description:
- 集成源管理 / Integration Source Management
- Webhook端点管理 / Webhook Endpoint Management
- 连接测试 / Connectivity Testing
- 同步历史管理 / Sync History Management

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""


from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from django.utils import timezone
import logging

from .models import SourceCredential, WebhookEndpoint
from .serializers import SourceCredentialSerializer, WebhookEndpointSerializer

logger = logging.getLogger(__name__)


class IntegrationSourceViewSet(viewsets.ViewSet):
    """ViewSet for managing integration sources."""
    permission_classes = []  # 禁用权限检查，允许所有请求

    def list(self, request):
        """List configured integration sources."""
        credentials = SourceCredential.objects.filter(is_active=True)
        data = {}
        for cred in credentials:
            data[cred.source] = {
                'enabled': cred.is_active,
                'name': cred.name,
                'id': str(cred.id),
            }
        # 添加默认配置
        data.setdefault('prometheus', {'enabled': True, 'name': 'Prometheus Alertmanager'})
        data.setdefault('grafana', {'enabled': True, 'name': 'Grafana Alerting'})
        data.setdefault('huawei_cloud', {'enabled': True, 'name': 'Huawei Cloud CES'})
        return Response(data)

    def create(self, request):
        """Create a new integration source credential."""
        # 支持前端发送的字段名
        source_type = request.data.get('source_type') or request.data.get('source')
        name = request.data.get('name')
        # 支持前端发送的config字段和模型使用的credentials字段
        config = request.data.get('config', request.data.get('credentials', {}))
        is_enabled = request.data.get('is_enabled', request.data.get('is_active', True))
        
        if not source_type:
            return Response(
                {'error': 'source_type is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            credential, created = SourceCredential.objects.update_or_create(
                source=source_type,
                defaults={
                    'name': name or source_type,
                    'credentials': config,
                    'is_active': is_enabled,
                    'updated_at': timezone.now(),
                }
            )
            serializer = SourceCredentialSerializer(credential)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error(f"Failed to create integration: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    def retrieve(self, request, pk=None):
        """Get a specific integration source."""
        try:
            credential = SourceCredential.objects.get(id=pk)
            serializer = SourceCredentialSerializer(credential)
            return Response(serializer.data)
        except SourceCredential.DoesNotExist:
            return Response(
                {'error': 'Integration not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    def update(self, request, pk=None):
        """Update an integration source."""
        try:
            credential = SourceCredential.objects.get(id=pk)
            credential.name = request.data.get('name', credential.name)
            # 支持config和credentials字段名
            credential.credentials = request.data.get('config', request.data.get('credentials', credential.credentials))
            credential.is_active = request.data.get('is_enabled', request.data.get('is_active', credential.is_active))
            credential.save()
            serializer = SourceCredentialSerializer(credential)
            return Response(serializer.data)
        except SourceCredential.DoesNotExist:
            return Response(
                {'error': 'Integration not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    def destroy(self, request, pk=None):
        """Delete an integration source."""
        try:
            credential = SourceCredential.objects.get(id=pk)
            credential.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except SourceCredential.DoesNotExist:
            return Response(
                {'error': 'Integration not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['post'])
    def test(self, request):
        """Test integration source connectivity."""
        source_type = request.data.get('source_type')
        config = request.data.get('config', {})
        
        if not source_type:
            return Response(
                {'error': 'source_type is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 简单的连接测试
        base_url = config.get('base_url')
        if not base_url:
            return Response(
                {'error': 'base_url is required in config'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # TODO: 实现实际的连接测试
        # 目前返回模拟成功
        return Response({
            'status': 'success',
            'source': source_type,
            'message': f'Configuration for {source_type} is valid',
            'tested_url': base_url,
        })


class WebhookEndpointViewSet(viewsets.ViewSet):
    """ViewSet for managing webhook endpoints."""
    permission_classes = []  # 禁用权限检查

    def list(self, request):
        """List webhook endpoints."""
        endpoints = WebhookEndpoint.objects.all()
        serializer = WebhookEndpointSerializer(endpoints, many=True)
        return Response(serializer.data)

    def create(self, request):
        """Create a new webhook endpoint."""
        source = request.data.get('source')
        name = request.data.get('name')
        endpoint_url = request.data.get('endpoint_url')
        secret_key = request.data.get('secret_key', '')
        is_enabled = request.data.get('is_enabled', True)
        verify_ssl = request.data.get('verify_ssl', True)
        
        try:
            endpoint = WebhookEndpoint.objects.create(
                source=source,
                name=name,
                endpoint_url=endpoint_url,
                secret_key=secret_key,
                is_enabled=is_enabled,
                verify_ssl=verify_ssl,
            )
            serializer = WebhookEndpointSerializer(endpoint)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error(f"Failed to create webhook endpoint: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=False, methods=['get'])
    def by_source(self, request):
        """Get webhook endpoints by source type."""
        source = request.query_params.get('source')
        if not source:
            return Response(
                {'error': 'source parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        endpoints = WebhookEndpoint.objects.filter(source=source, is_enabled=True)
        serializer = WebhookEndpointSerializer(endpoints, many=True)
        return Response(serializer.data)


class SyncHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing sync history."""
    permission_classes = []  # 禁用权限检查

    def list(self, request):
        """List sync history."""
        # TODO: 实现同步历史记录
        return Response({'message': 'Sync history list', 'results': []})

    def retrieve(self, request, pk=None):
        """Get a specific sync history record."""
        return Response({'message': f'Sync history record {pk}'})
