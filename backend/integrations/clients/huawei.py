"""
AI Ops Platform - 华为云CES告警客户端
AI Ops Platform - Huawei Cloud CES Alert Client

功能描述 / Function Description:
- 华为云云监控服务(CES) / Huawei Cloud Cloud Eye Service (CES)
- 告警数据获取 / Alert Data Fetching
- 签名认证 / Signature Authentication
- 多区域支持 / Multi-region Support
- 告警状态映射 / Alert Status Mapping

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""



import hashlib
import hmac
import logging
import time
from datetime import datetime
from typing import Any, Dict, List, Optional

import requests

from .base import AlertPayload, BaseAlertClient, ClientConfig

logger = logging.getLogger(__name__)


class HuaweiCloudCESClient(BaseAlertClient):
    """Client for Huawei Cloud Cloud Eye Service (CES)."""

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

    REGION_ENDPOINTS = {
        'cn-north-4': 'https://ces.cn-north-4.myhuaweicloud.com',
        'cn-north-1': 'https://ces.cn-north-1.myhuaweicloud.com',
        'cn-east-2': 'https://ces.cn-east-2.myhuaweicloud.com',
        'cn-east-3': 'https://ces.cn-east-3.myhuaweicloud.com',
        'cn-south-1': 'https://ces.cn-south-1.myhuaweicloud.com',
        'cn-south-2': 'https://ces.cn-south-2.myhuaweicloud.com',
        'ap-southeast-1': 'https://ces.ap-southeast-1.myhuaweicloud.com',
        'ap-southeast-3': 'https://ces.ap-southeast-3.myhuaweicloud.com',
    }

    def __init__(
        self,
        region: str,
        ak: str,
        sk: str,
        project_id: str,
        **kwargs
    ):
        base_url = self.REGION_ENDPOINTS.get(region, 'https://ces.{}.myhuaweicloud.com'.format(region))
        config = ClientConfig(base_url=base_url, **kwargs)
        super().__init__(config)

        self.region = region
        self.ak = ak
        self.sk = sk
        self.project_id = project_id
        self._token: Optional[str] = None
        self._token_expires: Optional[datetime] = None

    def _get_token(self) -> Optional[str]:
        """Get IAM token for authentication."""
        if self._token and self._token_expires and datetime.utcnow() < self._token_expires:
            return self._token

        token_url = 'https://iam.{}.myhuaweicloud.com/v3/auth/tokens'.format(self.region)

        data = {
            'auth': {
                'identity': {
                    'methods': ['aksk'],
                    'aksk': {
                        'access_key': self.ak,
                        'secret_key': self.sk
                    }
                },
                'scope': {
                    'project': {
                        'id': self.project_id
                    }
                }
            }
        }

        response = self._request(
            'POST',
            token_url,
            json=data,
            headers={'Content-Type': 'application/json'}
        )

        if response:
            self._token = response.headers.get('X-Subject-Token')
            self._token_expires = datetime.utcnow()
            return self._token
        return None

    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with authentication."""
        token = self._get_token()
        return {
            'Content-Type': 'application/json;charset=UTF-8',
            'X-Auth-Token': token or '',
        }

    def fetch_alarms(self, limit: int = 100, offset: int = 0) -> List[AlertPayload]:
        """Fetch alarms from CES."""
        endpoint = '{}/V1.0/{}/alarms'.format(self.config.base_url, self.project_id)
        params = {
            'limit': limit,
            'offset': offset
        }

        response = self._request(
            'GET',
            endpoint,
            params=params,
            headers=self._get_headers()
        )

        if response is None:
            logger.error('Failed to fetch alarms from Huawei Cloud CES')
            return []

        try:
            data = response.json()
            alarms = data.get('metrics', [])
            return [self._parse_alarm(alarm) for alarm in alarms]
        except Exception as e:
            logger.error('Failed to parse CES alarms: {}'.format(e))
            return []

    def fetch_alarm_history(self, alarm_id: str, start_time: Optional[datetime] = None) -> List[Dict]:
        """Fetch alarm history."""
        endpoint = '{}/V1.0/{}/alarm-histories'.format(self.config.base_url, self.project_id)
        params = {'alarm_id': alarm_id}

        if start_time:
            params['start_time'] = start_time.isoformat()

        response = self._request(
            'GET',
            endpoint,
            params=params,
            headers=self._get_headers()
        )

        if response is None:
            logger.error('Failed to fetch alarm history from Huawei Cloud CES')
            return []

        try:
            data = response.json()
            return data.get('alarm_histories', [])
        except Exception as e:
            logger.error('Failed to parse CES alarm history: {}'.format(e))
            return []

    def _parse_alarm(self, alarm: Dict[str, Any]) -> AlertPayload:
        """Parse CES alarm to AlertPayload."""
        alarm_name = alarm.get('name', 'Unknown')
        namespace = alarm.get('namespace', '')
        metric = alarm.get('metric', {})

        labels = {
            'alarm_name': alarm_name,
            'namespace': namespace,
            'resource_type': alarm.get('resource_type', ''),
            'resource_id': alarm.get('resource_id', ''),
        }

        # Add dimensions
        dimensions = alarm.get('dimensions', [])
        if dimensions:
            for dim in dimensions:
                labels['dimension_{}'.format(dim.get('name', 'name'))] = dim.get('value', '')

        annotations = {
            'alarm_id': alarm.get('id', ''),
            'namespace': namespace,
        }

        # Get condition info
        condition = alarm.get('condition', {})
        if condition:
            metric_name = condition.get('metric_name', '')
            thresholds = condition.get('thresholds', {})
            annotations['metric'] = metric_name
            annotations['threshold'] = str(thresholds)

        # Parse timestamps
        starts_at = self._parse_timestamp(alarm.get('timestamp', 0))
        ends_at = None
        if alarm.get('status') == 'OK':
            ends_at = datetime.utcnow()

        # Generate fingerprint
        fingerprint = self._generate_fingerprint(labels)

        return AlertPayload(
            source='huawei_cloud',
            external_id=alarm.get('id', ''),
            fingerprint=fingerprint,
            title=alarm_name,
            description=annotations.get('description', ''),
            severity=self._map_severity(alarm.get('severity', 4)),
            status=self._map_status(alarm.get('status', 'UNKNOWN')),
            starts_at=starts_at,
            ends_at=ends_at,
            labels=labels,
            annotations=annotations,
            raw_data=alarm
        )

    def parse_webhook(self, payload: Dict[str, Any]) -> AlertPayload:
        """Parse SMN webhook payload from CES."""
        alarm = payload.get('alarm', payload)
        
        labels = payload.get('labels', {
            'alarm_name': alarm.get('name', 'Unknown'),
            'namespace': alarm.get('namespace', ''),
        })

        annotations = {
            'alarm_id': alarm.get('id', ''),
            'message': payload.get('message', ''),
        }

        fingerprint = self._generate_fingerprint(labels)
        status = self._map_status(alarm.get('status', 'UNKNOWN'))
        starts_at = self._parse_timestamp(alarm.get('timestamp', 0))
        ends_at = None
        if status == 'resolved':
            ends_at = datetime.utcnow()

        return AlertPayload(
            source='huawei_cloud',
            external_id=alarm.get('id', ''),
            fingerprint=fingerprint,
            title=labels.get('alarm_name', 'Huawei Cloud Alarm'),
            description=annotations.get('message', ''),
            severity=self._map_severity(alarm.get('severity', 4)),
            status=status,
            starts_at=starts_at,
            ends_at=ends_at,
            labels=labels,
            annotations=annotations,
            raw_data=payload
        )

    def _generate_fingerprint(self, labels: Dict[str, str]) -> str:
        """Generate fingerprint from labels."""
        content = str(sorted(labels.items()))
        return hashlib.sha1(content.encode()).hexdigest()[:16]

    def _map_severity(self, severity: Any) -> str:
        """Map CES severity to standardized severity."""
        if isinstance(severity, int):
            return self.SEVERITY_MAP.get(severity, 'unknown')
        return 'unknown'

    def _map_status(self, status: str) -> str:
        """Map CES status to standardized status."""
        return self.STATUS_MAP.get(status.upper(), 'unknown')

    def _parse_timestamp(self, timestamp: Any) -> datetime:
        """Parse timestamp to datetime."""
        if isinstance(timestamp, (int, float)):
            return datetime.utcfromtimestamp(timestamp / 1000)
        return datetime.utcnow()
