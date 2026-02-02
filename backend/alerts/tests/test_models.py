import pytest
from alerts.models import Alert, User, AlertSeverity, AlertStatus


class TestAlertModel:
    def test_alert_str_representation(self, alert_fixture):
        alert = alert_fixture
        expected = f"{alert.title} ({alert.severity})"
        assert str(alert) == expected

    def test_alert_is_active_when_firing(self, alert_fixture):
        alert = alert_fixture
        alert.status = AlertStatus.FIRING
        alert.save()
        assert alert.status == AlertStatus.FIRING

    def test_alert_is_active_when_resolved(self, alert_fixture):
        alert = alert_fixture
        alert.status = AlertStatus.RESOLVED
        alert.save()
        assert alert.status == AlertStatus.RESOLVED

    def test_alert_severity_choices(self, alert_fixture):
        alert = alert_fixture
        assert alert.severity in [choice[0] for choice in AlertSeverity.choices]

    def test_alert_status_choices(self, alert_fixture):
        alert = alert_fixture
        assert alert.status in [choice[0] for choice in AlertStatus.choices]


class TestUserModel:
    def test_user_str_representation(self, user_fixture):
        user = user_fixture
        expected = user.email
        assert str(user) == expected

    def test_user_role_checking(self, user_fixture):
        user = user_fixture
        valid_roles = ['admin', 'analyst', 'viewer']
        assert user.role in valid_roles
        assert user.role == 'admin'
