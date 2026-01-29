"""
AI Ops Platform - Grafana告警客户端
AI Ops Platform - Grafana Alert Client

功能描述 / Function Description:
- Grafana Alerting API / Grafana Alerting API
- 告警数据获取 / Alert Data Fetching
- 仪表盘集成 / Dashboard Integration
- API令牌认证 / API Token Authentication
- 告警状态映射 / Alert Status Mapping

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


class GrafanaClient(BaseAlertClient):
    """Client for Grafana Alerting API."""

    SEVERITY_MAP = {
        'critical': 'critical',
        'high': 'critical',
        'warning': 'warning',
        'low': 'info',
        'info': 'info',
        'none': 'unknown',
        'pending': 'pending',
    }

    STATUS_MAP = {
        'alerting': 'firing',
        'pending': 'pending',
        'ok': 'resolved',
        'no_data': 'unknown',
        'error': 'unknown',
    }

    def __init__(
        self,
        base_url: str,
        api_token: str,
        **kwargs
    ):
        config = ClientConfig(
            base_url=base_url.rstrip('/'),
            **kwargs
        )
        super().__init__(config)

        self.api_token = api_token

    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with authorization."""
        return {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'Authorization': f'Bearer {self.api_token}',
        }

    def fetch_alerts(self, limit: int = 100) -> List[AlertPayload]:
        """
        Fetch alerts from Grafana.

        Args:
            limit: Maximum number of alerts to return.

        Returns:
            List of AlertPayload objects.
        """
        endpoint = f"{self.config.base_url}/api/alerts"
        params = {'limit': limit}

        response = self._request(
            "GET",
            endpoint,
            params=params,
            headers=self._get_headers()
        )

        if response is None:
            logger.error("Failed to fetch alerts from Grafana")
            return []

        try:
            alerts_data = response.json()
            return [self._parse_alert(alert) for alert in alerts_data]
        except Exception as e:
            logger.error(f"Failed to parse Grafana alerts: {e}")
            return []

    def fetch_alert_rules(self) -> List[Dict[str, Any]]:
        """Fetch alert rules from Grafana."""
        endpoint = f"{self.config.base_url}/api/ruler/grafana/api/v1/rules"

        response = self._request(
            "GET",
            endpoint,
            headers=self._get_headers()
        )

        if response is None:
            logger.error("Failed to fetch alert rules from Grafana")
            return []

        try:
            return response.json()
        except Exception as e:
            logger.error(f"Failed to parse alert rules: {e}")
            return []

    def fetch_prometheus_rules(self) -> List[Dict[str, Any]]:
        """Fetch Prometheus-format alert rules."""
        endpoint = f"{self.config.base_url}/api/prometheus/grafana/api/v1/rules"

        response = self._request(
            "GET",
            endpoint,
            headers=self._get_headers()
        )

        if response is None:
            logger.error("Failed to fetch Prometheus rules from Grafana")
            return []

        try:
            return response.json()
        except Exception as e:
            logger.error(f"Failed to parse Prometheus rules: {e}")
            return []

    def _parse_alert(self, alert: Dict[str, Any]) -> AlertPayload:
        """Parse Grafana alert to AlertPayload."""
        labels = alert.get('labels', {})
        annotations = alert.get('annotations', {})

        # Generate fingerprint
        fingerprint = alert.get('id', '')
        if not fingerprint:
            fingerprint = self._generate_fingerprint(labels, annotations)

        # Parse state
        state = alert.get('state', 'unknown')
        status = self._map_status(state)

        # Parse timestamps
        starts_at = self._parse_datetime(alert.get('activeAt'))
        ends_at = None
        if status == 'resolved':
            ends_at = datetime.utcnow()

        # Get dashboard info if available
        dashboard_id = labels.get('dashboardUid', '')
        panel_id = labels.get('panelId', '')

        if dashboard_id:
            annotations['dashboard_url'] = f"/d/{dashboard_id}/"
        if panel_id:
            annotations['panel_url'] = f"/d/{dashboard_id}/?panelId={panel_id}"

        return AlertPayload(
            source='grafana',
            external_id=str(alert.get('id', '')),
            fingerprint=fingerprint,
            title=annotations.get('summary', labels.get('alertname', 'Grafana Alert')),
            description=annotations.get('description', ''),
            severity=self._map_severity(labels.get('severity', 'unknown')),
            status=status,
            starts_at=starts_at,
            ends_at=ends_at,
            labels=labels,
            annotations=annotations,
            raw_data=alert
        )

    def parse_webhook(self, payload: Dict[str, Any]) -> AlertPayload:
        """Parse Grafana webhook payload."""
        alert = payload.get('alert', {})
        labels = alert.get('labels', {})
        annotations = alert.get('annotations', {})

        state = payload.get('state', 'unknown')
        status = self._map_status(state)

        # Generate fingerprint
        fingerprint = self._generate_fingerprint(labels, annotations)

        # Parse timestamps
        starts_at = self._parse_datetime(payload.get('evalDateTime'))
        ends_at = None
        if status == 'resolved':
            ends_at = datetime.utcnow()

        return AlertPayload(
            source='grafana',
            external_id=payload.get('id', ''),
            fingerprint=fingerprint,
            title=annotations.get('summary', labels.get('alertname', 'Grafana Alert')),
            description=annotations.get('description', ''),
            severity=self._map_severity(labels.get('severity', 'warning')),
            status=status,
            starts_at=starts_at,
            ends_at=ends_at,
            labels=labels,
            annotations=annotations,
            raw_data=payload
        )

    def _generate_fingerprint(
        self,
        labels: Dict[str, str],
        annotations: Dict[str, str]
    ) -> str:
        """Generate fingerprint from labels."""
        content = str(sorted(labels.items())) + str(sorted(annotations.items()))
        return hashlib.sha1(content.encode()).hexdigest()[:16]

    def _map_severity(self, severity: str) -> str:
        """Map Grafana severity to standardized severity."""
        return self.SEVERITY_MAP.get(severity.lower(), 'warning')

    def _map_status(self, state: str) -> str:
        """Map Grafana state to standardized status."""
        return self.STATUS_MAP.get(state.lower(), 'unknown')

    def _parse_datetime(self, dt_str: Optional[str]) -> datetime:
        """Parse ISO datetime string."""
        if not dt_str:
            return datetime.utcnow()

        try:
            return datetime.fromisoformat(dt_str.replace('Z', '+00:00').split('+')[0])
        except (ValueError, AttributeError):
            return datetime.utcnow()
