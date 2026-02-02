"""
AI Ops Platform - AI分析视图测试
AI Ops Platform - AI Analysis Views Tests

功能描述 / Function Description:
- 测试告警分类视图 / Alert Classification View Tests
- 测试关联分析视图 / Correlation Analysis View Tests
- 测试根因分析视图 / Root Cause Analysis View Tests
- 测试摘要生成视图 / Summarization View Tests

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

import pytest
from rest_framework.test import APITestCase, APIClient
from unittest.mock import patch, MagicMock
from django.urls import reverse
from alerts.models import User

from alerts.schema import NormalizedAlert, AlertSeverity, AlertStatus


class TestClassifyAlertView(APITestCase):
    """Test alert classification view."""

    def setUp(self):
        """Set up test client and user."""
        self.client = APIClient()
        self.user = User.objects.create_user(email='test@example.com', role='admin')
        self.client.force_authenticate(user=self.user)

    def test_classify_alert_with_valid_data(self):
        """Test classifying an alert with valid data."""
        alert_data = {
            'alert': {
                'title': 'High CPU Usage',
                'description': 'CPU usage exceeded 90%',
                'severity': 'critical',
                'entity_type': 'host',
                'entity_id': 'server-01'
            }
        }

        response = self.client.post('/api/v1/ai/classify/', alert_data, format='json')

        self.assertEqual(response.status_code, 200)
        self.assertIn('classification', response.data)
        self.assertIn('confidence', response.data)
        self.assertIn('labels', response.data)

    def test_classify_alert_without_alert_data(self):
        """Test classifying without alert data returns error."""
        response = self.client.post('/api/v1/ai/classify/', {}, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.data)


class TestCorrelateAlertsView(APITestCase):
    """Test alert correlation view."""

    def setUp(self):
        """Set up test client and alerts."""
        self.client = APIClient()
        self.user = User.objects.create_user(email='test@example.com', role='admin')
        self.client.force_authenticate(user=self.user)

    def test_correlate_alerts_with_valid_ids(self):
        """Test correlating alerts with valid alert IDs."""
        response = self.client.post(
            '/api/v1/ai/correlate/',
            {'alert_ids': ['alert-1', 'alert-2', 'alert-3']},
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('correlation_groups', response.data)
        self.assertIn('score', response.data)

    def test_correlate_alerts_without_ids(self):
        """Test correlating without alert IDs returns error."""
        response = self.client.post('/api/v1/ai/correlate/', {}, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.data)

    @patch('ai_analysis.engine.AIAnalysisEngine')
    def test_correlate_with_mock_engine(self, mock_engine_class):
        """Test correlation with mocked AI engine."""
        from datetime import datetime
        mock_engine = MagicMock()
        mock_engine_class.return_value = mock_engine

        mock_alerts = [
            NormalizedAlert(
                id='alert-1',
                fingerprint='fp-1',
                source='prometheus',
                source_id='src-1',
                title='Alert 1',
                description='Description 1',
                severity='critical',
                status='firing',
                entity_type='host',
                entity_id='server-01',
                labels={'host': 'server-01'},
                annotations={},
                starts_at=datetime.utcnow(),
                ends_at=None
            ),
            NormalizedAlert(
                id='alert-2',
                fingerprint='fp-2',
                source='prometheus',
                source_id='src-2',
                title='Alert 2',
                description='Description 2',
                severity='critical',
                status='firing',
                entity_type='host',
                entity_id='server-01',
                labels={'host': 'server-01'},
                annotations={},
                starts_at=datetime.utcnow(),
                ends_at=None
            ),
        ]

        from ai_analysis.engine import CorrelationResult, CorrelationGroup
        mock_result = CorrelationResult(
            total_alerts=2,
            groups=[
                CorrelationGroup(
                    group_id='group-1',
                    alerts=mock_alerts,
                    common_pattern='host:server-01',
                    correlation_score=1.0,
                    affected_entities=['host:server-01']
                )
            ],
            insights=['2 alerts on same entity detected']
        )
        mock_engine.analyze_correlation.return_value = mock_result

        response = self.client.post(
            '/api/v1/ai/correlate/',
            {'alert_ids': ['alert-1', 'alert-2']},
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('correlation_groups', response.data)


class TestAnalyzeRootCauseView(APITestCase):
    """Test root cause analysis view."""

    def setUp(self):
        """Set up test client."""
        self.client = APIClient()
        self.user = User.objects.create_user(email='test@example.com', role='admin')
        self.client.force_authenticate(user=self.user)

    def test_analyze_root_cause_with_valid_ids(self):
        """Test analyzing root cause with valid alert IDs."""
        response = self.client.post(
            '/api/v1/ai/analyze_root_cause/',
            {'alert_ids': ['alert-1', 'alert-2', 'alert-3']},
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('root_cause', response.data)
        self.assertIn('confidence', response.data)
        self.assertIn('evidence', response.data)

    def test_analyze_root_cause_without_ids(self):
        """Test analyzing root cause without alert IDs returns error."""
        response = self.client.post('/api/v1/ai/analyze_root_cause/', {}, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.data)

    @patch('ai_analysis.engine.AIAnalysisEngine')
    def test_root_cause_with_mock_engine(self, mock_engine_class):
        """Test root cause analysis with mocked AI engine."""
        from datetime import datetime
        mock_engine = MagicMock()
        mock_engine_class.return_value = mock_engine

        mock_alerts = [
            NormalizedAlert(
                id='alert-1',
                fingerprint='fp-1',
                source='prometheus',
                source_id='src-1',
                title='High CPU',
                description='CPU usage high',
                severity='critical',
                status='firing',
                entity_type='host',
                entity_id='server-01',
                labels={'host': 'server-01'},
                annotations={},
                starts_at=datetime.utcnow(),
                ends_at=None
            ),
        ]

        from ai_analysis.engine import RootCauseResult
        mock_result = RootCauseResult(
            cause='High CPU usage due to resource exhaustion',
            evidence=['CPU usage > 90%', 'Memory pressure detected'],
            probability=0.85,
            suggested_fix='Scale up resources or optimize workload',
            affected_alerts=['alert-1'],
            confidence_level='high'
        )
        mock_engine.find_root_causes.return_value = [mock_result]

        response = self.client.post(
            '/api/v1/ai/analyze_root_cause/',
            {'alert_ids': ['alert-1']},
            format='json'
        )

        self.assertEqual(response.status_code, 200)


class TestSummarizeAlertsView(APITestCase):
    """Test alert summarization view."""

    def setUp(self):
        """Set up test client."""
        self.client = APIClient()
        self.user = User.objects.create_user(email='test@example.com', role='admin')
        self.client.force_authenticate(user=self.user)

    def test_summarize_alerts_with_valid_ids(self):
        """Test summarizing alerts with valid alert IDs."""
        response = self.client.post(
            '/api/v1/ai/summarize/',
            {'alert_ids': ['alert-1', 'alert-2', 'alert-3', 'alert-4', 'alert-5']},
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('summary', response.data)
        self.assertIn('recommendations', response.data)

    def test_summarize_alerts_without_ids(self):
        """Test summarizing without alert IDs returns error."""
        response = self.client.post('/api/v1/ai/summarize/', {}, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.data)

    @patch('ai_analysis.engine.AIAnalysisEngine')
    def test_summarize_with_mock_engine(self, mock_engine_class):
        """Test summarization with mocked AI engine."""
        from datetime import datetime
        mock_engine = MagicMock()
        mock_engine_class.return_value = mock_engine

        mock_alerts = [
            NormalizedAlert(
                id=f'alert-{i}',
                fingerprint=f'fp-{i}',
                source='prometheus',
                source_id=f'src-{i}',
                title=f'Alert {i}',
                description=f'Description {i}',
                severity='critical' if i < 3 else 'warning',
                status='firing',
                entity_type='host',
                entity_id=f'server-{i % 2}',
                labels={'host': f'server-{i % 2}'},
                annotations={},
                starts_at=datetime.utcnow(),
                ends_at=None
            )
            for i in range(5)
        ]

        from ai_analysis.engine import SummaryResult
        mock_result = SummaryResult(
            summary_text='Summary of 5 alerts including 3 critical and 2 warning alerts.',
            key_insights=[
                '60.0% of alerts are critical',
                '40.0% of alerts are warnings',
                'Alerts affect 2 different entities'
            ],
            affected_entities=['host:server-0', 'host:server-1'],
            statistics={
                'total_alerts': 5,
                'unique_entities': 2
            },
            severity_breakdown={'critical': 3, 'warning': 2},
            status_breakdown={'firing': 5}
        )
        mock_engine.generate_summary.return_value = mock_result

        response = self.client.post(
            '/api/v1/ai/summarize/',
            {'alert_ids': ['alert-1', 'alert-2', 'alert-3', 'alert-4', 'alert-5']},
            format='json'
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('summary', response.data)
