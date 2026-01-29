"""
AI Ops Platform - 告警源基础客户端
AI Ops Platform - Alert Source Base Client

功能描述 / Function Description:
- 告警源客户端基类 / Alert Source Client Base Class
- 通用功能抽象 / Common Functionality Abstraction
- 配置管理 / Configuration Management
- 熔断器模式 / Circuit Breaker Pattern
- 重试机制 / Retry Mechanism
- 请求会话管理 / Request Session Management

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

import time
import logging
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)


@dataclass
class ClientConfig:
    """Configuration for alert source client."""
    base_url: str
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0
    verify_ssl: bool = True
    enabled: bool = True


@dataclass
class AlertPayload:
    """Normalized alert payload."""
    source: str
    external_id: str
    fingerprint: str
    title: str
    description: str
    severity: str
    status: str
    starts_at: datetime
    ends_at: Optional[datetime] = None
    labels: Dict[str, str] = field(default_factory=dict)
    annotations: Dict[str, str] = field(default_factory=dict)
    raw_data: Dict[str, Any] = field(default_factory=dict)


class CircuitState:
    """Circuit breaker states."""
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreaker:
    """Circuit breaker for resilience."""

    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: int = 60,
        success_threshold: int = 2
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.success_threshold = success_threshold
        self.state = CircuitState.CLOSED
        self.failures = 0
        self.successes = 0
        self.last_failure_time: Optional[datetime] = None

    def record_success(self):
        """Record a successful call."""
        if self.state == CircuitState.HALF_OPEN:
            self.successes += 1
            if self.successes >= self.success_threshold:
                self._close()
        else:
            self.failures = 0

    def record_failure(self):
        """Record a failed call."""
        self.failures += 1
        self.last_failure_time = datetime.now()
        if self.failures >= self.failure_threshold:
            self._open()

    def can_proceed(self) -> bool:
        """Check if request can proceed."""
        if self.state == CircuitState.CLOSED:
            return True
        elif self.state == CircuitState.OPEN:
            elapsed = (datetime.now() - self.last_failure_time).total_seconds()
            if elapsed >= self.recovery_timeout:
                self.state = CircuitState.HALF_OPEN
                self.successes = 0
                return True
            return False
        return True

    def _open(self):
        """Open circuit."""
        self.state = CircuitState.OPEN
        logger.warning("Circuit breaker opened")

    def _close(self):
        """Close circuit."""
        self.state = CircuitState.CLOSED
        self.failures = 0
        self.successes = 0
        logger.info("Circuit breaker closed")


class BaseAlertClient(ABC):
    """Base class for alert source clients."""

    def __init__(self, config: ClientConfig):
        self.config = config
        self.circuit_breaker = CircuitBreaker()
        self.session = self._create_session()

    def _create_session(self) -> requests.Session:
        """Create requests session with retry configuration."""
        session = requests.Session()

        retry_strategy = Retry(
            total=self.config.max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST"]
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    @abstractmethod
    def fetch_alerts(self) -> List[AlertPayload]:
        """Fetch alerts from source."""
        pass

    @abstractmethod
    def parse_webhook(self, payload: Dict[str, Any]) -> AlertPayload:
        """Parse webhook payload to AlertPayload."""
        pass

    def _request(
        self,
        method: str,
        url: str,
        **kwargs
    ) -> Optional[requests.Response]:
        """Make HTTP request with circuit breaker and retry."""
        if not self.circuit_breaker.can_proceed():
            logger.warning(f"Circuit open, skipping request to {url}")
            return None

        try:
            response = self.session.request(
                method=method,
                url=url,
                timeout=self.config.timeout,
                verify=self.config.verify_ssl,
                **kwargs
            )
            response.raise_for_status()
            self.circuit_breaker.record_success()
            return response
        except requests.RequestException as e:
            logger.error(f"Request failed: {e}")
            self.circuit_breaker.record_failure()
            return None

    def health_check(self) -> bool:
        """Check if source is reachable."""
        return self._request("GET", self.config.base_url) is not None
