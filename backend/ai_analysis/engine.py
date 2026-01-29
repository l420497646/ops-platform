"""
AI Ops Platform - AI分析引擎
AI Ops Platform - AI Analysis Engine

功能描述 / Function Description:
- 告警分类处理 / Alert Classification Processing
- 告警关联分析 / Alert Correlation Analysis
- 告警摘要生成 / Alert Summarization
- 根因分析 / Root Cause Analysis
- 分析结果管理 / Analysis Result Management

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""



import logging
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, List, Optional, Set

from alerts.schema import NormalizedAlert, AlertSeverity, AlertStatus

# Import normalizer (will be optional in constructor)
try:
    from alerts.normalizers import AlertNormalizer
except ImportError:
    AlertNormalizer = None  # type: ignore

logger = logging.getLogger(__name__)


@dataclass
class AnalysisResult:
    """
    Result of analyzing a single alert.

    Contains classification, correlation, summary, and root cause information.
    """
    # Identification
    analysis_id: str
    primary_alert: NormalizedAlert
    source: Optional[str] = None

    # Analysis components
    correlated_alerts: List[NormalizedAlert] = field(default_factory=list)
    summary: Optional[str] = None
    root_causes: List[str] = field(default_factory=list)
    suggested_actions: List[str] = field(default_factory=list)

    # Classification
    severity: str = 'unknown'
    confidence: float = 0.0
    classification: Optional[str] = None

    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    analyzed_at: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'analysis_id': self.analysis_id,
            'source': self.source,
            'primary_alert': self.primary_alert.to_dict() if self.primary_alert else None,
            'correlated_alerts': [a.to_dict() for a in self.correlated_alerts],
            'summary': self.summary,
            'root_causes': self.root_causes,
            'suggested_actions': self.suggested_actions,
            'severity': self.severity,
            'confidence': self.confidence,
            'classification': self.classification,
            'metadata': self.metadata,
            'analyzed_at': self.analyzed_at.isoformat() if self.analyzed_at else None,
        }


@dataclass
class CorrelationGroup:
    """
    Group of correlated alerts.
    """
    group_id: str
    alerts: List[NormalizedAlert] = field(default_factory=list)
    common_pattern: str = ''
    correlation_score: float = 0.0
    affected_entities: List[str] = field(default_factory=list)
    first_alert_at: Optional[datetime] = None
    last_alert_at: Optional[datetime] = None

    def __post_init__(self):
        """Initialize derived fields."""
        if self.alerts and not self.first_alert_at:
            timestamps = [a.starts_at for a in self.alerts if a.starts_at]
            if timestamps:
                self.first_alert_at = min(timestamps)
                self.last_alert_at = max(timestamps)


@dataclass
class CorrelationResult:
    """
    Result of alert correlation analysis.
    """
    groups: List[CorrelationGroup] = field(default_factory=list)
    insights: List[str] = field(default_factory=list)
    statistics: Dict[str, Any] = field(default_factory=dict)
    total_alerts: int = 0
    correlation_timestamp: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'groups': [
                {
                    'group_id': g.group_id,
                    'alerts': [a.to_dict() for a in g.alerts],
                    'common_pattern': g.common_pattern,
                    'correlation_score': g.correlation_score,
                    'affected_entities': g.affected_entities,
                    'first_alert_at': g.first_alert_at.isoformat() if g.first_alert_at else None,
                    'last_alert_at': g.last_alert_at.isoformat() if g.last_alert_at else None,
                }
                for g in self.groups
            ],
            'insights': self.insights,
            'statistics': self.statistics,
            'total_alerts': self.total_alerts,
            'correlation_timestamp': self.correlation_timestamp.isoformat() if self.correlation_timestamp else None,
        }


@dataclass
class SummaryResult:
    """
    Result of alert summarization.
    """
    summary_text: str
    key_insights: List[str] = field(default_factory=list)
    affected_entities: List[str] = field(default_factory=list)
    statistics: Dict[str, Any] = field(default_factory=dict)
    severity_breakdown: Dict[str, int] = field(default_factory=dict)
    status_breakdown: Dict[str, int] = field(default_factory=dict)
    summarized_at: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'summary_text': self.summary_text,
            'key_insights': self.key_insights,
            'affected_entities': self.affected_entities,
            'statistics': self.statistics,
            'severity_breakdown': self.severity_breakdown,
            'status_breakdown': self.status_breakdown,
            'summarized_at': self.summarized_at.isoformat() if self.summarized_at else None,
        }


@dataclass
class RootCauseResult:
    """
    Result of root cause analysis.
    """
    cause: str
    evidence: List[str] = field(default_factory=list)
    probability: float = 0.0
    suggested_fix: str = ''
    affected_alerts: List[str] = field(default_factory=list)  # Alert IDs
    confidence_level: str = 'low'  # low, medium, high
    analyzed_at: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'cause': self.cause,
            'evidence': self.evidence,
            'probability': self.probability,
            'suggested_fix': self.suggested_fix,
            'affected_alerts': self.affected_alerts,
            'confidence_level': self.confidence_level,
            'analyzed_at': self.analyzed_at.isoformat() if self.analyzed_at else None,
        }


class AIAnalysisEngine:
    """
    Main AI Analysis Engine for alert processing.

    This engine coordinates multiple AI components to provide comprehensive
    alert analysis including classification, correlation, summarization,
    and root cause analysis.

    Attributes:
        normalizer: Optional alert normalizer instance
        classifier: Alert classifier component
        correlator: Alert correlator component
        summarizer: Alert summarizer component
        root_cause_analyzer: Root cause analyzer component
    """

    def __init__(self, normalizer: Optional['AlertNormalizer'] = None):
        """
        Initialize the AI Analysis Engine.

        Args:
            normalizer: Optional AlertNormalizer instance for normalizing alerts
        """
        self.normalizer = normalizer

        # Initialize composed components
        # These will be replaced with actual implementations in separate modules
        self.classifier = self._create_classifier()
        self.correlator = self._create_correlator()
        self.summarizer = self._create_summarizer()
        self.root_cause_analyzer = self._create_root_cause_analyzer()

        logger.info("AI Analysis Engine initialized")

    def _create_classifier(self) -> Any:
        """Create or retrieve alert classifier component."""
        # TODO: Replace with actual AlertClassifier implementation
        logger.debug("Creating classifier component (stub)")
        return None

    def _create_correlator(self) -> Any:
        """Create or retrieve alert correlator component."""
        # TODO: Replace with actual AlertCorrelator implementation
        logger.debug("Creating correlator component (stub)")
        return None

    def _create_summarizer(self) -> Any:
        """Create or retrieve alert summarizer component."""
        # TODO: Replace with actual AlertSummarizer implementation
        logger.debug("Creating summarizer component (stub)")
        return None

    def _create_root_cause_analyzer(self) -> Any:
        """Create or retrieve root cause analyzer component."""
        # TODO: Replace with actual RootCauseAnalyzer implementation
        logger.debug("Creating root cause analyzer component (stub)")
        return None

    def analyze(
        self,
        alert_data: Dict[str, Any],
        source: Optional[str] = None
    ) -> AnalysisResult:
        """
        Analyze a single alert.

        This method performs comprehensive analysis on a single alert including
        classification, correlation with related alerts, summarization,
        and root cause analysis.

        Args:
            alert_data: Raw alert data dictionary
            source: Optional source identifier (e.g., 'prometheus', 'grafana')

        Returns:
            AnalysisResult containing comprehensive analysis information
        """
        analysis_id = str(uuid.uuid4())
        logger.info(f"Starting analysis {analysis_id} for alert from source: {source}")

        try:
            # Normalize the alert if normalizer is available
            if self.normalizer:
                normalized_alert = self.normalizer.normalize(alert_data, source)
            else:
                # Create a basic normalized alert from raw data
                normalized_alert = self._basic_normalize(alert_data, source)

            # Perform classification
            classification = self._classify_alert(normalized_alert)

            # Find correlated alerts (empty list for single alert analysis)
            correlated_alerts: List[NormalizedAlert] = []

            # Generate summary
            summary = self._generate_single_summary(normalized_alert)

            # Analyze root causes
            root_causes = self._analyze_single_root_cause(normalized_alert)

            # Determine severity
            severity = normalized_alert.severity if normalized_alert else 'unknown'

            # Generate suggested actions
            suggested_actions = self._generate_actions(normalized_alert, root_causes)

            # Build result
            result = AnalysisResult(
                analysis_id=analysis_id,
                primary_alert=normalized_alert,
                source=source,
                correlated_alerts=correlated_alerts,
                summary=summary,
                root_causes=root_causes,
                suggested_actions=suggested_actions,
                severity=severity,
                confidence=0.8,  # Placeholder confidence
                classification=classification,
                metadata={
                    'source': source,
                    'alert_id': normalized_alert.id if normalized_alert else None,
                }
            )

            logger.info(f"Analysis {analysis_id} completed successfully")
            return result

        except Exception as e:
            logger.error(f"Error during analysis {analysis_id}: {str(e)}")
            # Return minimal result on error
            return AnalysisResult(
                analysis_id=analysis_id,
                primary_alert=self._basic_normalize(alert_data, source),
                source=source,
                severity='unknown',
                confidence=0.0,
                metadata={'error': str(e)}
            )

    def analyze_batch(
        self,
        alerts: List[Dict[str, Any]],
        source: Optional[str] = None
    ) -> List[AnalysisResult]:
        """
        Analyze a batch of alerts.

        Args:
            alerts: List of raw alert data dictionaries
            source: Optional source identifier

        Returns:
            List of AnalysisResult objects for each alert
        """
        logger.info(f"Starting batch analysis for {len(alerts)} alerts")

        results = []
        for idx, alert_data in enumerate(alerts):
            try:
                result = self.analyze(alert_data, source)
                results.append(result)
                logger.debug(f"Analyzed alert {idx + 1}/{len(alerts)}")
            except Exception as e:
                logger.error(f"Error analyzing alert {idx + 1}: {str(e)}")
                # Add minimal result on error
                results.append(AnalysisResult(
                    analysis_id=str(uuid.uuid4()),
                    primary_alert=self._basic_normalize(alert_data, source),
                    source=source,
                    severity='unknown',
                    confidence=0.0,
                    metadata={'error': str(e)}
                ))

        logger.info(f"Batch analysis completed: {len(results)} results")
        return results

    def analyze_correlation(
        self,
        alerts: List[NormalizedAlert]
    ) -> CorrelationResult:
        """
        Analyze correlations among multiple alerts.

        This method groups related alerts based on patterns, entities,
        timing, and other factors to identify relationships.

        Args:
            alerts: List of normalized alerts to analyze

        Returns:
            CorrelationResult containing grouped alerts and insights
        """
        logger.info(f"Starting correlation analysis for {len(alerts)} alerts")

        result = CorrelationResult(
            total_alerts=len(alerts)
        )

        if not alerts:
            logger.warning("No alerts provided for correlation analysis")
            return result

        try:
            # Group alerts by entity
            entity_groups: Dict[str, List[NormalizedAlert]] = {}
            for alert in alerts:
                entity_key = f"{alert.entity_type}:{alert.entity_id}"
                if entity_key not in entity_groups:
                    entity_groups[entity_key] = []
                entity_groups[entity_key].append(alert)

            # Create correlation groups
            for entity_key, entity_alerts in entity_groups.items():
                group = CorrelationGroup(
                    group_id=str(uuid.uuid4()),
                    alerts=entity_alerts,
                    common_pattern=entity_key,
                    correlation_score=1.0,
                    affected_entities=[entity_key],
                )
                result.groups.append(group)

            # Generate insights
            result.insights = self._generate_correlation_insights(result.groups, alerts)

            # Generate statistics
            result.statistics = {
                'total_groups': len(result.groups),
                'max_group_size': max((len(g.alerts) for g in result.groups), default=0),
                'unique_entities': len(entity_groups),
                'time_span_hours': self._calculate_time_span(alerts),
            }

            logger.info(f"Correlation analysis completed: {len(result.groups)} groups identified")
            return result

        except Exception as e:
            logger.error(f"Error during correlation analysis: {str(e)}")
            result.insights = [f"Correlation analysis failed: {str(e)}"]
            return result

    def generate_summary(
        self,
        alerts: List[NormalizedAlert]
    ) -> SummaryResult:
        """
        Generate a summary of multiple alerts.

        Args:
            alerts: List of normalized alerts to summarize

        Returns:
            SummaryResult containing summary text and key insights
        """
        logger.info(f"Generating summary for {len(alerts)} alerts")

        if not alerts:
            return SummaryResult(
                summary_text="No alerts to summarize.",
                statistics={'total_alerts': 0}
            )

        try:
            # Calculate statistics
            severity_counts: Dict[str, int] = {}
            status_counts: Dict[str, int] = {}
            affected_entities: Set[str] = set()

            for alert in alerts:
                severity = alert.severity or 'unknown'
                severity_counts[severity] = severity_counts.get(severity, 0) + 1

                status = alert.status or 'unknown'
                status_counts[status] = status_counts.get(status, 0) + 1

                entity_key = f"{alert.entity_type}:{alert.entity_id}"
                affected_entities.add(entity_key)

            # Generate summary text
            summary_text = self._build_summary_text(alerts, severity_counts, status_counts)

            # Extract key insights
            key_insights = self._extract_key_insights(alerts, severity_counts)

            # Build result
            result = SummaryResult(
                summary_text=summary_text,
                key_insights=key_insights,
                affected_entities=list(affected_entities),
                statistics={
                    'total_alerts': len(alerts),
                    'unique_entities': len(affected_entities),
                },
                severity_breakdown=severity_counts,
                status_breakdown=status_counts,
            )

            logger.info(f"Summary generated successfully: {len(key_insights)} insights")
            return result

        except Exception as e:
            logger.error(f"Error during summary generation: {str(e)}")
            return SummaryResult(
                summary_text=f"Failed to generate summary: {str(e)}",
                statistics={'total_alerts': len(alerts), 'error': str(e)}
            )

    def find_root_causes(
        self,
        alerts: List[NormalizedAlert]
    ) -> List[RootCauseResult]:
        """
        Find root causes for a set of alerts.

        Args:
            alerts: List of normalized alerts to analyze

        Returns:
            List of RootCauseResult objects with identified root causes
        """
        logger.info(f"Finding root causes for {len(alerts)} alerts")

        results: List[RootCauseResult] = []

        if not alerts:
            logger.warning("No alerts provided for root cause analysis")
            return results

        try:
            # Group alerts by entity for root cause analysis
            entity_groups: Dict[str, List[NormalizedAlert]] = {}
            for alert in alerts:
                entity_key = f"{alert.entity_type}:{alert.entity_id}"
                if entity_key not in entity_groups:
                    entity_groups[entity_key] = []
                entity_groups[entity_key].append(alert)

            # Analyze each entity group for root causes
            for entity_key, entity_alerts in entity_groups.items():
                root_cause = self._analyze_entity_root_cause(entity_key, entity_alerts)
                if root_cause:
                    results.append(root_cause)

            logger.info(f"Root cause analysis completed: {len(results)} causes identified")
            return results

        except Exception as e:
            logger.error(f"Error during root cause analysis: {str(e)}")
            # Return error result
            return [
                RootCauseResult(
                    cause=f"Root cause analysis failed: {str(e)}",
                    probability=0.0,
                    suggested_fix="Review logs manually",
                    confidence_level='low'
                )
            ]

    # Private helper methods

    def _basic_normalize(
        self,
        alert_data: Dict[str, Any],
        source: Optional[str] = None
    ) -> NormalizedAlert:
        """
        Basic normalization when no normalizer is available.

        Args:
            alert_data: Raw alert data
            source: Source identifier

        Returns:
            NormalizedAlert object
        """
        return NormalizedAlert(
            id=alert_data.get('id', str(uuid.uuid4())),
            fingerprint=alert_data.get('fingerprint', ''),
            source=source or alert_data.get('source', 'unknown'),
            source_id=alert_data.get('source_id', ''),
            title=alert_data.get('title', 'Unknown Alert'),
            description=alert_data.get('description', ''),
            severity=alert_data.get('severity', 'unknown'),
            status=alert_data.get('status', 'firing'),
            entity_type=alert_data.get('entity_type', 'unknown'),
            entity_id=alert_data.get('entity_id', 'unknown'),
            starts_at=self._parse_timestamp(alert_data.get('starts_at')),
            ends_at=self._parse_timestamp(alert_data.get('ends_at')),
            labels=alert_data.get('labels', {}),
            annotations=alert_data.get('annotations', {}),
            raw_data=alert_data,
        )

    def _classify_alert(self, alert: NormalizedAlert) -> Optional[str]:
        """
        Classify an alert.

        Args:
            alert: Normalized alert to classify

        Returns:
            Classification string
        """
        # TODO: Implement actual classification logic
        # For now, use title and description to infer category
        title_lower = alert.title.lower()
        desc_lower = alert.description.lower()

        if any(keyword in title_lower or keyword in desc_lower for keyword in ['cpu', 'memory', 'disk']):
            return 'resource'
        elif any(keyword in title_lower or keyword in desc_lower for keyword in ['network', 'connectivity', 'connection']):
            return 'network'
        elif any(keyword in title_lower or keyword in desc_lower for keyword in ['service', 'application', 'app']):
            return 'application'
        elif any(keyword in title_lower or keyword in desc_lower for keyword in ['database', 'db', 'sql']):
            return 'database'
        else:
            return 'general'

    def _generate_single_summary(self, alert: NormalizedAlert) -> str:
        """
        Generate summary for a single alert.

        Args:
            alert: Normalized alert

        Returns:
            Summary text
        """
        severity_emoji = self._get_severity_emoji(alert.severity)
        return f"{severity_emoji} {alert.title}: {alert.description[:200]}"

    def _analyze_single_root_cause(self, alert: NormalizedAlert) -> List[str]:
        """
        Analyze root cause for a single alert.

        Args:
            alert: Normalized alert

        Returns:
            List of potential root causes
        """
        # TODO: Implement actual root cause analysis
        return [f"Alert on {alert.entity_type}:{alert.entity_id} requires investigation"]

    def _generate_actions(
        self,
        alert: NormalizedAlert,
        root_causes: List[str]
    ) -> List[str]:
        """
        Generate suggested actions based on alert and root causes.

        Args:
            alert: Normalized alert
            root_causes: List of root causes

        Returns:
            List of suggested actions
        """
        actions = []
        if alert.severity == AlertSeverity.CRITICAL.value:
            actions.append("Immediate investigation required")
        elif alert.severity == AlertSeverity.WARNING.value:
            actions.append("Monitor and investigate within 1 hour")

        if alert.entity_type == 'host':
            actions.append("Check host system metrics")
        elif alert.entity_type == 'service':
            actions.append("Check service health and logs")

        return actions

    def _generate_correlation_insights(
        self,
        groups: List[CorrelationGroup],
        alerts: List[NormalizedAlert]
    ) -> List[str]:
        """
        Generate insights from correlation analysis.

        Args:
            groups: List of correlation groups
            alerts: Original alerts list

        Returns:
            List of insights
        """
        insights = []
        if len(groups) > 1:
            insights.append(f"Alerts span {len(groups)} different entities")
        if len(groups) == 1 and len(groups[0].alerts) > 1:
            insights.append(f"Multiple alerts ({len(groups[0].alerts)}) on single entity detected")

        return insights

    def _calculate_time_span(self, alerts: List[NormalizedAlert]) -> float:
        """
        Calculate time span of alerts in hours.

        Args:
            alerts: List of alerts

        Returns:
            Time span in hours
        """
        timestamps = [a.starts_at for a in alerts if a.starts_at]
        if not timestamps:
            return 0.0

        time_span = (max(timestamps) - min(timestamps)).total_seconds() / 3600.0
        return round(time_span, 2)

    def _build_summary_text(
        self,
        alerts: List[NormalizedAlert],
        severity_counts: Dict[str, int],
        status_counts: Dict[str, int]
    ) -> str:
        """
        Build summary text from alerts and statistics.

        Args:
            alerts: List of alerts
            severity_counts: Severity count dictionary
            status_counts: Status count dictionary

        Returns:
            Summary text
        """
        total_alerts = len(alerts)
        critical_count = severity_counts.get('critical', 0)
        warning_count = severity_counts.get('warning', 0)

        summary = f"Summary of {total_alerts} alerts"
        if critical_count > 0:
            summary += f" including {critical_count} critical"
        if warning_count > 0:
            summary += f" and {warning_count} warning"
        summary += " alerts."

        return summary

    def _extract_key_insights(
        self,
        alerts: List[NormalizedAlert],
        severity_counts: Dict[str, int]
    ) -> List[str]:
        """
        Extract key insights from alerts.

        Args:
            alerts: List of alerts
            severity_counts: Severity count dictionary

        Returns:
            List of insights
        """
        insights = []
        total = len(alerts)

        if severity_counts.get('critical', 0) > 0:
            critical_pct = (severity_counts['critical'] / total) * 100
            insights.append(f"{critical_pct:.1f}% of alerts are critical")

        if severity_counts.get('warning', 0) > 0:
            warning_pct = (severity_counts['warning'] / total) * 100
            insights.append(f"{warning_pct:.1f}% of alerts are warnings")

        # Entity diversity insight
        entities = set(f"{a.entity_type}:{a.entity_id}" for a in alerts)
        if len(entities) > 1:
            insights.append(f"Alerts affect {len(entities)} different entities")

        return insights

    def _analyze_entity_root_cause(
        self,
        entity_key: str,
        alerts: List[NormalizedAlert]
    ) -> Optional[RootCauseResult]:
        """
        Analyze root cause for alerts on a specific entity.

        Args:
            entity_key: Entity identifier
            alerts: List of alerts for this entity

        Returns:
            RootCauseResult or None
        """
        # TODO: Implement actual root cause analysis
        if not alerts:
            return None

        # Simple heuristic: if multiple critical alerts, likely systemic issue
        critical_count = sum(1 for a in alerts if a.severity == AlertSeverity.CRITICAL.value)

        if critical_count > 1:
            return RootCauseResult(
                cause=f"Multiple critical alerts on {entity_key} indicate potential systemic issue",
                evidence=[a.title for a in alerts if a.severity == AlertSeverity.CRITICAL.value],
                probability=0.7,
                suggested_fix="Investigate recent changes and system configuration",
                affected_alerts=[a.id for a in alerts],
                confidence_level='medium'
            )

        return None

    def _parse_timestamp(self, value: Any) -> Optional[datetime]:
        """
        Parse timestamp from various formats.

        Args:
            value: Timestamp value (can be datetime, string, or number)

        Returns:
            Parsed datetime or None
        """
        if value is None:
            return None
        if isinstance(value, datetime):
            return value
        if isinstance(value, (int, float)):
            return datetime.utcfromtimestamp(value / 1000)
        try:
            return datetime.fromisoformat(str(value).replace('Z', '+00:00').split('+')[0])
        except (ValueError, AttributeError):
            return None

    def _get_severity_emoji(self, severity: str) -> str:
        """
        Get emoji for severity level.

        Args:
            severity: Severity string

        Returns:
            Emoji character
        """
        emojis = {
            'critical': '🔴',
            'warning': '🟡',
            'info': '🔵',
            'unknown': '⚪',
        }
        return emojis.get(severity.lower(), '⚪')
