from django.core.management.base import BaseCommand
from api.models import MaintenanceReminder
from api.notifications import send_maintenance_alert
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Checks for vehicles nearing or overdue for maintenance and sends alerts'

    def add_arguments(self, parser):
        parser.add_argument(
            '--threshold',
            type=int,
            default=500,
            help='Kilometer threshold for "nearing due" alerts (default: 500km)'
        )

    def handle(self, *args, **options):
        threshold = options['threshold']
        self.stdout.write(f'Checking maintenance status (Threshold: {threshold}km)...')
        
        reminders = MaintenanceReminder.objects.select_related('vehicle', 'vehicle__owner').all()
        sent_count = 0
        
        for reminder in reminders:
            vehicle = reminder.vehicle
            user = vehicle.owner
            
            if not user.email:
                continue
                
            kms_left = reminder.next_due_km - vehicle.current_odometer
            
            status = None
            if kms_left <= 0:
                status = 'OVERDUE'
            elif kms_left <= threshold:
                status = 'NEARING'
            
            if status:
                try:
                    if send_maintenance_alert(user, vehicle, reminder, status):
                        sent_count += 1
                        self.stdout.write(f'Sent {status} alert to {user.username} for {vehicle.name}: {reminder.name}')
                except Exception as e:
                    logger.error(f"Error processing reminder {reminder.id}: {str(e)}")
        
        self.stdout.write(self.style.SUCCESS(f'Successfully sent {sent_count} maintenance alerts'))
