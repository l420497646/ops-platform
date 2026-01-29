"""
AI Ops Platform - 告警摘要生成器
AI Ops Platform - Alert Summarizer

功能描述 / Function Description:
- 告警摘要生成 / Alert Summary Generation
- 关键洞察提取 / Key Insights Extraction
- 影响实体分析 / Affected Entity Analysis
- 统计信息汇总 / Statistics Aggregation
- 可行性建议生成 / Actionable Recommendations

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

from alerts.schema import NormalizedAlert

logger = logging.getLogger(__name__)


@dataclass
class SummaryResult:
    """Result of alert summarization."""
    summary_text: str
    key_insights: List[str]
    affected_entities: List[Dict[str, Any]]
    statistics: Dict[str, Any]
    recommendations: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'summary_text': self.summary_text,
            'key_insights': self.key_insights,
            'affected_entities': self.affected_entities,
            'statistics': self.statistics,
            'recommendations': self.recommendations,
            'metadata': self.metadata,
        }


class AlertSummarizer:
    """
    Alert summarization engine.

    Generates human-readable summaries with:
    - Overall situation assessment
    - Key insights and patterns
    - Affected entities list
    - Actionable recommendations
    """

    def __init__(self, max_summary_length: int = 500):
        """
        Initialize summarizer.

        Args:
            max_summary_length: Maximum characters in summary
        """
        self.max_summary_length = max_summary_length

        # Severity keywords for insight generation
        self.severity_keywords = {
            'critical': ['outage', 'down', 'failure', 'severe', 'critical'],
            'warning': ['degraded', 'high', 'elevated', 'warning', 'attention'],
            'info': ['informational', 'note', 'monitor', 'check'],
        }

    def summarize(self, alerts: List[NormalizedAlert]) -> SummaryResult:
        """
        Generate summary for a list of alerts.

        Args:
            alerts: List of normalized alerts

        Returns:
            SummaryResult with summary and insights
        """
        if not alerts:
            return SummaryResult(
                summary_text="No alerts to summarize.",
                key_insights=["No alert data available"],
                affected_entities=[],
                statistics={'total_alerts': 0, 'by_severity': {}, 'by_source': {}},
                recommendations=["Check monitoring systems for active alerts"],
            )

        logger.info(f"Summarizing {len(alerts)} alerts")

        # Calculate statistics
        statistics = self._calculate_statistics(alerts)

        # Generate key insights
        key_insights = self._generate_insights(alerts, statistics)

        # Identify affected entities
        affected_entities = self._identify_affected_entities(alerts)

        # Generate recommendations
        recommendations = self._generate_recommendations(alerts, statistics)

        # Build summary text
        summary_text = self._build_summary(alerts, statistics, key_insights)

        return SummaryResult(
            summary_text=summary_text,
            key_insights=key_insights,
            affected_entities=affected_entities,
            statistics=statistics,
            recommendations=recommendations,
            metadata={'generated_at': datetime.utcnow().isoformat()},
        )

    def summarize_single(self, alert: NormalizedAlert) -> SummaryResult:
        """
        Generate summary for a single alert.

        Args:
            alert: Single normalized alert

        Returns:
            SummaryResult for the single alert
        """
        return self.summarize([alert])

    def _calculate_statistics(self, alerts: List[NormalizedAlert]) -> Dict[str, Any]:
        """Calculate alert statistics."""
        by_severity: Dict[str, int] = {}
        by_source: Dict[str, int] = {}
        by_type: Dict[str, int] = {}
        entity_counts: Dict[str, Dict[str, int]] = {}

        for alert in alerts:
            # Count by severity
            by_severity[alert.severity] = by_severity.get(alert.severity, 0) + 1
            # Count by source
            by_source[alert.source] = by_source.get(alert.source, 0) + 1
            # Count by entity type
            if alert.entity_type:
                if alert.entity_type not in entity_counts:
                    entity_counts[alert.entity_type] = {}
                entity_counts[alert.entity_type][alert.entity_id] = \
                    entity_counts[alert.entity_type].get(alert.entity_id, 0) + 1

        # Calculate time range
        times = [a.starts_at for a in alerts if a.starts_at]
        time_range = None
        if times:
            time_range = {
                'earliest': min(times).isoformat(),
                'latest': max(times).isoformat(),
                'duration_minutes': (max(times) - min(times)).total_seconds() / 60,
            }

        # Count active vs resolved
        active_count = sum(1 for a in alerts if a.is_active())
        resolved_count = len(alerts) - active_count

        return {
            'total_alerts': len(alerts),
            'by_severity': by_severity,
            'by_source': by_source,
            'by_entity_type': entity_counts,
            'time_range': time_range,
            'active_alerts': active_count,
            'resolved_alerts': resolved_count,
        }

    def _generate_insights(
        self,
        alerts: List[NormalizedAlert],
        statistics: Dict[str, Any]
    ) -> List[str]:
        """Generate key insights from alert analysis."""
        insights = []

        # Overall assessment
        total = statistics['total_alerts']
        if total == 1:
            insights.append("Single alert detected")
        else:
            insights.append(f"{total} alerts detected in total")

        # Severity distribution
        by_severity = statistics.get('by_severity', {})
        if 'critical' in by_severity:
            insights.append(f"{by_severity['critical']} critical alerts require immediate attention")
        if 'warning' in by_severity:
            insights.append(f"{by_severity['warning']} warnings need review")

        # Active status
        active = statistics.get('active_alerts', 0)
        if active > 0:
            insights.append(f"{active} alerts are currently active")

        # Source analysis
        by_source = statistics.get('by_source', {})
        if len(by_source) > 1:
            sources = sorted(by_source.items(), key=lambda x: x[1], reverse=True)
            top_source = sources[0]
            insights.append(f"Primary alert source: {top_source[0]} ({top_source[1]} alerts)")

        # Entity impact
        by_entity = statistics.get('by_entity_type', {})
        for entity_type, entities in by_entity.items():
            if len(entities) > 1:
                most_affected = max(entities.items(), key=lambda x: x[1])
                insights.append(f"Most affected {entity_type}: {most_affected[0]} ({most_affected[1]} alerts)")

        # Time patterns
        time_range = statistics.get('time_range')
        if time_range and time_range.get('duration_minutes', 0) > 60:
            insights.append(f"Alert burst over {time_range['duration_minutes']:.0f} minutes")

        return insights

    def _identify_affected_entities(self, alerts: List[NormalizedAlert]) -> List[Dict[str, Any]]:
        """Identify and list affected entities."""
        entity_map: Dict[str, Dict[str, Any]] = {}

        for alert in alerts:
            if not alert.entity_type or not alert.entity_id:
                continue

            key = f"{alert.entity_type}:{alert.entity_id}"
            if key not in entity_map:
                entity_map[key] = {
                    'entity_type': alert.entity_type,
                    'entity_id': alert.entity_id,
                    'alert_count': 0,
                    'severities': set(),
                    'sources': set(),
                    'first_alert': alert.starts_at,
                    'last_alert': alert.starts_at,
                }

            entity = entity_map[key]
            entity['alert_count'] += 1
            entity['severities'].add(alert.severity)
            entity['sources'].add(alert.source)
            if alert.starts_at:
                if entity['first_alert'] is None or alert.starts_at < entity['first_alert']:
                    entity['first_alert'] = alert.starts_at
                if alert.starts_at > entity['last_alert']:
                    entity['last_alert'] = alert.starts_at

        # Convert to list and sort by alert count
        entities = []
        for info in entity_map.values():
            entities.append({
                'entity_type': info['entity_type'],
                'entity_id': info['entity_id'],
                'alert_count': info['alert_count'],
                'severities': list(info['severities']),
                'sources': list(info['sources']),
                'first_alert': info['first_alert'].isoformat() if info['first_alert'] else None,
                'last_alert': info['last_alert'].isoformat() if info['last_alert'] else None,
            })

        entities.sort(key=lambda x: x['alert_count'], reverse=True)
        return entities[:20]  # Limit to top 20

    def _generate_recommendations(
        self,
        alerts: List[NormalizedAlert],
        statistics: Dict[str, Any]
    ) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []

        by_severity = statistics.get('by_severity', {})

        # Critical alerts
        if 'critical' in by_severity:
            recommendations.append("URGENT: Address critical alerts immediately - potential service outage")

        # High concentration on single entity
        by_entity = statistics.get('by_entity_type', {})
        for entity_type, entities in by_entity.items():
            max_alerts = max(entities.values()) if entities else 0
            if max_alerts >= 5:
                most_affected = max(entities.items(), key=lambda x: x[1])
                recommendations.append(
                    f"Investigate {entity_type} '{most_affected[0]}' - "
                    f"experiencing {most_affected[1]} alerts"
                )

        # Multiple sources
        by_source = statistics.get('by_source', {})
        if len(by_source) > 2:
            recommendations.append("Multiple alert sources active - consider centralizing monitoring")

        # Time-based recommendations
        time_range = statistics.get('time_range')
        if time_range and time_range.get('duration_minutes', 0) < 5:
            recommendations.append("Rapid alert onset detected - possible cascading failure")

        # General recommendations
        if not recommendations:
            recommendations.append("Monitor situation and review alerts as needed")
            recommendations.append("Consider adding runbook documentation for common alerts")

        return recommendations[:5]  # Limit to 5 recommendations

    def _build_summary(
        self,
        alerts: List[NormalizedAlert],
        statistics: Dict[str, Any],
        insights: List[str]
    ) -> str:
        """Build the summary text."""
        total = statistics['total_alerts']
        by_severity = statistics.get('by_severity', {})

        # Start with situation assessment
        if 'critical' in by_severity and by_severity['critical'] > 0:
            situation = "CRITICAL: Multiple critical alerts require immediate attention"
        elif 'warning' in by_severity and by_severity['warning'] > 0:
            situation = "WARNING: Elevated alert levels detected"
        else:
            situation = "SITUATION: Alert monitoring active"

        # Build summary
        summary_parts = [situation]
        summary_parts.append(f"\n\nTotal: {total} alert(s)")

        if by_severity:
            severity_parts = []
            for sev in ['critical', 'warning', 'info', 'unknown']:
                if sev in by_severity:
                    severity_parts.append(f"{by_severity[sev]} {sev}")
            if severity_parts:
                summary_parts.append(f" | {' | '.join(severity_parts)}")

        # Add key insights
        if insights:
            summary_parts.append("\n\nKey Insights:")
            for insight in insights[:5]:
                summary_parts.append(f"  - {insight}")

        summary_text = ''.join(summary_parts)

        # Truncate if needed
        if len(summary_text) > self.max_summary_length:
            summary_text = summary_text[:self.max_summary_length - 50] + "...\n[Summary truncated]"

        return summary_text
