"""
AI Ops Platform - Prometheus告警客户端
AI Ops Platform - Prometheus Alert Client

功能描述 / Function Description:
- Prometheus Alertmanager API v2 / Prometheus Alertmanager API v2
- 告警数据获取 / Alert Data Fetching
- 告警状态转换 / Alert Status Mapping
- 严重级别映射 / Severity Level Mapping
- 认证支持 / Authentication Support

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""



import hashlib
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

import requests

from .base import AlertPayload, BaseAlertClient, ClientConfig

logger = logging.getLogger(__name__)


class PrometheusClient(BaseAlertClient):
    """Client for Prometheus Alertmanager API v2."""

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

    def __init__(
        self,
        base_url: str,
        username: Optional[str] = None,
        password: Optional[str] = None,
        **kwargs
    ):
        config = ClientConfig(
            base_url=base_url.rstrip('/'),
            **kwargs
        )
        super().__init__(config)

        self.auth = None
        if username and password:
            self.auth = (username, password)

    def _get_headers(self) -> Dict[str, str]:
        """Get request headers."""
        return {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        }

    def fetch_alerts(self, active: bool = True) -> List[AlertPayload]:
        """
        Fetch alerts from Alertmanager.

        Args:
            active: If True, return only active (firing) alerts.

        Returns:
            List of AlertPayload objects.
        """
        endpoint = f"{self.config.base_url}/api/v2/alerts"
        params = {'active': str(active).lower()}

        response = self._request(
            "GET",
            endpoint,
            params=params,
            headers=self._get_headers(),
            auth=self.auth
        )

        if response is None:
            logger.error("Failed to fetch alerts from Prometheus")
            return []

        try:
            alerts_data = response.json()
            return [self._parse_alert(alert) for alert in alerts_data]
        except Exception as e:
            logger.error(f"Failed to parse alerts: {e}")
            return []

    def fetch_alert_groups(self) -> List[Dict[str, Any]]:
        """Fetch alert groups from Alertmanager."""
        endpoint = f"{self.config.base_url}/api/v2/alerts/groups"

        response = self._request(
            "GET",
            endpoint,
            headers=self._get_headers(),
            auth=self.auth
        )

        if response is None:
            logger.error("Failed to fetch alert groups from Prometheus")
            return []

        try:
            return response.json()
        except Exception as e:
            logger.error(f"Failed to parse alert groups: {e}")
            return []

    def _parse_alert(self, alert: Dict[str, Any]) -> AlertPayload:
        """Parse Alertmanager alert to AlertPayload."""
        labels = alert.get('labels', {})
        annotations = alert.get('annotations', {})

        # Generate fingerprint if not present
        fingerprint = alert.get('fingerprint', '')
        if not fingerprint:
            fingerprint = self._generate_fingerprint(labels, annotations)

        # Parse timestamps
        starts_at = self._parse_datetime(alert.get('startsAt'))
        ends_at = self._parse_datetime(alert.get('endsAt'))

        return AlertPayload(
            source='prometheus',
            external_id=alert.get('fingerprint', ''),
            fingerprint=fingerprint,
            title=annotations.get('summary', labels.get('alertname', 'Unknown')),
            description=annotations.get('description', ''),
            severity=self._map_severity(labels.get('severity', 'unknown')),
            status=self._map_status(alert.get('status', 'firing')),
            starts_at=starts_at,
            ends_at=ends_at,
            labels=labels,
            annotations=annotations,
            raw_data=alert
        )

    def parse_webhook(self, payload: Dict[str, Any]) -> AlertPayload:
        """Parse Alertmanager webhook payload."""
        version = payload.get('version', 'v2')

        if version.startswith('v2'):
            alert = payload.get('alerts', [{}])[0]
            status = payload.get('status', 'firing')
            group_labels = payload.get('groupLabels', {})
            common_labels = payload.get('commonLabels', {})
            common_annotations = payload.get('commonAnnotations', {})

            labels = {**common_labels, **alert.get('labels', {})}
            annotations = {**common_annotations, **alert.get('annotations', {})}

            fingerprint = alert.get('fingerprint', '')
            if not fingerprint:
                fingerprint = self._generate_fingerprint(labels, annotations)

            starts_at = self._parse_datetime(alert.get('startsAt'))
            ends_at = self._parse_datetime(alert.get('endsAt'))

            return AlertPayload(
                source='prometheus',
                external_id=fingerprint,
                fingerprint=fingerprint,
                title=annotations.get('summary', labels.get('alertname', 'Unknown')),
                description=annotations.get('description', ''),
                severity=self._map_severity(labels.get('severity', 'unknown')),
                status=status,
                starts_at=starts_at,
                ends_at=ends_at,
                labels=labels,
                annotations=annotations,
                raw_data=payload
            )

        raise ValueError(f"Unsupported Alertmanager webhook version: {version}")

    def _generate_fingerprint(
        self,
        labels: Dict[str, str],
        annotations: Dict[str, str]
    ) -> str:
        """Generate fingerprint from labels and annotations."""
        content = str(sorted(labels.items())) + str(sorted(annotations.items()))
        return hashlib.sha1(content.encode()).hexdigest()[:16]

    def _map_severity(self, severity: str) -> str:
        """Map Alertmanager severity to standardized severity."""
        return self.SEVERITY_MAP.get(severity.lower(), 'unknown')

    def _map_status(self, status: str) -> str:
        """Map Alertmanager status to standardized status."""
        return self.STATUS_MAP.get(status.lower(), 'firing')

    def _parse_datetime(self, dt_str: Optional[str]) -> datetime:
        """Parse ISO datetime string."""
        if not dt_str:
            return datetime.utcnow()

        try:
            # Handle various ISO formats
            if dt_str.endswith('Z'):
                dt_str = dt_str[:-1] + '+00:00'
            return datetime.fromisoformat(dt_str.replace('+00:00', ''))
        except (ValueError, AttributeError):
            return datetime.utcnow()

    def silence_alert(self, fingerprint: str, comment: str) -> Optional[str]:
        """Create a silence for an alert."""
        endpoint = f"{self.config.base_url}/api/v2/silences"

        data = {
            "matchers": [
                {"name": "alertname", "value": ".*", "isRegex": True}
            ],
            "startsAt": datetime.utcnow().isoformat(),
            "endsAt": (datetime.utcnow() + timedelta(hours=1)).isoformat(),
            "createdBy": "ops-platform",
            "comment": comment,
        }

        response = self._request(
            "POST",
            endpoint,
            json=data,
            headers=self._get_headers(),
            auth=self.auth
        )

        if response:
            try:
                silence = response.json()
                return silence.get('id')
            except Exception as e:
                logger.error(f"Failed to parse silence response: {e}")

        return None


# Required import
from datetime import timedelta
