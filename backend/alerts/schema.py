"""
AI Ops Platform - 通用告警模式
AI Ops Platform - Common Alert Schema

功能描述 / Function Description:
- 标准化告警格式定义 / Standardized Alert Format Definition
- 告警严重级别枚举 / Alert Severity Enumeration
- 告警状态枚举 / Alert Status Enumeration
- 告警源枚举 / Alert Source Enumeration
- 标准化告警数据类 / Normalized Alert Data Class
- 告警分组定义 / Alert Group Definition

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
import hashlib
import json


class AlertSeverity(Enum):
    """Standardized alert severity levels."""
    CRITICAL = 'critical'
    WARNING = 'warning'
    INFO = 'info'
    UNKNOWN = 'unknown'

    @classmethod
    def from_string(cls, value: str) -> 'AlertSeverity':
        """Convert string to AlertSeverity."""
        value_lower = value.lower().strip()
        mapping = {
            'critical': cls.CRITICAL,
            'high': cls.CRITICAL,
            'warning': cls.WARNING,
            'warn': cls.WARNING,
            'low': cls.INFO,
            'info': cls.INFO,
            'information': cls.INFO,
            'none': cls.UNKNOWN,
            'unknown': cls.UNKNOWN,
        }
        return mapping.get(value_lower, cls.UNKNOWN)

    @classmethod
    def from_number(cls, value: int) -> 'AlertSeverity':
        """Convert number to AlertSeverity (for Huawei Cloud)."""
        mapping = {
            1: cls.CRITICAL,
            2: cls.WARNING,
            3: cls.INFO,
            4: cls.UNKNOWN,
        }
        return mapping.get(value, cls.UNKNOWN)


class AlertStatus(Enum):
    """Standardized alert status."""
    FIRING = 'firing'
    PENDING = 'pending'
    RESOLVED = 'resolved'
    ACKNOWLEDGED = 'acknowledged'
    UNKNOWN = 'unknown'

    @classmethod
    def from_string(cls, value: str) -> 'AlertStatus':
        """Convert string to AlertStatus."""
        value_lower = value.lower().strip()
        mapping = {
            'firing': cls.FIRING,
            'active': cls.FIRING,
            'alerting': cls.FIRING,
            'pending': cls.PENDING,
            'ok': cls.RESOLVED,
            'resolved': cls.RESOLVED,
            'no_data': cls.UNKNOWN,
            'unknown': cls.UNKNOWN,
            'acknowledged': cls.ACKNOWLEDGED,
        }
        return mapping.get(value_lower, cls.FIRING)


class AlertSource(Enum):
    """Supported alert sources."""
    PROMETHEUS = 'prometheus'
    GRAFANA = 'grafana'
    HUAWEI_CLOUD = 'huawei_cloud'
    UNKNOWN = 'unknown'

    @classmethod
    def from_string(cls, value: str) -> 'AlertSource':
        """Convert string to AlertSource."""
        value_lower = value.lower().strip()
        mapping = {
            'prometheus': cls.PROMETHEUS,
            'alertmanager': cls.PROMETHEUS,
            'grafana': cls.GRAFANA,
            'huawei_cloud': cls.HUAWEI_CLOUD,
            'huawei': cls.HUAWEI_CLOUD,
            'ces': cls.HUAWEI_CLOUD,
        }
        return mapping.get(value_lower, cls.UNKNOWN)


@dataclass
class NormalizedAlert:
    """
    Common Alert Schema - Normalized alert format.
    
    This schema provides a unified representation of alerts
    from different sources.
    """
    # Unique identifiers
    id: str  # UUID
    fingerprint: str  # Source-specific fingerprint
    source: str  # prometheus, grafana, huawei_cloud
    source_id: str  # ID from source system
    
    # Core content
    title: str
    description: str
    
    # Classification
    severity: str  # critical, warning, info, unknown
    status: str  # firing, pending, resolved, acknowledged
    
    # Entity information
    entity_type: str  # e.g., 'host', 'service', 'pod'
    entity_id: str  # e.g., 'server-01', 'my-service'
    
    # Timestamps
    starts_at: datetime
    ends_at: Optional[datetime] = None
    
    # Labels and annotations (source-agnostic)
    labels: Dict[str, str] = field(default_factory=dict)
    annotations: Dict[str, str] = field(default_factory=dict)
    
    # AI analysis results
    ai_classification: Optional[str] = None
    ai_confidence: Optional[float] = None
    ai_correlation_group: Optional[str] = None
    ai_root_cause: Optional[str] = None
    ai_summary: Optional[str] = None
    analyzed_at: Optional[datetime] = None
    
    # Audit fields
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    # Raw source data (preserved for debugging)
    raw_data: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = {
            'id': self.id,
            'fingerprint': self.fingerprint,
            'source': self.source,
            'source_id': self.source_id,
            'title': self.title,
            'description': self.description,
            'severity': self.severity,
            'status': self.status,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'starts_at': self.starts_at.isoformat() if self.starts_at else None,
            'ends_at': self.ends_at.isoformat() if self.ends_at else None,
            'labels': self.labels,
            'annotations': self.annotations,
            'ai_classification': self.ai_classification,
            'ai_confidence': self.ai_confidence,
            'ai_correlation_group': self.ai_correlation_group,
            'ai_root_cause': self.ai_root_cause,
            'ai_summary': self.ai_summary,
            'analyzed_at': self.analyzed_at.isoformat() if self.analyzed_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'raw_data': self.raw_data,
        }
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'NormalizedAlert':
        """Create from dictionary."""
        return cls(
            id=data.get('id', ''),
            fingerprint=data.get('fingerprint', ''),
            source=data.get('source', ''),
            source_id=data.get('source_id', ''),
            title=data.get('title', ''),
            description=data.get('description', ''),
            severity=data.get('severity', 'unknown'),
            status=data.get('status', 'firing'),
            entity_type=data.get('entity_type', ''),
            entity_id=data.get('entity_id', ''),
            starts_at=cls._parse_datetime(data.get('starts_at')),
            ends_at=cls._parse_datetime(data.get('ends_at')),
            labels=data.get('labels', {}),
            annotations=data.get('annotations', {}),
            ai_classification=data.get('ai_classification'),
            ai_confidence=data.get('ai_confidence'),
            ai_correlation_group=data.get('ai_correlation_group'),
            ai_root_cause=data.get('ai_root_cause'),
            ai_summary=data.get('ai_summary'),
            analyzed_at=cls._parse_datetime(data.get('analyzed_at')),
            created_at=cls._parse_datetime(data.get('created_at')) or datetime.utcnow(),
            updated_at=cls._parse_datetime(data.get('updated_at')) or datetime.utcnow(),
            raw_data=data.get('raw_data', {}),
        )

    @staticmethod
    def _parse_datetime(value: Any) -> Optional[datetime]:
        """Parse datetime from various formats."""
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

    def generate_fingerprint(self) -> str:
        """Generate consistent fingerprint from labels."""
        content = json.dumps(self.labels, sort_keys=True)
        return hashlib.sha1(content.encode()).hexdigest()[:16]

    def is_active(self) -> bool:
        """Check if alert is active (firing or pending)."""
        return self.status in [AlertStatus.FIRING.value, AlertStatus.PENDING.value]


@dataclass
class AlertGroup:
    """Group of related alerts."""
    id: str
    fingerprint: str
    alerts: List[NormalizedAlert]
    common_labels: Dict[str, str] = field(default_factory=dict)
    common_pattern: str = ''
    root_cause_hypothesis: str = ''
    affected_services: List[str] = field(default_factory=list)
    alert_count: int = 0
    first_alert_at: Optional[datetime] = None
    last_alert_at: Optional[datetime] = None
    is_resolved: bool = False
    resolved_at: Optional[datetime] = None

    def __post_init__(self):
        self.alert_count = len(self.alerts)
        if self.alerts:
            timestamps = [a.starts_at for a in self.alerts if a.starts_at]
            if timestamps:
                self.first_alert_at = min(timestamps)
                self.last_alert_at = max(timestamps)


class SeverityLevel(Enum):
    """Severity levels for sorting and display."""
    CRITICAL = 0
    WARNING = 1
    INFO = 2
    UNKNOWN = 3

    @classmethod
    def from_severity(cls, severity: str) -> 'SeverityLevel':
        """Convert severity string to SeverityLevel."""
        mapping = {
            'critical': cls.CRITICAL,
            'warning': cls.WARNING,
            'info': cls.INFO,
            'unknown': cls.UNKNOWN,
        }
        return mapping.get(severity.lower(), cls.UNKNOWN)
