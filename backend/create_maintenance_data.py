import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from api.models import Vehicle, MaintenanceReminder

# Get demo user
user = User.objects.get(username='demo')

# Create a vehicle
vehicle, created = Vehicle.objects.get_or_create(
    owner=user,
    name='Test Bike',
    defaults={'vehicle_type': 'BIKE', 'current_odometer': 10000}
)
if not created:
    vehicle.current_odometer = 10000
    vehicle.save()

# Create an overdue reminder (Next due: 9000, Current: 10000)
MaintenanceReminder.objects.create(
    vehicle=vehicle,
    name='Overdue Oil Change',
    interval_km=3000,
    last_performed_km=6000, # Next due = 9000
)

# Create a nearing reminder (Next due: 10200, Current: 10000, Diff: 200)
MaintenanceReminder.objects.create(
    vehicle=vehicle,
    name='Upcoming Chain Lube',
    interval_km=500,
    last_performed_km=9700, # Next due = 10200
)

print('✅ Test data created for maintenance check')
