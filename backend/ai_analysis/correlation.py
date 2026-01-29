"""
AI Ops Platform - 告警关联分析
AI Ops Platform - Alert Correlation Analysis

功能描述 / Function Description:
- 实体关联分析 / Entity Correlation Analysis
- 时间关联分析 / Time Correlation Analysis
- 模式关联分析 / Pattern Correlation Analysis
- 根因分析 / Root Cause Analysis
- 级联故障识别 / Cascading Failure Identification
- 告警分组 / Alert Grouping

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""



import logging
import re
import hashlib
from typing import Dict, Any, List, Optional, Set, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field

from alerts.schema import NormalizedAlert

logger = logging.getLogger(__name__)


@dataclass
class CorrelationGroup:
    """
    Represents a group of correlated alerts.

    Attributes:
        group_id: Unique identifier for this correlation group
        alerts: List of alerts in this group
        correlation_type: Type of correlation ('entity', 'time', 'pattern', 'root_cause', 'cascading')
        strength: Correlation strength (0.0 to 1.0)
        common_attributes: Common attributes shared by alerts in this group
        insights: Insights about the correlation
    """
    group_id: str
    alerts: List[NormalizedAlert]
    correlation_type: str
    strength: float
    common_attributes: Dict[str, Any] = field(default_factory=dict)
    insights: List[str] = field(default_factory=list)

    @property
    def alert_count(self) -> int:
        """Return the number of alerts in this group."""
        return len(self.alerts)

    @property
    def severity_summary(self) -> Dict[str, int]:
        """Return summary of alerts by severity."""
        summary = {}
        for alert in self.alerts:
            severity = alert.severity or 'unknown'
            summary[severity] = summary.get(severity, 0) + 1
        return summary


@dataclass
class CorrelationResult:
    """
    Represents the result of alert correlation analysis.

    Attributes:
        groups: List of correlated alert groups
        related_pairs: Pairs of related alerts with their similarity scores
        statistics: Statistical information about the correlation
        insights: High-level insights about the overall correlation pattern
        metadata: Additional metadata about the correlation process
    """
    groups: List[CorrelationGroup] = field(default_factory=list)
    related_pairs: List[Tuple[NormalizedAlert, NormalizedAlert, float]] = field(default_factory=list)
    statistics: Dict[str, Any] = field(default_factory=dict)
    insights: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def total_groups(self) -> int:
        """Return total number of correlation groups."""
        return len(self.groups)

    @property
    def total_alerts_grouped(self) -> int:
        """Return total number of alerts in all groups."""
        return sum(group.alert_count for group in self.groups)

    @property
    def ungrouped_alerts_count(self) -> int:
        """Return count of alerts that were not grouped."""
        return self.metadata.get('total_alerts', 0) - self.total_alerts_grouped

    def get_groups_by_type(self, correlation_type: str) -> List[CorrelationGroup]:
        """Return groups of a specific correlation type."""
        return [g for g in self.groups if g.correlation_type == correlation_type]

    def get_strongest_groups(self, limit: int = 5) -> List[CorrelationGroup]:
        """Return top groups by correlation strength."""
        return sorted(self.groups, key=lambda g: g.strength, reverse=True)[:limit]


class AlertCorrelator:
    """
    Correlates alerts to identify relationships, patterns, and potential root causes.

    The correlator uses multiple strategies:
    - Entity-based: Alerts affecting the same entity (host, service, pod, etc.)
    - Time-based: Alerts occurring within the same time window
    - Pattern-based: Alerts with similar titles/labels
    - Root cause: Identifies likely root cause relationships
    - Cascading: Identifies potential cascading failure patterns

    Attributes:
        time_window_seconds: Time window (in seconds) for time-based correlation
        similarity_threshold: Minimum similarity score (0.0 to 1.0) for considering alerts related
    """

    CORRELATION_TYPES = ['entity', 'time', 'pattern', 'root_cause', 'cascading']

    def __init__(self, time_window_seconds: int = 300, similarity_threshold: float = 0.7):
        """
        Initialize the AlertCorrelator.

        Args:
            time_window_seconds: Time window in seconds for time-based correlation (default: 300s = 5min)
            similarity_threshold: Minimum similarity score for pattern correlation (default: 0.7)
        """
        self.time_window_seconds = time_window_seconds
        self.similarity_threshold = similarity_threshold
        self._fingerprint_cache: Dict[str, str] = {}
        logger.info(
            f"AlertCorrelator initialized: time_window={time_window_seconds}s, "
            f"similarity_threshold={similarity_threshold}"
        )

    def correlate(self, alerts: List[NormalizedAlert]) -> CorrelationResult:
        """
        Perform comprehensive correlation analysis on alerts.

        This is the main entry point for correlation. It applies multiple
        correlation strategies and combines the results.

        Args:
            alerts: List of normalized alerts to correlate

        Returns:
            CorrelationResult containing groups, related pairs, and insights
        """
        if not alerts:
            logger.warning("No alerts provided for correlation")
            return CorrelationResult(
                statistics={'total_alerts': 0, 'total_groups': 0},
                metadata={'total_alerts': 0}
            )

        logger.info(f"Starting correlation analysis for {len(alerts)} alerts")

        # Deduplicate alerts by fingerprint
        unique_alerts = self._deduplicate_alerts(alerts)
        logger.info(f"After deduplication: {len(unique_alerts)} unique alerts")

        # Apply different correlation strategies
        entity_groups = self.group_by_entity(unique_alerts)
        time_groups = self.group_by_time(unique_alerts)
        pattern_groups = self.group_by_pattern(unique_alerts)

        # Combine groups, removing duplicates while preserving highest strength
        merged_groups = self._merge_groups([entity_groups, time_groups, pattern_groups])

        # Identify advanced correlations (root cause, cascading)
        root_cause_groups, cascading_groups = self._identify_advanced_correlations(merged_groups)
        merged_groups.extend(root_cause_groups)
        merged_groups.extend(cascading_groups)

        # Find all related pairs
        related_pairs = self._find_all_related_pairs(unique_alerts)

        # Calculate statistics and insights
        statistics = self._generate_statistics(unique_alerts, merged_groups, related_pairs)
        insights = self._generate_insights(merged_groups, statistics)

        result = CorrelationResult(
            groups=merged_groups,
            related_pairs=related_pairs,
            statistics=statistics,
            insights=insights,
            metadata={
                'total_alerts': len(alerts),
                'unique_alerts': len(unique_alerts),
                'groups_found': len(merged_groups),
                'time_window_seconds': self.time_window_seconds,
                'similarity_threshold': self.similarity_threshold,
                'correlation_methods_used': ['entity', 'time', 'pattern', 'root_cause', 'cascading'],
                'analyzed_at': datetime.utcnow().isoformat(),
            }
        )

        logger.info(
            f"Correlation complete: {result.total_groups} groups, "
            f"{result.total_alerts_grouped} alerts grouped, "
            f"{result.ungrouped_alerts_count} ungrouped"
        )

        return result

    def find_related_alerts(self, alert: NormalizedAlert, alerts: List[NormalizedAlert]) -> List[NormalizedAlert]:
        """
        Find alerts related to a specific alert.

        Uses similarity calculation to find related alerts based on entity,
        pattern, and timing.

        Args:
            alert: The reference alert
            alerts: List of alerts to search through

        Returns:
            List of related alerts, sorted by similarity score (descending)
        """
        related_alerts = []

        for candidate in alerts:
            if candidate.fingerprint == alert.fingerprint:
                continue  # Skip same alert

            similarity = self.calculate_similarity(alert, candidate)
            if similarity >= self.similarity_threshold:
                related_alerts.append(candidate)

        # Sort by similarity (descending)
        related_alerts.sort(key=lambda a: self.calculate_similarity(alert, a), reverse=True)

        logger.debug(f"Found {len(related_alerts)} alerts related to {alert.fingerprint}")
        return related_alerts

    def group_by_entity(self, alerts: List[NormalizedAlert]) -> List[CorrelationGroup]:
        """
        Group alerts by entity (host, service, pod, etc.).

        Alerts are grouped if they share the same entity_type and entity_id.

        Args:
            alerts: List of alerts to group

        Returns:
            List of CorrelationGroup objects grouped by entity
        """
        entity_groups: Dict[Tuple[str, str], List[NormalizedAlert]] = {}

        for alert in alerts:
            key = (alert.entity_type or 'unknown', alert.entity_id or 'unknown')
            if key not in entity_groups:
                entity_groups[key] = []
            entity_groups[key].append(alert)

        groups = []
        for idx, ((entity_type, entity_id), entity_alerts) in enumerate(entity_groups.items()):
            if len(entity_alerts) > 1:
                common_attrs = {
                    'entity_type': entity_type,
                    'entity_id': entity_id,
                }

                # Generate insights
                severity_dist = self._get_severity_distribution(entity_alerts)
                insights = [
                    f"{len(entity_alerts)} alerts from {entity_type} '{entity_id}'",
                    f"Severity distribution: {severity_dist}"
                ]

                group = CorrelationGroup(
                    group_id=f"entity_{entity_type}_{entity_id}_{idx}",
                    alerts=entity_alerts,
                    correlation_type='entity',
                    strength=1.0,  # Entity correlation is always strong
                    common_attributes=common_attrs,
                    insights=insights
                )
                groups.append(group)

        logger.info(f"Grouped by entity: {len(groups)} groups")
        return groups

    def group_by_time(self, alerts: List[NormalizedAlert], time_window_seconds: Optional[int] = None) -> List[CorrelationGroup]:
        """
        Group alerts by time proximity.

        Groups alerts that occurred within the specified time window.

        Args:
            alerts: List of alerts to group
            time_window_seconds: Override default time window

        Returns:
            List of CorrelationGroup objects grouped by time
        """
        window = time_window_seconds or self.time_window_seconds
        time_window = timedelta(seconds=window)

        if not alerts:
            return []

        # Sort alerts by timestamp
        sorted_alerts = sorted([a for a in alerts if a.starts_at], key=lambda a: a.starts_at)

        groups = []
        current_group: List[NormalizedAlert] = []
        window_start: Optional[datetime] = None

        for alert in sorted_alerts:
            if window_start is None:
                window_start = alert.starts_at
                current_group = [alert]
            elif alert.starts_at - window_start <= time_window:
                current_group.append(alert)
            else:
                # Create group if multiple alerts
                if len(current_group) > 1:
                    groups.append(self._create_time_group(current_group, window_start))
                # Start new group
                window_start = alert.starts_at
                current_group = [alert]

        # Handle last group
        if len(current_group) > 1 and window_start is not None:
            groups.append(self._create_time_group(current_group, window_start))

        logger.info(f"Grouped by time ({window}s): {len(groups)} groups")
        return groups

    def group_by_pattern(self, alerts: List[NormalizedAlert]) -> List[CorrelationGroup]:
        """
        Group alerts by pattern similarity.

        Groups alerts with similar titles, labels, or descriptions.

        Args:
            alerts: List of alerts to group

        Returns:
            List of CorrelationGroup objects grouped by pattern
        """
        if len(alerts) < 2:
            return []

        groups = []
        used_alerts: Set[str] = set()

        for i, alert1 in enumerate(alerts):
            if alert1.fingerprint in used_alerts:
                continue

            similar_alerts = [alert1]
            for alert2 in alerts[i+1:]:
                if alert2.fingerprint in used_alerts:
                    continue

                similarity = self.calculate_similarity(alert1, alert2)
                if similarity >= self.similarity_threshold:
                    similar_alerts.append(alert2)

            # Create group if multiple alerts
            if len(similar_alerts) > 1:
                # Calculate average similarity
                similarities = [
                    self.calculate_similarity(similar_alerts[0], a)
                    for a in similar_alerts[1:]
                ]
                avg_similarity = sum(similarities) / len(similarities) if similarities else 1.0

                # Extract common patterns
                common_labels = self._find_common_labels(similar_alerts)
                common_keywords = self._extract_common_keywords(similar_alerts)

                common_attrs = {
                    'avg_similarity': avg_similarity,
                    'common_labels': common_labels,
                }

                insights = [
                    f"{len(similar_alerts)} alerts with similar pattern",
                    f"Average similarity: {avg_similarity:.2f}",
                    f"Common keywords: {common_keywords[:5]}"
                ]

                group = CorrelationGroup(
                    group_id=f"pattern_{alert1.fingerprint[:8]}_{len(similar_alerts)}",
                    alerts=similar_alerts,
                    correlation_type='pattern',
                    strength=avg_similarity,
                    common_attributes=common_attrs,
                    insights=insights
                )
                groups.append(group)

                # Mark alerts as used
                for alert in similar_alerts:
                    used_alerts.add(alert.fingerprint)

        logger.info(f"Grouped by pattern: {len(groups)} groups")
        return groups

    def calculate_similarity(self, alert1: NormalizedAlert, alert2: NormalizedAlert) -> float:
        """
        Calculate similarity score between two alerts.

        Similarity is based on multiple factors:
        - Entity match (same entity_type and entity_id)
        - Title similarity
        - Label overlap
        - Severity match

        Returns a score between 0.0 (no similarity) and 1.0 (identical).

        Args:
            alert1: First alert
            alert2: Second alert

        Returns:
            Similarity score between 0.0 and 1.0
        """
        scores = []

        # Entity similarity (30% weight)
        entity_score = 0.0
        if alert1.entity_type == alert2.entity_type and alert1.entity_id == alert2.entity_id:
            entity_score = 1.0
        elif alert1.entity_type == alert2.entity_type:
            entity_score = 0.5
        scores.append(entity_score * 0.3)

        # Title similarity (30% weight)
        title_score = self._text_similarity(alert1.title, alert2.title)
        scores.append(title_score * 0.3)

        # Label overlap (25% weight)
        label_score = self._label_overlap(alert1.labels, alert2.labels)
        scores.append(label_score * 0.25)

        # Severity match (15% weight)
        severity_score = 1.0 if alert1.severity == alert2.severity else 0.5
        scores.append(severity_score * 0.15)

        return round(sum(scores), 3)

    def _deduplicate_alerts(self, alerts: List[NormalizedAlert]) -> List[NormalizedAlert]:
        """
        Deduplicate alerts by fingerprint.

        Keeps the most recent alert when duplicates are found.

        Args:
            alerts: List of alerts to deduplicate

        Returns:
            List of deduplicated alerts
        """
        fingerprint_map: Dict[str, NormalizedAlert] = {}

        for alert in alerts:
            fp = alert.fingerprint or self._compute_fingerprint(alert)
            if fp not in fingerprint_map:
                fingerprint_map[fp] = alert
            else:
                # Keep the most recent alert
                existing = fingerprint_map[fp]
                if alert.starts_at and existing.starts_at and alert.starts_at > existing.starts_at:
                    fingerprint_map[fp] = alert

        return list(fingerprint_map.values())

    def _find_all_related_pairs(self, alerts: List[NormalizedAlert]) -> List[Tuple[NormalizedAlert, NormalizedAlert, float]]:
        """
        Find all pairs of related alerts with their similarity scores.

        Args:
            alerts: List of alerts to analyze

        Returns:
            List of tuples (alert1, alert2, similarity_score)
        """
        pairs = []
        n = len(alerts)

        for i in range(n):
            for j in range(i + 1, n):
                similarity = self.calculate_similarity(alerts[i], alerts[j])
                if similarity >= self.similarity_threshold:
                    pairs.append((alerts[i], alerts[j], similarity))

        # Sort by similarity (descending)
        pairs.sort(key=lambda x: x[2], reverse=True)
        return pairs

    def _merge_groups(self, group_lists: List[List[CorrelationGroup]]) -> List[CorrelationGroup]:
        """
        Merge multiple group lists, removing duplicates.

        Keeps groups with higher strength when there's overlap.

        Args:
            group_lists: List of group lists to merge

        Returns:
            Merged list of groups
        """
        seen_fingerprints: Set[str] = set()
        merged: List[CorrelationGroup] = []

        for groups in group_lists:
            for group in groups:
                # Create fingerprint from alert fingerprints in the group
                group_fingerprint = ''.join(sorted(a.fingerprint for a in group.alerts))

                if group_fingerprint not in seen_fingerprints:
                    seen_fingerprints.add(group_fingerprint)
                    merged.append(group)

        # Sort by strength (descending)
        merged.sort(key=lambda g: g.strength, reverse=True)
        return merged

    def _identify_advanced_correlations(self, groups: List[CorrelationGroup]) -> Tuple[List[CorrelationGroup], List[CorrelationGroup]]:
        """
        Identify advanced correlation patterns: root cause and cascading.

        Args:
            groups: Existing correlation groups

        Returns:
            Tuple of (root_cause_groups, cascading_groups)
        """
        root_cause_groups: List[CorrelationGroup] = []
        cascading_groups: List[CorrelationGroup] = []

        # Look for patterns suggesting root cause relationships
        for group in groups:
            if group.correlation_type == 'entity' and group.alert_count >= 3:
                if self._is_potential_root_cause(group):
                    root_cause_group = CorrelationGroup(
                        group_id=f"root_cause_{group.group_id}",
                        alerts=group.alerts,
                        correlation_type='root_cause',
                        strength=group.strength * 0.9,
                        common_attributes=group.common_attributes.copy(),
                        insights=[
                            f"Potential root cause identified on {group.common_attributes.get('entity_type', 'entity')}",
                            *group.insights
                        ]
                    )
                    root_cause_groups.append(root_cause_group)

        # Look for cascading patterns
        if len(groups) >= 2:
            entity_groups = [g for g in groups if g.correlation_type == 'entity']
            if len(entity_groups) >= 2:
                cascading = self._detect_cascading(entity_groups)
                if cascading:
                    cascading_groups.extend(cascading)

        return root_cause_groups, cascading_groups

    def _is_potential_root_cause(self, group: CorrelationGroup) -> bool:
        """
        Check if a group represents a potential root cause.

        Args:
            group: CorrelationGroup to analyze

        Returns:
            True if this appears to be a root cause group
        """
        severity_dist = group.severity_summary
        critical_count = severity_dist.get('critical', 0)

        # Must have critical alerts
        if critical_count == 0:
            return False

        # Must have alerts from different sources
        sources = {alert.source for alert in group.alerts}
        if len(sources) < 2:
            return False

        # Must have variety of alert patterns
        titles = [alert.title for alert in group.alerts]
        unique_titles = set(titles)
        if len(unique_titles) < 2:
            return False

        return True

    def _detect_cascading(self, entity_groups: List[CorrelationGroup]) -> List[CorrelationGroup]:
        """
        Detect cascading failure patterns across entities.

        Args:
            entity_groups: List of entity-based correlation groups

        Returns:
            List of cascading correlation groups
        """
        cascading_groups = []

        for i, group1 in enumerate(entity_groups):
            for group2 in entity_groups[i+1:]:
                time_diff = self._get_group_time_diff(group1, group2)
                if time_diff and time_diff <= timedelta(seconds=self.time_window_seconds):
                    combined_alerts = group1.alerts + group2.alerts

                    if len(combined_alerts) > len(group1.alerts) and len(combined_alerts) > len(group2.alerts):
                        insights = [
                            f"Cascading pattern detected: {group1.alert_count} alerts from {group1.common_attributes.get('entity_id', 'entity1')} "
                            f"followed by {group2.alert_count} alerts from {group2.common_attributes.get('entity_id', 'entity2')}",
                            f"Time difference: {time_diff.total_seconds():.0f}s"
                        ]

                        cascading_group = CorrelationGroup(
                            group_id=f"cascading_{group1.group_id}_{group2.group_id}",
                            alerts=combined_alerts,
                            correlation_type='cascading',
                            strength=0.7,
                            common_attributes={
                                'entities': [
                                    group1.common_attributes.get('entity_id'),
                                    group2.common_attributes.get('entity_id')
                                ],
                                'time_gap_seconds': time_diff.total_seconds()
                            },
                            insights=insights
                        )
                        cascading_groups.append(cascading_group)

        return cascading_groups

    def _create_time_group(self, alerts: List[NormalizedAlert], window_start: datetime) -> CorrelationGroup:
        """
        Create a time-based correlation group.

        Args:
            alerts: Alerts in the time window
            window_start: Start time of the window

        Returns:
            CorrelationGroup for time-based correlation
        """
        time_span = max((a.starts_at for a in alerts if a.starts_at)) - window_start

        common_attrs = self._find_common_attributes(alerts)
        common_attrs['time_window_start'] = window_start.isoformat()
        common_attrs['time_window_seconds'] = time_span.total_seconds()

        insights = [
            f"{len(alerts)} alerts occurred within {time_span.total_seconds():.0f}s",
            f"Severity distribution: {self._get_severity_distribution(alerts)}"
        ]

        # Calculate strength based on alert density
        density = len(alerts) / max(time_span.total_seconds(), 1)
        strength = min(1.0, density * 60)

        group_id = hashlib.md5(f"{window_start.isoformat()}_{len(alerts)}".encode()).hexdigest()[:16]

        return CorrelationGroup(
            group_id=f"time_{group_id}",
            alerts=alerts,
            correlation_type='time',
            strength=round(strength, 2),
            common_attributes=common_attrs,
            insights=insights
        )

    def _find_common_attributes(self, alerts: List[NormalizedAlert]) -> Dict[str, Any]:
        """
        Find common attributes among alerts.

        Args:
            alerts: List of alerts to analyze

        Returns:
            Dictionary of common attributes
        """
        if not alerts:
            return {}

        common = {
            'severity': None,
            'status': None,
            'source': None
        }

        # Find common values
        severity_values = {alert.severity for alert in alerts if alert.severity}
        if len(severity_values) == 1:
            common['severity'] = severity_values.pop()

        status_values = {alert.status for alert in alerts if alert.status}
        if len(status_values) == 1:
            common['status'] = status_values.pop()

        source_values = {alert.source for alert in alerts if alert.source}
        if len(source_values) == 1:
            common['source'] = source_values.pop()

        # Find common labels
        all_labels = [alert.labels for alert in alerts]
        if all_labels:
            common_labels_keys = set(all_labels[0].keys())
            for labels in all_labels[1:]:
                common_labels_keys &= set(labels.keys())
            common['common_label_keys'] = list(common_labels_keys)

        return common

    def _get_severity_distribution(self, alerts: List[NormalizedAlert]) -> Dict[str, int]:
        """
        Get distribution of alerts by severity.

        Args:
            alerts: List of alerts to analyze

        Returns:
            Dictionary mapping severity to count
        """
        distribution: Dict[str, int] = {}
        for alert in alerts:
            severity = alert.severity or 'unknown'
            distribution[severity] = distribution.get(severity, 0) + 1
        return distribution

    def _extract_common_keywords(self, alerts: List[NormalizedAlert]) -> List[str]:
        """
        Extract common keywords from alert titles and descriptions.

        Args:
            alerts: List of alerts to analyze

        Returns:
            List of common keywords
        """
        # Extract words from titles and descriptions
        all_words: List[str] = []
        for alert in alerts:
            text = f"{alert.title} {alert.description}".lower()
            # Extract alphanumeric words (ignore short words < 3 chars)
            words = [w for w in re.findall(r'\b\w+\b', text) if len(w) >= 3]
            all_words.extend(words)

        # Count word frequency
        word_counts: Dict[str, int] = {}
        for word in all_words:
            word_counts[word] = word_counts.get(word, 0) + 1

        # Find words that appear in most alerts
        threshold = len(alerts) * 0.5  # Appear in at least 50% of alerts
        common_keywords = [word for word, count in word_counts.items() if count >= threshold]

        # Sort by frequency and return top 10
        common_keywords.sort(key=lambda w: word_counts[w], reverse=True)
        return common_keywords[:10]

    def _find_common_labels(self, alerts: List[NormalizedAlert]) -> Dict[str, str]:
        """
        Find labels common to all alerts in a group.

        Args:
            alerts: List of alerts

        Returns:
            Dictionary of common labels
        """
        if not alerts:
            return {}

        common = dict(alerts[0].labels)
        for alert in alerts[1:]:
            # Keep only labels that exist in all alerts
            common = {k: v for k, v in common.items() if k in alert.labels}

        return common

    def _text_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate text similarity using Jaccard similarity on word sets.

        Args:
            text1: First text string
            text2: Second text string

        Returns:
            Similarity score between 0.0 and 1.0
        """
        if not text1 or not text2:
            return 0.0

        # Normalize and tokenize
        words1 = set(re.findall(r'\b\w+\b', text1.lower()))
        words2 = set(re.findall(r'\b\w+\b', text2.lower()))

        if not words1 or not words2:
            return 0.0

        # Jaccard similarity: intersection / union
        intersection = words1 & words2
        union = words1 | words2

        return len(intersection) / len(union) if union else 0.0

    def _label_overlap(self, labels1: Dict[str, str], labels2: Dict[str, str]) -> float:
        """
        Calculate label overlap ratio.

        Args:
            labels1: First label dictionary
            labels2: Second label dictionary

        Returns:
            Overlap score between 0.0 and 1.0
        """
        if not labels1 or not labels2:
            return 0.0

        keys1 = set(labels1.keys())
        keys2 = set(labels2.keys())

        if not keys1 or not keys2:
            return 0.0

        # Intersection / union for keys
        key_intersection = keys1 & keys2
        key_union = keys1 | keys2
        key_score = len(key_intersection) / len(key_union) if key_union else 0.0

        # Check value overlap for common keys
        value_matches = sum(
            1 for key in key_intersection
            if labels1.get(key) == labels2.get(key)
        )

        # Combine key and value overlap
        value_score = value_matches / len(key_intersection) if key_intersection else 0.0
        return (key_score + value_score) / 2

    def _get_group_time_diff(self, group1: CorrelationGroup, group2: CorrelationGroup) -> Optional[timedelta]:
        """
        Get time difference between two groups.

        Args:
            group1: First correlation group
            group2: Second correlation group

        Returns:
            Time difference or None if cannot be calculated
        """
        group1_times = [a.starts_at for a in group1.alerts if a.starts_at]
        group2_times = [a.starts_at for a in group2.alerts if a.starts_at]

        group1_earliest = min(group1_times) if group1_times else None
        group2_earliest = min(group2_times) if group2_times else None

        if group1_earliest and group2_earliest:
            return abs(group1_earliest - group2_earliest)
        return None

    def _generate_statistics(
        self,
        alerts: List[NormalizedAlert],
        groups: List[CorrelationGroup],
        pairs: List[Tuple[NormalizedAlert, NormalizedAlert, float]]
    ) -> Dict[str, Any]:
        """
        Generate correlation statistics.

        Args:
            alerts: All alerts analyzed
            groups: Correlation groups found
            pairs: Related alert pairs found

        Returns:
            Dictionary of statistics
        """
        stats = {
            'total_alerts': len(alerts),
            'total_groups': len(groups),
            'total_related_pairs': len(pairs),
            'alerts_grouped': sum(g.alert_count for g in groups),
            'alerts_not_grouped': len(alerts) - sum(g.alert_count for g in groups),
            'groups_by_type': {},
            'avg_similarity_score': 0.0
        }

        # Count groups by type
        for correlation_type in self.CORRELATION_TYPES:
            type_groups = [g for g in groups if g.correlation_type == correlation_type]
            stats['groups_by_type'][correlation_type] = len(type_groups)

        # Average similarity score
        if pairs:
            stats['avg_similarity_score'] = sum(p[2] for p in pairs) / len(pairs)

        # Severity distribution
        severity_dist: Dict[str, int] = {}
        for alert in alerts:
            severity = alert.severity or 'unknown'
            severity_dist[severity] = severity_dist.get(severity, 0) + 1
        stats['severity_distribution'] = severity_dist

        return stats

    def _generate_insights(self, groups: List[CorrelationGroup], stats: Dict[str, Any]) -> List[str]:
        """
        Generate high-level insights from correlation results.

        Args:
            groups: Correlation groups found
            stats: Correlation statistics

        Returns:
            List of insights
        """
        insights = []

        # Overall correlation coverage
        if stats.get('total_alerts', 0) > 0:
            coverage = (stats['alerts_grouped'] / stats['total_alerts'] * 100)
            insights.append(
                f"{coverage:.1f}% of alerts ({stats['alerts_grouped']}/{stats['total_alerts']}) "
                f"organized into {stats['total_groups']} correlation groups"
            )

        # Dominant correlation type
        correlation_types = stats.get('groups_by_type', {})
        if correlation_types:
            dominant_type = max(correlation_types, key=lambda k: correlation_types[k])
            insights.append(
                f"Primary correlation type: '{dominant_type}' ({correlation_types[dominant_type]} groups)"
            )

        # Strongest groups
        if groups:
            strongest = max(groups, key=lambda g: g.strength)
            insights.append(
                f"Strongest correlation: {strongest.correlation_type} with strength {strongest.strength:.2f}"
            )

        # Root cause indicators
        root_cause_groups = [g for g in groups if g.correlation_type == 'root_cause']
        if root_cause_groups:
            insights.append(f"Found {len(root_cause_groups)} potential root cause groups requiring investigation")

        # Cascading indicators
        cascading_groups = [g for g in groups if g.correlation_type == 'cascading']
        if cascading_groups:
            insights.append(f"Detected {len(cascading_groups)} possible cascading failure patterns")

        return insights

    def _compute_fingerprint(self, alert: NormalizedAlert) -> str:
        """
        Compute fingerprint for an alert if not already set.

        Args:
            alert: Alert to compute fingerprint for

        Returns:
            Fingerprint string
        """
        if alert.fingerprint in self._fingerprint_cache:
            return self._fingerprint_cache[alert.fingerprint]

        # Use the alert's own fingerprint generation
        fp = alert.generate_fingerprint()
        self._fingerprint_cache[fp] = fp
        return fp
