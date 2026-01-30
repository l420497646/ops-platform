from django.core.management.base import BaseCommand
from alerts.models import Alert


class Command(BaseCommand):
    help = 'Flush test data'
    
    def handle(self, *args, **options):
        count = Alert.objects.count()
        Alert.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f'Deleted {count} alerts'))