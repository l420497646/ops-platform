"""
AI Ops Platform - 告警标准化器
AI Ops Platform - Alert Normalizer

功能描述 / Function Description:
- 多源告警格式转换 / Multi-source Alert Format Conversion
- Prometheus格式转换 / Prometheus Format Transformation
- Grafana格式转换 / Grafana Format Transformation
- 华为云格式转换 / Huawei Cloud Format Transformation
- 告警去重处理 / Alert Deduplication
- 通用告警模式定义 / Common Alert Schema Definition

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

import json
import logging
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple

from .schema import (
    NormalizedAlert,
    AlertSeverity,
    AlertStatus,
    AlertSource,
)

logger = logging.getLogger(__name__)


class BaseTransformer:
    """Base class for alert transformers."""

    def transform(self, alert_data: Dict[str, Any]) -> NormalizedAlert:
        """Transform alert data to NormalizedAlert."""
        raise NotImplementedError

    def can_transform(self, alert_data: Dict[str, Any]) -> bool:
        """Check if transformer can handle this alert."""
        raise NotImplementedError


class PrometheusTransformer(BaseTransformer):
    """Transformer for Prometheus Alertmanager alerts."""

    SEVERITY_MAP = {
        'critical': 'critical',
        'high': 'critical',
        'warning': 'warning',
        'low': 'info',
        'info': 'info',
        'none': 'unknown',
    }

    STATUS_MAP = {
        'firing': 'firing',
        'resolved': 'resolved',
        'pending': 'pending',
    }

    def can_transform(self, alert_data: Dict[str, Any]) -> bool:
        """Check if data is Prometheus format."""
        return (
            'labels' in alert_data and
            'annotations' in alert_data and
            'startsAt' in alert_data
        )

    def transform(self, alert_data: Dict[str, Any]) -> NormalizedAlert:
        """Transform Prometheus alert to NormalizedAlert."""
        labels = alert_data.get('labels', {})
        annotations = alert_data.get('annotations', {})
        
        fingerprint = alert_data.get('fingerprint', '')
        if not fingerprint:
            fingerprint = self._generate_fingerprint(labels, annotations)

        starts_at = self._parse_datetime(alert_data.get('startsAt'))
        ends_at = self._parse_datetime(alert_data.get('endsAt'))

        entity_type, entity_id = self._extract_entity(labels)

        return NormalizedAlert(
            id=str(uuid.uuid4()),
            fingerprint=fingerprint,
            source=AlertSource.PROMETHEUS.value,
            source_id=fingerprint,
            title=annotations.get('summary', labels.get('alertname', 'Unknown')),
            description=annotations.get('description', ''),
            severity=self._map_severity(labels.get('severity', 'unknown')),
            status=self._map_status(alert_data.get('status', 'firing')),
            entity_type=entity_type,
            entity_id=entity_id,
            starts_at=starts_at,
            ends_at=ends_at,
            labels=dict(labels),
            annotations=dict(annotations),
            raw_data=alert_data,
        )

    def transform_webhook(self, payload: Dict[str, Any]) -> NormalizedAlert:
        """Transform Prometheus webhook payload."""
        alerts = payload.get('alerts', [{}])
        alert = alerts[0] if alerts else {}
        
        common_labels = payload.get('commonLabels', {})
        common_annotations = payload.get('commonAnnotations', {})

        labels = {**common_labels, **alert.get('labels', {})}
        annotations = {**common_annotations, **alert.get('annotations', {})}

        fingerprint = alert.get('fingerprint', '')
        if not fingerprint:
            fingerprint = self._generate_fingerprint(labels, annotations)

        starts_at = self._parse_datetime(alert.get('startsAt'))
        ends_at = self._parse_datetime(alert.get('endsAt'))

        entity_type, entity_id = self._extract_entity(labels)
        status = payload.get('status', 'firing')

        return NormalizedAlert(
            id=str(uuid.uuid4()),
            fingerprint=fingerprint,
            source=AlertSource.PROMETHEUS.value,
            source_id=fingerprint,
            title=annotations.get('summary', labels.get('alertname', 'Unknown')),
            description=annotations.get('description', ''),
            severity=self._map_severity(labels.get('severity', 'unknown')),
            status=self._map_status(status),
            entity_type=entity_type,
            entity_id=entity_id,
            starts_at=starts_at,
            ends_at=ends_at,
            labels=dict(labels),
            annotations=dict(annotations),
            raw_data=payload,
        )

    def _generate_fingerprint(self, labels: Dict[str, str], annotations: Dict[str, str]) -> str:
        """Generate fingerprint from labels and annotations."""
        import hashlib
        content = str(sorted(labels.items())) + str(sorted(annotations.items()))
        return hashlib.sha1(content.encode()).hexdigest()[:16]

    def _map_severity(self, severity: str) -> str:
        """Map Prometheus severity to standardized severity."""
        return self.SEVERITY_MAP.get(severity.lower(), 'unknown')

    def _map_status(self, status: str) -> str:
        """Map Prometheus status to standardized status."""
        return self.STATUS_MAP.get(status.lower(), 'firing')

    def _parse_datetime(self, dt_str: Optional[str]) -> datetime:
        """Parse ISO datetime string."""
        if not dt_str:
            return datetime.utcnow()
        try:
            if dt_str.endswith('Z'):
                dt_str = dt_str[:-1] + '+00:00'
            return datetime.fromisoformat(dt_str.replace('+00:00', ''))
        except (ValueError, AttributeError):
            return datetime.utcnow()

    def _extract_entity(self, labels: Dict[str, str]) -> Tuple[str, str]:
        """Extract entity type and ID from labels."""
        for key in ['instance', 'host', 'node', 'pod', 'container']:
            if key in labels:
                return key, labels[key]
        if 'pod' in labels:
            return 'pod', labels.get('pod', '')
        if 'namespace' in labels:
            return 'namespace', labels.get('namespace', '')
        return '', ''


class GrafanaTransformer(BaseTransformer):
    """Transformer for Grafana alerts."""

    SEVERITY_MAP = {
        'critical': 'critical',
        'high': 'critical',
        'warning': 'warning',
        'low': 'info',
        'info': 'info',
    }

    STATUS_MAP = {
        'alerting': 'firing',
        'pending': 'pending',
        'ok': 'resolved',
        'no_data': 'unknown',
        'error': 'unknown',
    }

    def can_transform(self, alert_data: Dict[str, Any]) -> bool:
        """Check if data is Grafana format."""
        return 'state' in alert_data or 'dashboardUid' in alert_data

    def transform(self, alert_data: Dict[str, Any]) -> NormalizedAlert:
        """Transform Grafana alert to NormalizedAlert."""
        labels = alert_data.get('labels', {})
        annotations = alert_data.get('annotations', {})

        fingerprint = alert_data.get('id', '')
        if not fingerprint:
            fingerprint = self._generate_fingerprint(labels, annotations)

        state = alert_data.get('state', 'unknown')
        status = self._map_status(state)

        starts_at = self._parse_datetime(alert_data.get('activeAt'))
        ends_at = None
        if status == AlertStatus.RESOLVED.value:
            ends_at = datetime.utcnow()

        dashboard_uid = labels.get('dashboardUid', '')
        if dashboard_uid:
            annotations['dashboard_url'] = '/d/{}/'.format(dashboard_uid)

        entity_type, entity_id = self._extract_entity(labels)

        return NormalizedAlert(
            id=str(uuid.uuid4()),
            fingerprint=fingerprint,
            source=AlertSource.GRAFANA.value,
            source_id=str(alert_data.get('id', '')),
            title=annotations.get('summary', labels.get('alertname', 'Grafana Alert')),
            description=annotations.get('description', ''),
            severity=self._map_severity(labels.get('severity', 'warning')),
            status=status,
            entity_type=entity_type,
            entity_id=entity_id,
            starts_at=starts_at,
            ends_at=ends_at,
            labels=dict(labels),
            annotations=dict(annotations),
            raw_data=alert_data,
        )

    def _generate_fingerprint(self, labels: Dict[str, str], annotations: Dict[str, str]) -> str:
        """Generate fingerprint."""
        import hashlib
        content = str(sorted(labels.items())) + str(sorted(annotations.items()))
        return hashlib.sha1(content.encode()).hexdigest()[:16]

    def _map_severity(self, severity: str) -> str:
        """Map Grafana severity."""
        return self.SEVERITY_MAP.get(severity.lower(), 'warning')

    def _map_status(self, state: str) -> str:
        """Map Grafana state."""
        return self.STATUS_MAP.get(state.lower(), 'firing')

    def _parse_datetime(self, dt_str: Optional[str]) -> datetime:
        """Parse datetime."""
        if not dt_str:
            return datetime.utcnow()
        try:
            return datetime.fromisoformat(dt_str.replace('Z', '+00:00').split('+')[0])
        except (ValueError, AttributeError):
            return datetime.utcnow()

    def _extract_entity(self, labels: Dict[str, str]) -> Tuple[str, str]:
        """Extract entity from labels."""
        for key in ['instance', 'host', 'container']:
            if key in labels:
                return key, labels[key]
        return '', ''


class HuaweiTransformer(BaseTransformer):
    """Transformer for Huawei Cloud CES alerts."""

    SEVERITY_MAP = {
        1: 'critical',
        2: 'warning',
        3: 'info',
        4: 'unknown',
    }

    STATUS_MAP = {
        'ALARM': 'firing',
        'OK': 'resolved',
        'NO_DATA': 'unknown',
        'UNKNOWN': 'unknown',
    }

    def can_transform(self, alert_data: Dict[str, Any]) -> bool:
        """Check if data is Huawei Cloud format."""
        return (
            'name' in alert_data and
            ('namespace' in alert_data or 'metric' in alert_data)
        )

    def transform(self, alert_data: Dict[str, Any]) -> NormalizedAlert:
        """Transform Huawei Cloud alarm to NormalizedAlert."""
        alarm_name = alert_data.get('name', 'Unknown')
        namespace = alert_data.get('namespace', '')
        
        labels = {
            'alarm_name': alarm_name,
            'namespace': namespace,
            'resource_type': alert_data.get('resource_type', ''),
            'resource_id': alert_data.get('resource_id', ''),
        }

        annotations = {
            'alarm_id': alert_data.get('id', ''),
            'metric': alert_data.get('metric', ''),
        }

        fingerprint = self._generate_fingerprint(labels)
        severity = self._map_severity(alert_data.get('severity', 4))
        status = self._map_status(alert_data.get('status', 'UNKNOWN'))

        starts_at = self._parse_timestamp(alert_data.get('timestamp', 0))
        ends_at = None
        if status == 'resolved':
            ends_at = datetime.utcnow()

        return NormalizedAlert(
            id=str(uuid.uuid4()),
            fingerprint=fingerprint,
            source=AlertSource.HUAWEI_CLOUD.value,
            source_id=alert_data.get('id', ''),
            title=alarm_name,
            description=annotations.get('message', ''),
            severity=severity,
            status=status,
            entity_type=labels.get('resource_type', ''),
            entity_id=labels.get('resource_id', ''),
            starts_at=starts_at,
            ends_at=ends_at,
            labels=dict(labels),
            annotations=dict(annotations),
            raw_data=alert_data,
        )

    def _generate_fingerprint(self, labels: Dict[str, str]) -> str:
        """Generate fingerprint."""
        import hashlib
        content = str(sorted(labels.items()))
        return hashlib.sha1(content.encode()).hexdigest()[:16]

    def _map_severity(self, severity: Any) -> str:
        """Map Huawei severity."""
        if isinstance(severity, int):
            return self.SEVERITY_MAP.get(severity, 'unknown')
        return 'unknown'

    def _map_status(self, status: str) -> str:
        """Map Huawei status."""
        return self.STATUS_MAP.get(status.upper(), 'unknown')

    def _parse_timestamp(self, timestamp: Any) -> datetime:
        """Parse timestamp."""
        if isinstance(timestamp, (int, float)):
            return datetime.utcfromtimestamp(timestamp / 1000)
        return datetime.utcnow()


class GenericTransformer(BaseTransformer):
    """Transformer for generic JSON alerts."""

    SEVERITY_MAP = {
        'critical': 'critical',
        'warning': 'warning',
        'info': 'info',
        'unknown': 'unknown',
    }

    STATUS_MAP = {
        'firing': 'firing',
        'pending': 'pending',
        'resolved': 'resolved',
        'acknowledged': 'acknowledged',
        'unknown': 'unknown',
    }

    def can_transform(self, alert_data: Dict[str, Any]) -> bool:
        """Check if data is generic format."""
        return True  # Generic transformer can handle any data

    def transform(self, alert_data: Dict[str, Any]) -> NormalizedAlert:
        """Transform generic alert to NormalizedAlert."""
        labels = alert_data.get('labels', {})
        annotations = alert_data.get('annotations', {})

        # Generate fingerprint from all data
        fingerprint = self._generate_fingerprint(alert_data)

        severity = self._map_severity(alert_data.get('severity', 'unknown'))
        status = self._map_status(alert_data.get('status', 'firing'))

        starts_at = self._parse_datetime(alert_data.get('starts_at'))
        ends_at = self._parse_datetime(alert_data.get('ends_at'))

        return NormalizedAlert(
            id=str(uuid.uuid4()),
            fingerprint=fingerprint,
            source='generic',
            source_id=alert_data.get('source_id', fingerprint),
            title=alert_data.get('title', 'Generic Alert'),
            description=alert_data.get('description', ''),
            severity=severity,
            status=status,
            entity_type=alert_data.get('entity_type', ''),
            entity_id=alert_data.get('entity_id', ''),
            starts_at=starts_at,
            ends_at=ends_at,
            labels=dict(labels),
            annotations=dict(annotations),
            raw_data=alert_data,
        )

    def _generate_fingerprint(self, alert_data: Dict[str, Any]) -> str:
        """Generate fingerprint from alert data."""
        import hashlib
        content = json.dumps(alert_data, sort_keys=True)
        return hashlib.sha1(content.encode()).hexdigest()[:16]

    def _map_severity(self, severity: str) -> str:
        """Map generic severity."""
        return self.SEVERITY_MAP.get(severity.lower(), 'unknown')

    def _map_status(self, status: str) -> str:
        """Map generic status."""
        return self.STATUS_MAP.get(status.lower(), 'firing')

    def _parse_datetime(self, dt_str: Optional[str]) -> datetime:
        """Parse datetime."""
        if not dt_str:
            return datetime.utcnow()
        try:
            if dt_str.endswith('Z'):
                dt_str = dt_str[:-1] + '+00:00'
            return datetime.fromisoformat(dt_str.replace('+00:00', ''))
        except (ValueError, AttributeError):
            return datetime.utcnow()


class AlertNormalizer:
    """Main normalizer that coordinates transformers."""

    def __init__(self):
        self.transformers = [
            PrometheusTransformer(),
            GrafanaTransformer(),
            HuaweiTransformer(),
            GenericTransformer(),
        ]

    def normalize(self, alert_data: Dict[str, Any], source: Optional[str] = None) -> Optional[NormalizedAlert]:
        """Normalize alert data to Common Alert Schema."""
        # Try to determine source from data or parameter
        if source:
            transformer = self._get_transformer_by_source(source)
            if transformer:
                return transformer.transform(alert_data)

        # Auto-detect transformer
        for transformer in self.transformers:
            if transformer.can_transform(alert_data):
                try:
                    return transformer.transform(alert_data)
                except Exception as e:
                    logger.error('Failed to transform alert: {}'.format(e))
                    return None

        logger.warning('No transformer found for alert data')
        return None

    def normalize_webhook(
        self,
        payload: Dict[str, Any],
        source: str
    ) -> Optional[NormalizedAlert]:
        """Normalize webhook payload."""
        if source == 'prometheus':
            transformer = PrometheusTransformer()
            return transformer.transform_webhook(payload)
        
        return self.normalize(payload, source)

    def normalize_batch(
        self,
        alerts: List[Dict[str, Any]],
        source: Optional[str] = None
    ) -> List[NormalizedAlert]:
        """Normalize a batch of alerts."""
        return [
            alert for alert in [
                self.normalize(a, source) for a in alerts
            ] if alert is not None
        ]

    def _get_transformer_by_source(self, source: str) -> Optional[BaseTransformer]:
        """Get transformer by source name."""
        source_map = {
            'prometheus': PrometheusTransformer,
            'grafana': GrafanaTransformer,
            'huawei_cloud': HuaweiTransformer,
            'generic': GenericTransformer,
        }
        transformer_class = source_map.get(source.lower())
        return transformer_class() if transformer_class else None


class Deduplicator:
    """Alert deduplication service."""

    def __init__(self, time_window_seconds: int = 300):
        self.time_window_seconds = time_window_seconds
        self._seen_fingerprints: Dict[str, datetime] = {}

    def is_duplicate(self, alert: NormalizedAlert) -> bool:
        """Check if alert is a duplicate."""
        fingerprint = alert.fingerprint
        
        if fingerprint in self._seen_fingerprints:
            last_seen = self._seen_fingerprints[fingerprint]
            elapsed = (datetime.utcnow() - last_seen).total_seconds()
            if elapsed < self.time_window_seconds:
                return True
        
        self._seen_fingerprints[fingerprint] = datetime.utcnow()
        return False

    def deduplicate(self, alerts: List[NormalizedAlert]) -> List[NormalizedAlert]:
        """Remove duplicate alerts."""
        unique_alerts = []
        for alert in alerts:
            if not self.is_duplicate(alert):
                unique_alerts.append(alert)
        return unique_alerts

    def cleanup_old_entries(self, max_age_seconds: int = 3600):
        """Remove old fingerprint entries."""
        cutoff = datetime.utcnow()
        self._seen_fingerprints = {
            fp: ts for fp, ts in self._seen_fingerprints.items()
            if (cutoff - ts).total_seconds() < max_age_seconds
        }
