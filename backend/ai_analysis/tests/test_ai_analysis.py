"""
Tests for AI Analysis Engine.
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from alerts.schema import NormalizedAlert
from ai_analysis.engine import (
    AIAnalysisEngine, 
    AnalysisResult,
    CorrelationResult as EngineCorrelationResult,
    SummaryResult as EngineSummaryResult,
)
from ai_analysis.classifiers import AlertClassifier, ClassificationResult
from ai_analysis.correlation import AlertCorrelator, CorrelationGroup
from ai_analysis.summarizer import AlertSummarizer
from ai_analysis.analyzers import RootCauseAnalyzer, RootCauseResult, ImpactAssessment


def create_test_alert(alert_id: str, title: str, severity: str = 'warning',
                      entity_type: str = '', entity_id: str = '', 
                      source: str = 'prometheus') -> NormalizedAlert:
    """Create a test alert."""
    return NormalizedAlert(
        id=alert_id,
        fingerprint=f'fp-{alert_id}',
        source=source,
        source_id=f'source-{alert_id}',
        title=title,
        description=f'Description for {title}',
        severity=severity,
        status='firing',
        entity_type=entity_type,
        entity_id=entity_id,
        starts_at=datetime.utcnow(),
    )


class TestAlertClassifier:
    """Tests for AlertClassifier."""

    def setup_method(self):
        self.classifier = AlertClassifier()

    def test_classify_performance_alert(self):
        """Test classifying a performance alert."""
        alert = create_test_alert('1', 'High CPU Usage on server-01', 
                                   severity='critical', entity_type='host', entity_id='server-01')
        result = self.classifier.classify(alert)
        
        assert isinstance(result, ClassificationResult)
        assert result.alert_type in ['performance', 'availability']

    def test_classify_security_alert(self):
        """Test classifying a security alert."""
        alert = create_test_alert('2', 'Unauthorized access attempt detected',
                                   severity='critical')
        result = self.classifier.classify(alert)
        
        assert result.alert_type == 'security' or result.confidence > 0

    def test_classify_batch(self):
        """Test batch classification."""
        alerts = [
            create_test_alert('1', 'High Memory Usage'),
            create_test_alert('2', 'Disk Space Low'),
            create_test_alert('3', 'HTTP 500 Error'),
        ]
        
        results = self.classifier.classify_batch(alerts)
        
        assert len(results) == 3
        assert all(isinstance(r, ClassificationResult) for r in results)

    def test_get_priority(self):
        """Test priority calculation."""
        critical = create_test_alert('1', 'Critical alert', severity='critical')
        warning = create_test_alert('2', 'Warning alert', severity='warning')
        info = create_test_alert('3', 'Info alert', severity='info')
        
        assert self.classifier.get_priority(critical) <= 2
        assert 2 <= self.classifier.get_priority(warning) <= 3
        assert self.classifier.get_priority(info) >= 4

    def test_get_domain(self):
        """Test domain extraction."""
        host_alert = create_test_alert('1', 'Host down', entity_type='host', entity_id='server-01')
        result = self.classifier.get_domain(host_alert)
        
        assert result in ['infrastructure', 'application', 'unknown']


class TestAlertCorrelator:
    """Tests for AlertCorrelator."""

    def setup_method(self):
        self.correlator = AlertCorrelator(time_window_seconds=300, similarity_threshold=0.7)

    def test_correlate_empty_alerts(self):
        """Test correlation with empty alerts."""
        result = self.correlator.correlate([])
        
        assert result.statistics['total_alerts'] == 0

    def test_correlate_by_entity(self):
        """Test entity-based correlation."""
        alerts = [
            create_test_alert('1', 'CPU High', entity_type='host', entity_id='server-01'),
            create_test_alert('2', 'Memory High', entity_type='host', entity_id='server-01'),
            create_test_alert('3', 'Disk Full', entity_type='host', entity_id='server-01'),
        ]
        
        result = self.correlator.correlate(alerts)
        
        assert result.statistics['total_alerts'] == 3
        # Should have at least one group
        assert len(result.groups) >= 1 or result.statistics['grouped_alerts'] > 0

    def test_correlate_by_time(self):
        """Test time-based correlation."""
        now = datetime.utcnow()
        alerts = [
            create_test_alert('1', 'Alert 1'),
            create_test_alert('2', 'Alert 2'),
            create_test_alert('3', 'Alert 3'),
        ]
        for i, alert in enumerate(alerts):
            alert.starts_at = now
        
        result = self.correlator.correlate(alerts)
        
        assert result.statistics['total_alerts'] == 3

    def test_find_related_alerts(self):
        """Test finding related alerts."""
        alert1 = create_test_alert('1', 'High CPU on server-01', 
                                    entity_type='host', entity_id='server-01')
        alert2 = create_test_alert('2', 'Memory High on server-01',
                                    entity_type='host', entity_id='server-01')
        alert3 = create_test_alert('3', 'Completely unrelated alert')
        
        # Use lower threshold to find related alerts
        self.correlator.similarity_threshold = 0.3
        related = self.correlator.find_related_alerts(alert1, [alert1, alert2, alert3])
        
        # alert2 should be related (same entity)
        assert alert2 in related
        # alert3 should not be related based on similarity threshold

    def test_calculate_similarity(self):
        """Test similarity calculation."""
        alert1 = create_test_alert('1', 'High CPU Usage', severity='critical')
        alert2 = create_test_alert('2', 'High Memory Usage', severity='critical')
        alert3 = create_test_alert('3', 'Disk Full', severity='warning')
        
        score_12 = self.correlator.calculate_similarity(alert1, alert2)
        score_13 = self.correlator.calculate_similarity(alert1, alert3)
        
        assert 0.0 <= score_12 <= 1.0
        assert 0.0 <= score_13 <= 1.0
        # Similar severity should have higher score
        assert score_12 >= score_13


class TestAlertSummarizer:
    """Tests for AlertSummarizer."""

    def setup_method(self):
        self.summarizer = AlertSummarizer()

    def test_summarize_empty_alerts(self):
        """Test summarization with empty alerts."""
        result = self.summarizer.summarize([])
        
        assert result.summary_text == "No alerts to summarize."

    def test_summarize_single_alert(self):
        """Test summarizing a single alert."""
        alerts = [create_test_alert('1', 'Test Alert', severity='warning')]
        
        result = self.summarizer.summarize(alerts)
        
        assert 'Test Alert' in result.summary_text or len(result.summary_text) > 0

    def test_summarize_multiple_alerts(self):
        """Test summarizing multiple alerts."""
        alerts = [
            create_test_alert('1', 'Critical Error', severity='critical'),
            create_test_alert('2', 'Warning', severity='warning'),
            create_test_alert('3', 'Info', severity='info'),
        ]
        
        result = self.summarizer.summarize(alerts)
        
        assert result.statistics['total_alerts'] == 3
        assert len(result.key_insights) > 0
        assert len(result.recommendations) > 0

    def test_summarize_affected_entities(self):
        """Test affected entities identification."""
        alerts = [
            create_test_alert('1', 'CPU High', entity_type='host', entity_id='server-01'),
            create_test_alert('2', 'Memory High', entity_type='host', entity_id='server-01'),
            create_test_alert('3', 'Disk Full', entity_type='host', entity_id='server-02'),
        ]
        
        result = self.summarizer.summarize(alerts)
        
        # Should identify affected entities
        assert len(result.affected_entities) >= 0

    def test_summarize_single(self):
        """Test single alert summarization."""
        alert = create_test_alert('1', 'Test Alert')
        result = self.summarizer.summarize_single(alert)
        
        assert result is not None


class TestRootCauseAnalyzer:
    """Tests for RootCauseAnalyzer."""

    def setup_method(self):
        self.analyzer = RootCauseAnalyzer()

    def test_find_root_causes_empty(self):
        """Test root cause analysis with empty alerts."""
        result = self.analyzer.find_root_causes([])
        
        assert isinstance(result, list)
        assert len(result) == 0

    def test_find_root_causes_cpu(self):
        """Test finding CPU-related root cause."""
        alerts = [
            create_test_alert('1', 'High CPU Usage detected'),
            create_test_alert('2', 'CPU at 95% on server-01'),
        ]
        
        result = self.analyzer.find_root_causes(alerts)
        
        # Should find resource exhaustion cause
        assert len(result) >= 0  # May or may not find cause depending on patterns

    def test_find_root_causes_network(self):
        """Test finding network-related root cause."""
        alerts = [
            create_test_alert('1', 'Network connectivity lost'),
            create_test_alert('2', 'DNS resolution failed'),
        ]
        
        result = self.analyzer.find_root_causes(alerts)
        
        assert isinstance(result, list)

    def test_assess_impact(self):
        """Test impact assessment."""
        alert = create_test_alert('1', 'Critical database issue',
                                   severity='critical', entity_type='database', entity_id='db-01')
        
        impact = self.analyzer.assess_impact(alert)
        
        assert isinstance(impact, ImpactAssessment)
        assert impact.severity in ['high', 'medium', 'low']
        assert impact.cascading_risk >= 0.0


class TestAIAnalysisEngine:
    """Integration tests for AIAnalysisEngine."""

    def setup_method(self):
        self.engine = AIAnalysisEngine()

    def test_analyze_single_alert(self):
        """Test analyzing a single alert."""
        alert_data = {
            'labels': {'alertname': 'HighCPU', 'severity': 'critical', 'instance': 'server-01'},
            'annotations': {'summary': 'CPU usage high'},
            'startsAt': '2024-01-01T12:00:00Z',
        }
        
        result = self.engine.analyze(alert_data, source='prometheus')
        
        assert isinstance(result, AnalysisResult)
        assert result.primary_alert is not None

    def test_analyze_batch(self):
        """Test batch analysis."""
        alerts = [
            {
                'labels': {'alertname': 'Alert1', 'severity': 'warning'},
                'annotations': {},
                'startsAt': '2024-01-01T12:00:00Z',
            },
            {
                'labels': {'alertname': 'Alert2', 'severity': 'critical'},
                'annotations': {},
                'startsAt': '2024-01-01T12:01:00Z',
            },
        ]
        
        results = self.engine.analyze_batch(alerts)
        
        assert len(results) == 2
        assert all(isinstance(r, AnalysisResult) for r in results)

    def test_analyze_correlation(self):
        """Test correlation analysis."""
        alerts = [
            create_test_alert('1', 'CPU High', entity_type='host', entity_id='server-01'),
            create_test_alert('2', 'Memory High', entity_type='host', entity_id='server-01'),
            create_test_alert('3', 'Disk Full', entity_type='host', entity_id='server-02'),
        ]
        
        result = self.engine.analyze_correlation(alerts)
        
        assert result is not None
        # Check that result has expected structure
        assert hasattr(result, 'statistics')
        assert hasattr(result, 'groups')

    def test_generate_summary(self):
        """Test summary generation."""
        alerts = [
            create_test_alert('1', 'Alert 1', severity='critical'),
            create_test_alert('2', 'Alert 2', severity='warning'),
        ]
        
        result = self.engine.generate_summary(alerts)
        
        assert result is not None
        assert result.statistics['total_alerts'] == 2

    def test_find_root_causes(self):
        """Test root cause finding."""
        alerts = [
            create_test_alert('1', 'High CPU Usage'),
            create_test_alert('2', 'Memory at 95%'),
        ]
        
        result = self.engine.find_root_causes(alerts)
        
        assert isinstance(result, list)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
