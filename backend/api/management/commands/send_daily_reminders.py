from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from api.notifications import send_daily_log_reminder
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Sends daily email reminders to users to log their vehicle odometer readings'

    def handle(self, *args, **options):
        self.stdout.write('Starting daily reminder process...')
        
        users = User.objects.filter(is_active=True).exclude(email='')
        count = 0
        
        for user in users:
            try:
                if send_daily_log_reminder(user):
                    count += 1
                    self.stdout.write(f'Sent reminder to {user.username}')
            except Exception as e:
                logger.error(f"Error processing user {user.username}: {str(e)}")
                self.stderr.write(f'Failed to send to {user.username}')

        self.stdout.write(self.style.SUCCESS(f'Successfully sent {count} daily reminders'))
