from django.core.management.base import BaseCommand
from django.utils import timezone
from alerts.models import Alert, AlertSeverity, AlertStatus, AlertSource
import random


class Command(BaseCommand):
    help = 'Prepare test data for E2E tests'
    
    def handle(self, *args, **options):
        self.stdout.write('Preparing 50 test alerts...')
        
        # Create varied status distribution
        statuses = [AlertStatus.FIRING, AlertStatus.FIRING, AlertStatus.FIRING,
                   AlertStatus.RESOLVED, AlertStatus.RESOLVED, AlertStatus.RESOLVED,
                   AlertStatus.ACKNOWLEDGED, AlertStatus.ACKNOWLEDGED, AlertStatus.ACKNOWLEDGED,
                   AlertStatus.PENDING] * 5  # 10 statuses * 5 = 50 alerts
        
        severities = [AlertSeverity.CRITICAL, AlertSeverity.WARNING, AlertSeverity.INFO]
        
        for i, status in enumerate(statuses):
            severity = severities[i % 3]
            
            # Create starts_at time - vary over last 24 hours
            hours_ago = random.randint(0, 24)
            starts_at = timezone.now() - timezone.timedelta(hours=hours_ago)
            
            # For resolved alerts, set ends_at
            ends_at = None
            if status == AlertStatus.RESOLVED:
                ends_at = starts_at + timezone.timedelta(minutes=random.randint(5, 60))
            
            Alert.objects.create(
                fingerprint=f'test-alert-{i}',
                title=f'Test Alert {i}',
                description=f'This is test alert {i} for E2E testing',
                severity=severity,
                status=status,
                source=AlertSource.PROMETHEUS,
                source_id=f'prometheus-{i}',
                starts_at=starts_at,
                ends_at=ends_at,
                # Add some sample labels and annotations
                labels={
                    'alertname': f'test_alert_{i}',
                    'severity': severity,
                    'instance': f'instance-{i % 10}',
                    'job': 'test-job'
                },
                annotations={
                    'summary': f'Test alert summary {i}',
                    'description': f'Detailed description for test alert {i}'
                }
            )
        
        self.stdout.write(self.style.SUCCESS(f'Created {len(statuses)} alerts'))