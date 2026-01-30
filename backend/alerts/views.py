"""
AI Ops Platform - Alert Viewsets and API Views
智能运维平台 - 告警视图集和API视图

功能描述 / Function Description:
- 告警CRUD操作 / Alert CRUD operations
- 告警统计接口 / Alert statistics endpoints
- 告警确认接口 / Alert acknowledgment endpoints
- 集成配置管理 / Integration configuration management

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

import json
import logging
from datetime import timedelta

from django.conf import settings
from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import viewsets, status, views
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny

from .models import Alert, IntegrationConfig
from .serializers import (
    AlertSerializer, AlertCreateSerializer, AlertUpdateSerializer,
    IntegrationConfigSerializer, AlertStatisticsSerializer,
)
from .normalizers import AlertNormalizer
from ai_analysis import AIAnalysisEngine

logger = logging.getLogger(__name__)


class AlertViewSet(viewsets.ModelViewSet):
    """ViewSet for managing alerts."""
    permission_classes = [IsAuthenticated] if not settings.DEBUG else [AllowAny]
    queryset = Alert.objects.all()
    filterset_fields = ['status', 'severity', 'source']
    ordering_fields = ['created_at', 'severity', 'status']

    def get_serializer_class(self):
        if self.action == 'create':
            return AlertCreateSerializer
        return AlertSerializer

    def get_queryset(self):
        queryset = Alert.objects.select_related('acknowledged_by')

        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        severity_filter = self.request.query_params.get('severity')
        if severity_filter:
            queryset = queryset.filter(severity=severity_filter)

        source_filter = self.request.query_params.get('source')
        if source_filter:
            queryset = queryset.filter(source=source_filter)

        since = self.request.query_params.get('since')
        if since:
            try:
                since_dt = timezone.now() - timedelta(minutes=int(since))
                queryset = queryset.filter(created_at__gte=since_dt)
            except ValueError:
                pass

        return queryset

    @action(detail=True, methods=['post'])
    def acknowledge(self, request, pk=None):
        """Acknowledge an alert."""
        alert = self.get_object()
        alert.status = 'acknowledged'
        alert.acknowledged_at = timezone.now()
        alert.acknowledged_by = request.user
        alert.save()
        return Response(AlertSerializer(alert).data)

    @action(detail=False, methods=['post'])
    def bulk_acknowledge(self, request):
        """Bulk acknowledge multiple alerts."""
        alert_ids = request.data.get('alert_ids', [])
        if not alert_ids:
            return Response(
                {'error': 'alert_ids required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        updated = Alert.objects.filter(
            id__in=alert_ids,
            status='firing'
        ).update(
            status='acknowledged',
            acknowledged_at=timezone.now(),
            acknowledged_by=request.user
        )
        
        return Response({'acknowledged_count': updated})

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get alert statistics."""
        stats = {
            'total': Alert.objects.count(),
            'active': Alert.objects.filter(status='firing').count(),
            'resolved': Alert.objects.filter(status='resolved').count(),
            'by_severity': dict(Alert.objects.values('severity').annotate(
                count=Count('id')
            ).values_list('severity', 'count')),
            'by_source': dict(Alert.objects.values('source').annotate(
                count=Count('id')
            ).values_list('source', 'count')),
            'by_status': dict(Alert.objects.values('status').annotate(
                count=Count('id')
            ).values_list('status', 'count')),
        }
        return Response(stats)


class IntegrationConfigViewSet(viewsets.ModelViewSet):
    """ViewSet for integration configurations."""
    permission_classes = [IsAuthenticated] if not settings.DEBUG else [AllowAny]
    queryset = IntegrationConfig.objects.all()
    serializer_class = IntegrationConfigSerializer


# ============ Custom API Views ============

class AlertStatsView(views.APIView):
    """API view for detailed alert statistics."""
    permission_classes = [IsAuthenticated] if not settings.DEBUG else [AllowAny]

    def get(self, request):
        """Get comprehensive alert statistics."""
        stats = {
            'total_alerts': Alert.objects.count(),
            'active_alerts': Alert.objects.filter(status='firing').count(),
            'resolved_alerts': Alert.objects.filter(status='resolved').count(),
            'by_severity': dict(Alert.objects.values('severity').annotate(
                count=Count('id')
            ).values_list('severity', 'count')),
            'by_source': dict(Alert.objects.values('source').annotate(
                count=Count('id')
            ).values_list('source', 'count')),
            'by_status': dict(Alert.objects.values('status').annotate(
                count=Count('id')
            ).values_list('status', 'count')),
        }
        return Response(stats)


class ActiveAlertsView(views.APIView):
    """View for currently active alerts."""
    permission_classes = [IsAuthenticated] if not settings.DEBUG else [AllowAny]

    def get(self, request):
        """Get all active (firing) alerts."""
        alerts = Alert.objects.filter(
            status='firing'
        ).order_by('-severity', '-created_at')
        
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 50))
        start = (page - 1) * page_size
        end = start + page_size
        
        total = alerts.count()
        alerts_page = alerts[start:end]
        
        serializer = AlertSerializer(alerts_page, many=True)
        return Response({
            'alerts': serializer.data,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total': total,
                'pages': (total + page_size - 1) // page_size
            }
        })


class BulkAcknowledgeView(views.APIView):
    """View for bulk acknowledging alerts."""
    permission_classes = [IsAuthenticated] if not settings.DEBUG else [AllowAny]

    def post(self, request):
        """Bulk acknowledge alerts."""
        alert_ids = request.data.get('alert_ids', [])
        if not alert_ids:
            return Response(
                {'error': 'alert_ids list required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        updated = Alert.objects.filter(
            id__in=alert_ids,
            status='firing'
        ).update(
            status='acknowledged',
            acknowledged_at=timezone.now(),
            acknowledged_by=request.user
        )
        
        return Response({
            'acknowledged_count': updated,
            'message': f'Acknowledged {updated} alerts'
        })


# ============ Webhook Views ============

class BaseWebhookView(views.APIView):
    """Base class for webhook receivers."""
    permission_classes = [AllowAny]
    source_name = None
    
    def post(self, request):
        """Handle incoming webhook payload."""
        try:
            normalizer = AlertNormalizer()
            alerts_data = self.extract_alerts(request.data)
            
            if not alerts_data:
                return Response(
                    {'error': 'No alerts found in payload'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            normalized = []
            for alert_data in alerts_data:
                alert = normalizer.normalize(alert_data, source=self.source_name)
                if alert:
                    normalized.append(alert)
            
            alerts = self.save_alerts(normalized)
            
            logger.info(f"Received {len(alerts)} alerts from {self.source_name}")
            
            return Response({
                'status': 'success',
                'received': len(alerts_data),
                'normalized': len(normalized),
                'saved': len(alerts),
            })
            
        except Exception as e:
            logger.error(f"Webhook error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def extract_alerts(self, payload):
        """Extract alerts from payload. Override in subclass."""
        return payload.get('alerts', [payload])
    
    def save_alerts(self, normalized_alerts):
        """Save normalized alerts to database."""
        alerts = []
        for na in normalized_alerts:
            alert, created = Alert.objects.update_or_create(
                fingerprint=na.fingerprint,
                source=na.source,
                defaults={
                    'source_id': na.source_id,
                    'title': na.title,
                    'description': na.description,
                    'severity': na.severity,
                    'status': na.status,
                    'entity_type': na.entity_type,
                    'entity_id': na.entity_id,
                    'starts_at': na.starts_at,
                    'ends_at': na.ends_at,
                    'labels': na.labels,
                    'annotations': na.annotations,
                }
            )
            alerts.append(alert)
        return alerts


class PrometheusWebhookView(BaseWebhookView):
    """Handle Prometheus Alertmanager webhooks."""
    source_name = 'prometheus'
    
    def extract_alerts(self, payload):
        """Extract alerts from Prometheus format."""
        alerts = []
        for alert in payload.get('alerts', []):
            alert_data = {
                'labels': {**(payload.get('commonLabels', {})), **alert.get('labels', {})},
                'annotations': {**(payload.get('commonAnnotations', {})), **alert.get('annotations', {})},
                'startsAt': alert.get('startsAt'),
                'endsAt': alert.get('endsAt'),
                'status': payload.get('status', 'firing'),
                'fingerprint': alert.get('fingerprint'),
            }
            alerts.append(alert_data)
        return alerts


class GrafanaWebhookView(BaseWebhookView):
    """Handle Grafana Alerting webhooks."""
    source_name = 'grafana'
    
    def extract_alerts(self, payload):
        """Extract alerts from Grafana format."""
        alerts = []
        for match in payload.get('matches', []):
            alerts.append({
                'labels': match.get('labels', {}),
                'annotations': payload.get('annotations', {}),
                'state': payload.get('state', 'alerting'),
                'activeAt': payload.get('activeAt'),
                'id': payload.get('id'),
            })
        return alerts


class HuaweiWebhookView(BaseWebhookView):
    """Handle Huawei Cloud CES webhooks."""
    source_name = 'huawei_cloud'
    
    def extract_alerts(self, payload):
        """Extract alerts from Huawei Cloud format."""
        return [payload]


class GenericWebhookView(BaseWebhookView):
    """Handle generic JSON webhooks."""
    source_name = 'generic'
    
    def extract_alerts(self, payload):
        """Extract alerts from generic format."""
        if isinstance(payload, list):
            return payload
        if 'alert' in payload:
            return [payload['alert']]
        return [payload]


# ============ AI Analysis Views ============

class AnalyzeAlertView(views.APIView):
    """View for AI-powered alert analysis."""
    permission_classes = [IsAuthenticated] if not settings.DEBUG else [AllowAny]
    
    def post(self, request):
        """Analyze a single alert."""
        alert_data = request.data
        if not alert_data:
            return Response(
                {'error': 'Alert data required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            engine = AIAnalysisEngine()
            result = engine.analyze(alert_data)
            
            return Response({
                'analysis_id': result.analysis_id,
                'classification': result.classification,
                'priority': result.severity,
                'confidence': result.confidence,
                'root_causes': result.root_causes,
                'suggested_actions': result.suggested_actions,
                'summary': result.summary,
            })
        except Exception as e:
            logger.error(f"Analysis error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class BatchAnalyzeView(views.APIView):
    """View for batch AI analysis."""
    permission_classes = [IsAuthenticated] if not settings.DEBUG else [AllowAny]
    
    def post(self, request):
        """Analyze multiple alerts."""
        alerts = request.data.get('alerts', [])
        if not alerts:
            return Response(
                {'error': 'Alerts list required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            engine = AIAnalysisEngine()
            results = engine.analyze_batch(alerts)
            
            return Response({
                'results': [
                    {
                        'analysis_id': r.analysis_id,
                        'classification': r.classification,
                        'priority': r.severity,
                        'confidence': r.confidence,
                    }
                    for r in results
                ]
            })
        except Exception as e:
            logger.error(f"Batch analysis error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CorrelateAlertsView(views.APIView):
    """View for alert correlation."""
    permission_classes = [IsAuthenticated] if not settings.DEBUG else [AllowAny]
    
    def post(self, request):
        """Correlate a list of alerts."""
        alerts_data = request.data.get('alerts', [])
        if not alerts_data:
            return Response(
                {'error': 'alerts required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from alerts.schema import NormalizedAlert
            from ai_analysis import AIAnalysisEngine
            
            alerts = []
            for data in alerts_data:
                alert = Alert(
                    id=data.get('id', ''),
                    title=data.get('title', ''),
                    severity=data.get('severity', 'warning'),
                    status=data.get('status', 'firing'),
                    source=data.get('source', 'api'),
                )
                alerts.append(alert)
            
            engine = AIAnalysisEngine()
            result = engine.analyze_correlation(alerts)
            
            return Response({
                'groups': [
                    {
                        'type': g.group_type,
                        'alerts': [a.id for a in g.alerts],
                        'strength': g.strength,
                    }
                    for g in result.groups
                ],
                'statistics': result.statistics,
                'insights': result.insights,
            })
        except Exception as e:
            logger.error(f"Correlation error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class SummarizeAlertsView(views.APIView):
    """View for alert summarization."""
    permission_classes = [IsAuthenticated] if not settings.DEBUG else [AllowAny]
    
    def post(self, request):
        """Generate summary for alerts."""
        alerts_data = request.data.get('alerts', [])
        if not alerts_data:
            return Response(
                {'error': 'alerts required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from ai_analysis import AIAnalysisEngine
            
            alerts = []
            for data in alerts_data:
                alert = Alert(
                    id=data.get('id', ''),
                    title=data.get('title', ''),
                    severity=data.get('severity', 'warning'),
                    status=data.get('status', 'firing'),
                    source=data.get('source', 'api'),
                )
                alerts.append(alert)
            
            engine = AIAnalysisEngine()
            result = engine.generate_summary(alerts)
            
            return Response({
                'summary': result.summary_text,
                'insights': result.key_insights,
                'recommendations': result.recommendations,
            })
        except Exception as e:
            logger.error(f"Summarization error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AlertHealthCheckView(views.APIView):
    """Health check view for alerts service."""
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Return health status."""
        return Response({
            'status': 'healthy',
            'service': 'alerts',
            'timestamp': timezone.now().isoformat(),
        })
