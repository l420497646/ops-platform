"""
AI Ops Platform - 告警分类器
AI Ops Platform - Alert Classifier

功能描述 / Function Description:
- 告警类型分类 / Alert Type Classification
- 优先级判定 / Priority Determination
- 领域分类 / Domain Classification
- 模式匹配分类 / Pattern Matching Classification
- 基于关键词的启发式分类 / Keyword-based Heuristic Classification

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""




import logging
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any

from alerts.schema import NormalizedAlert


logger = logging.getLogger(__name__)


@dataclass
class ClassificationResult:
    """
    Result of alert classification.

    Attributes:
        alert_type: Type of the alert (performance, availability, security, etc.)
        priority: Priority level (1-5, where 1 is highest)
        domain: Domain category (infrastructure, application, database, etc.)
        tags: Extracted tags from the alert
        confidence: Confidence score (0.0-1.0)
        reasoning: Explanation of why this classification was made
        metadata: Additional classification metadata
    """
    alert_type: str
    priority: int
    domain: str
    tags: List[str]
    confidence: float
    reasoning: str
    metadata: Dict[str, Any]

    def __init__(
        self,
        alert_type: str,
        priority: int,
        domain: str,
        tags: Optional[List[str]] = None,
        confidence: float = 0.5,
        reasoning: str = '',
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """Initialize ClassificationResult with defaults for optional fields."""
        self.alert_type = alert_type
        self.priority = priority
        self.domain = domain
        self.tags = tags if tags is not None else []
        self.confidence = confidence
        self.reasoning = reasoning
        self.metadata = metadata if metadata is not None else {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert classification result to dictionary."""
        return {
            'alert_type': self.alert_type,
            'priority': self.priority,
            'domain': self.domain,
            'tags': self.tags,
            'confidence': self.confidence,
            'reasoning': self.reasoning,
            'metadata': self.metadata,
        }


class AlertClassifier:
    """
    Classifier for categorizing normalized alerts using keyword-based heuristics.

    This class provides methods to classify alerts based on their content,
    severity, and patterns in titles, descriptions, and labels.

    The classification uses rule-based pattern matching rather than ML models,
    making it fast, predictable, and easy to maintain.

    Attributes:
        custom_rules: Optional custom classification rules to override defaults
    """

    # Classification keywords for alert types
    ALERT_TYPE_KEYWORDS = {
        'performance': [
            'slow', 'latency', 'laten', 'high response time', 'response time',
            'duration', 'throughput', 'rate', 'percentage', 'utilization',
            'cpu', 'memory', 'disk', 'i/o', 'io', 'wait', 'load average',
            'bottleneck', 'degradation', 'performance', 'metrics', 'percentile'
        ],
        'availability': [
            'down', 'unavailable', 'unreachable', 'not reachable', 'timeout',
            'connection refused', 'connection error', 'no route', 'service down',
            'service unavailable', 'outage', 'downtime', 'offline', 'offline',
            'ping failed', 'health check', 'healthcheck', 'probe', 'endpoint',
            'service not responding', 'instance', 'pod', 'node'
        ],
        'security': [
            'unauthorized', 'forbidden', 'authentication', 'auth', 'permission',
            'access denied', 'login failed', 'invalid token', 'token expired',
            'injection', 'xss', 'csrf', 'attack', 'malicious', 'suspicious',
            'breach', 'intrusion', 'firewall', 'ddos', 'dos', 'vulnerability',
            'security', 'compromise', 'hack', 'intrusion', 'anomaly'
        ],
        'capacity': [
            'full', 'disk full', 'no space', 'out of space', 'capacity',
            'quota exceeded', 'storage', 'memory limit', 'oom', 'out of memory',
            'exhausted', 'resource limit', 'limit', 'space', 'usage high',
            'approaching', 'threshold', 'running out'
        ],
        'error': [
            'error', 'exception', 'fail', 'failure', 'failed', 'crash',
            'panic', 'abort', 'terminated', 'killed', 'exit code',
            'segmentation fault', 'stack overflow', 'null pointer',
            'runtime error', 'syntax error', 'compilation error', 'bug',
            'fault', 'malfunction', 'broken', 'corrupt', 'corrupted'
        ],
    }

    # Priority keywords for different priority levels
    PRIORITY_KEYWORDS = {
        1: [  # Critical
            'critical', 'fatal', 'emergency', 'disaster', 'catastrophic',
            'severe', 'outage', 'downtime', 'service down', 'system failure',
            'data loss', 'security breach', 'production down', 'p1'
        ],
        2: [  # High
            'high', 'urgent', 'important', 'major', 'significant',
            'severe degradation', 'serious', 'p2', 'warning'
        ],
        3: [  # Warning
            'warning', 'warn', 'caution', 'attention', 'notice',
            'degradation', 'slow', 'p3', 'moderate'
        ],
        4: [  # Info
            'info', 'information', 'informational', 'notice', 'minor',
            'p4', 'low impact'
        ],
        5: [  # Low
            'low', 'trivial', 'negligible', 'cosmetic', 'p5',
            'debug', 'verbose'
        ],
    }

    # Domain keywords for domain classification
    DOMAIN_KEYWORDS = {
        'infrastructure': [
            'server', 'host', 'machine', 'node', 'instance', 'vm', 'virtual machine',
            'hardware', 'physical', 'bare metal', 'cpu', 'memory', 'ram', 'disk',
            'storage', 'filesystem', 'mount', 'power', 'cooling', 'rack',
            'bios', 'firmware', 'kernel', 'os', 'operating system', 'system',
            'temperature', 'voltage', 'fan', 'hardware'
        ],
        'application': [
            'app', 'application', 'service', 'microservice', 'api', 'endpoint',
            'function', 'process', 'daemon', 'worker', 'job', 'task', 'cron',
            'container', 'docker', 'pod', 'deployment', 'replicaset', 'statefulset',
            'namespace', 'k8s', 'kubernetes', 'service mesh', 'istio', 'linkerd',
            'backend', 'frontend', 'web', 'mobile'
        ],
        'database': [
            'db', 'database', 'sql', 'mysql', 'postgres', 'postgresql', 'mongodb',
            'redis', 'elasticsearch', 'cassandra', 'dynamodb', 'oracle', 'mssql',
            'sqlite', 'neo4j', 'influxdb', 'timescale', 'clickhouse', 'query',
            'connection', 'replica', 'cluster', 'shard', 'partition', 'table',
            'index', 'migration', 'transaction', 'lock', 'deadlock', 'backup'
        ],
        'network': [
            'network', 'networking', 'net', 'tcp', 'udp', 'ip', 'dns', 'dhcp',
            'firewall', 'nat', 'load balancer', 'lb', 'proxy', 'gateway', 'router',
            'switch', 'vlan', 'subnet', 'ip address', 'port', 'socket', 'bandwidth',
            'latency', 'packet', 'mtu', 'arp', 'icmp', 'tls', 'ssl', 'vpn',
            'connection', 'routing', 'mesh'
        ],
        'security': [
            'auth', 'authentication', 'authorization', 'permission', 'role', 'user',
            'access', 'identity', 'iam', 'ldap', 'sso', 'oauth', 'jwt', 'token',
            'certificate', 'ssl', 'tls', 'encryption', 'decryption', 'key',
            'secret', 'password', 'credential', 'mfa', '2fa', 'audit', 'log',
            'firewall', 'waf', 'ids', 'ips', 'dast', 'sast'
        ],
        'cloud': [
            'cloud', 'aws', 'azure', 'gcp', 'google cloud', 'alibaba', 'aliyun',
            'tencent', 'huawei', 'eks', 'gke', 'aks', 'lambda', 'function',
            's3', 'ec2', 'rds', 'instance', 'bucket', 'queue', 'sns', 'sqs',
            'subscription', 'topic', 'cdn', 'storage', 'vpc', 'subnet', 'region',
            'availability zone', 'az', 'serverless', 'fargate', 'cloud run'
        ],
    }

    # Common tag patterns
    TAG_PATTERNS = {
        'service': r'service[:\s=]+([a-zA-Z0-9_-]+)',
        'component': r'component[:\s=]+([a-zA-Z0-9_-]+)',
        'env': r'env(?:ironment)?[:\s=]+([a-zA-Z0-9_-]+)',
        'team': r'team[:\s=]+([a-zA-Z0-9_-]+)',
        'instance': r'instance[:\s=]+([a-zA-Z0-9_.-]+)',
        'host': r'host[:\s=]+([a-zA-Z0-9_.-]+)',
        'pod': r'pod[:\s=]+([a-zA-Z0-9_-]+)',
        'namespace': r'namespace[:\s=]+([a-zA-Z0-9_-]+)',
        'cluster': r'cluster[:\s=]+([a-zA-Z0-9_-]+)',
        'region': r'region[:\s=]+([a-zA-Z0-9_-]+)',
    }

    def __init__(self, custom_rules: Optional[Dict[str, Dict[str, Any]]] = None):
        """
        Initialize the AlertClassifier.

        Args:
            custom_rules: Optional dictionary of custom classification rules.
                Expected format:
                {
                    'alert_types': {'my_custom_type': ['keyword1', 'keyword2']},
                    'priorities': {3: ['custom_warning_keyword']},
                    'domains': {'custom_domain': ['domain_keyword']},
                }
        """
        self.custom_rules = custom_rules or {}

        # Merge custom rules with default rules
        self.alert_type_keywords = self._merge_keywords(
            self.ALERT_TYPE_KEYWORDS,
            self.custom_rules.get('alert_types', {})
        )

        self.priority_keywords = self._merge_keywords(
            self.PRIORITY_KEYWORDS,
            self.custom_rules.get('priorities', {})
        )

        self.domain_keywords = self._merge_keywords(
            self.DOMAIN_KEYWORDS,
            self.custom_rules.get('domains', {})
        )

        logger.info(
            "AlertClassifier initialized with custom rules",
            extra={'custom_rules_count': len(custom_rules) if custom_rules else 0}
        )

    def _merge_keywords(
        self,
        default: Dict[Any, List[str]],
        custom: Dict[Any, List[str]]
    ) -> Dict[Any, List[str]]:
        """
        Merge custom keywords with default keywords.

        Args:
            default: Default keyword dictionary
            custom: Custom keyword dictionary to merge

        Returns:
            Merged keyword dictionary
        """
        merged = {}
        for key, keywords in default.items():
            merged[key] = keywords.copy()

        for key, keywords in custom.items():
            if key in merged:
                merged[key].extend(keywords)
            else:
                merged[key] = keywords.copy()

        return merged

    def _search_keywords(self, text: str, keywords: Dict[str, List[str]]) -> List[tuple]:
        """
        Search for keywords in text and return matches with counts.

        Args:
            text: Text to search in
            keywords: Dictionary mapping categories to keyword lists

        Returns:
            List of (category, match_count) tuples sorted by match count
        """
        text_lower = text.lower()
        matches = []

        for category, keyword_list in keywords.items():
            match_count = 0
            matched_keywords = []

            for keyword in keyword_list:
                if keyword.lower() in text_lower:
                    match_count += 1
                    matched_keywords.append(keyword)

            if match_count > 0:
                matches.append((category, match_count, matched_keywords))

        # Sort by match count (descending)
        matches.sort(key=lambda x: x[1], reverse=True)
        return matches

    def get_alert_type(self, alert: NormalizedAlert) -> str:
        """
        Determine the alert type based on content analysis.

        Args:
            alert: NormalizedAlert to classify

        Returns:
            Alert type string: 'performance', 'availability', 'security',
            'capacity', 'error', or 'unknown'
        """
        # Combine text from title, description, and labels
        text_parts = [
            alert.title or '',
            alert.description or '',
            ' '.join(f'{k}={v}' for k, v in alert.labels.items()),
            ' '.join(f'{k}={v}' for k, v in alert.annotations.items()),
        ]
        combined_text = ' '.join(text_parts)

        # Search for type keywords
        matches = self._search_keywords(combined_text, self.alert_type_keywords)

        if matches:
            # Return the type with most keyword matches
            return matches[0][0]

        logger.debug(
            "Unable to determine alert type",
            extra={'alert_id': alert.id, 'title': alert.title}
        )
        return 'unknown'

    def get_priority(self, alert: NormalizedAlert) -> int:
        """
        Determine the alert priority level (1-5).

        Priority mapping:
        - 1: Critical (immediate action required)
        - 2: High (action required soon)
        - 3: Warning (monitor)
        - 4: Info (informational)
        - 5: Low (minimal impact)

        Args:
            alert: NormalizedAlert to classify

        Returns:
            Priority level integer (1-5)
        """
        # Start with default priority based on severity
        severity_priority_map = {
            'critical': 1,
            'warning': 2,
            'info': 4,
            'unknown': 3,
        }
        priority = severity_priority_map.get(alert.severity, 3)

        # Refine priority based on keyword analysis
        text_parts = [
            alert.title or '',
            alert.description or '',
            ' '.join(f'{k}={v}' for k, v in alert.labels.items()),
        ]
        combined_text = ' '.join(text_parts)

        # Search for priority keywords
        matches = self._search_keywords(combined_text, self.priority_keywords)

        if matches:
            # Use the priority from most matched keywords
            detected_priority = matches[0][0]
            # Take the more severe priority (lower number)
            priority = min(priority, detected_priority)

        return priority

    def get_domain(self, alert: NormalizedAlert) -> str:
        """
        Determine the domain category for the alert.

        Args:
            alert: NormalizedAlert to classify

        Returns:
            Domain string: 'infrastructure', 'application', 'database',
            'network', 'security', 'cloud', or 'unknown'
        """
        # Combine text from multiple fields
        text_parts = [
            alert.title or '',
            alert.description or '',
            ' '.join(f'{k}={v}' for k, v in alert.labels.items()),
            ' '.join(f'{k}={v}' for k, v in alert.annotations.items()),
            alert.entity_type or '',
            alert.entity_id or '',
        ]
        combined_text = ' '.join(text_parts)

        # Search for domain keywords
        matches = self._search_keywords(combined_text, self.domain_keywords)

        if matches:
            return matches[0][0]

        logger.debug(
            "Unable to determine domain",
            extra={'alert_id': alert.id, 'title': alert.title}
        )
        return 'unknown'

    def get_tags(self, alert: NormalizedAlert) -> List[str]:
        """
        Extract relevant tags from the alert.

        Tags are extracted from:
        1. Predefined tag patterns in labels and annotations
        2. Common prefixes in labels
        3. Entity type and entity ID

        Args:
            alert: NormalizedAlert to extract tags from

        Returns:
            List of tag strings
        """
        tags = set()

        # Extract tags using regex patterns from labels and annotations
        all_fields = {**alert.labels, **alert.annotations}
        combined_text = ' '.join(f'{k}={v}' for k, v in all_fields.items())

        for tag_name, pattern in self.TAG_PATTERNS.items():
            matches = re.findall(pattern, combined_text, re.IGNORECASE)
            tags.update(matches)

        # Extract common label prefixes as tags
        for key, value in alert.labels.items():
            # Skip common Prometheus labels
            if key in ['alertname', 'severity', 'instance', 'job']:
                continue

            # Add key=value as a potential tag
            tags.add(f'{key}={value}')

            # Add value if it looks like a meaningful identifier
            if len(value) > 2 and value not in ['true', 'false', '0', '1']:
                tags.add(value)

        # Add entity information as tags
        if alert.entity_type:
            tags.add(f'type:{alert.entity_type}')
        if alert.entity_id:
            tags.add(f'entity:{alert.entity_id}')

        # Add severity and status as tags
        if alert.severity:
            tags.add(f'severity:{alert.severity}')
        if alert.status:
            tags.add(f'status:{alert.status}')

        # Add source as tag
        if alert.source:
            tags.add(f'source:{alert.source}')

        return sorted(list(tags))

    def classify(self, alert: NormalizedAlert) -> ClassificationResult:
        """
        Classify a normalized alert with confidence scoring.

        This method combines all classification methods into a single
        comprehensive classification result.

        Args:
            alert: NormalizedAlert to classify

        Returns:
            ClassificationResult containing all classification information
        """
        # Get individual classifications
        alert_type = self.get_alert_type(alert)
        priority = self.get_priority(alert)
        domain = self.get_domain(alert)
        tags = self.get_tags(alert)

        # Calculate confidence score
        confidence = self._calculate_confidence(
            alert, alert_type, priority, domain, tags
        )

        # Generate reasoning
        reasoning = self._generate_reasoning(
            alert, alert_type, priority, domain
        )

        # Build metadata
        metadata = {
            'source': alert.source,
            'entity_type': alert.entity_type,
            'entity_id': alert.entity_id,
            'severity': alert.severity,
            'status': alert.status,
        }

        result = ClassificationResult(
            alert_type=alert_type,
            priority=priority,
            domain=domain,
            tags=tags,
            confidence=confidence,
            reasoning=reasoning,
            metadata=metadata,
        )

        logger.info(
            "Alert classified",
            extra={
                'alert_id': alert.id,
                'alert_type': alert_type,
                'priority': priority,
                'domain': domain,
                'confidence': confidence,
            }
        )

        return result

    def _calculate_confidence(
        self,
        alert: NormalizedAlert,
        alert_type: str,
        priority: int,
        domain: str,
        tags: List[str]
    ) -> float:
        """
        Calculate confidence score for the classification.

        Confidence is based on:
        - Keyword match frequency in alert content
        - Severity consistency with priority
        - Domain clarity from entity information
        - Number and relevance of tags

        Args:
            alert: The normalized alert
            alert_type: Detected alert type
            priority: Detected priority
            domain: Detected domain
            tags: Extracted tags

        Returns:
            Confidence score between 0.0 and 1.0
        """
        confidence = 0.5  # Base confidence

        text_parts = [
            alert.title or '',
            alert.description or '',
            ' '.join(f'{k}={v}' for k, v in alert.labels.items()),
        ]
        combined_text = ' '.join(text_parts).lower()

        # Boost confidence if we have meaningful content
        if len(combined_text) > 50:
            confidence += 0.1

        # Boost confidence if type is not unknown
        if alert_type != 'unknown':
            type_keywords = self.alert_type_keywords.get(alert_type, [])
            type_matches = sum(1 for kw in type_keywords if kw.lower() in combined_text)
            if type_matches > 0:
                confidence += min(0.2, type_matches * 0.05)

        # Boost confidence if domain is not unknown
        if domain != 'unknown':
            domain_keywords = self.domain_keywords.get(domain, [])
            domain_matches = sum(1 for kw in domain_keywords if kw.lower() in combined_text)
            if domain_matches > 0:
                confidence += min(0.1, domain_matches * 0.03)

        # Boost confidence if we have good tag coverage
        if len(tags) >= 5:
            confidence += 0.1
        elif len(tags) >= 3:
            confidence += 0.05

        # Cap confidence at 1.0
        return min(1.0, confidence)

    def _generate_reasoning(
        self,
        alert: NormalizedAlert,
        alert_type: str,
        priority: int,
        domain: str
    ) -> str:
        """
        Generate a human-readable explanation for the classification.

        Args:
            alert: The normalized alert
            alert_type: Detected alert type
            priority: Detected priority
            domain: Detected domain

        Returns:
            Reasoning string explaining the classification
        """
        reasoning_parts = []

        # Explain type classification
        if alert_type != 'unknown':
            reasoning_parts.append(
                f"Classified as '{alert_type}' based on keyword patterns in alert content."
            )
        else:
            reasoning_parts.append(
                "Unable to determine specific alert type from content."
            )

        # Explain priority
        priority_labels = {
            1: 'Critical',
            2: 'High',
            3: 'Warning',
            4: 'Info',
            5: 'Low',
        }
        reasoning_parts.append(
            f"Priority level {priority} ({priority_labels.get(priority, 'Unknown')}) "
            f"determined from severity '{alert.severity}' and content analysis."
        )

        # Explain domain
        if domain != 'unknown':
            reasoning_parts.append(
                f"Domain '{domain}' identified from entity type '{alert.entity_type}' "
                f"and label patterns."
            )
        else:
            reasoning_parts.append(
                "Domain classification unclear from available information."
            )

        # Add source information
        if alert.source:
            reasoning_parts.append(f"Alert source: {alert.source}")

        return ' '.join(reasoning_parts)

    def classify_batch(
        self,
        alerts: List[NormalizedAlert]
    ) -> List[ClassificationResult]:
        """
        Classify multiple alerts in batch.

        Args:
            alerts: List of NormalizedAlert objects to classify

        Returns:
            List of ClassificationResult objects in the same order as input
        """
        results = []

        for alert in alerts:
            try:
                result = self.classify(alert)
                results.append(result)
            except Exception as e:
                logger.error(
                    "Error classifying alert",
                    extra={'alert_id': alert.id, 'error': str(e)},
                    exc_info=True
                )
                # Create a fallback result
                results.append(ClassificationResult(
                    alert_type='unknown',
                    priority=3,
                    domain='unknown',
                    tags=[],
                    confidence=0.0,
                    reasoning=f'Classification failed: {str(e)}',
                    metadata={'error': str(e)},
                ))

        logger.info(
            "Batch classification completed",
            extra={'total_alerts': len(alerts), 'success_count': len(results)}
        )

        return results
