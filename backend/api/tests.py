from django.test import TestCase, Client
from django.contrib.auth.models import User
from .models import Vehicle, MaintenanceReminder, OdometerLog
from datetime import date
import json


class VehicleModelTest(TestCase):
    """Test Vehicle model functionality"""
    
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')
        
    def test_vehicle_creation(self):
        """Test creating a vehicle"""
        vehicle = Vehicle.objects.create(
            owner=self.user,
            name="Test Bike",
            vehicle_type="BIKE",
            current_odometer=1000
        )
        self.assertEqual(vehicle.name, "Test Bike")
        self.assertEqual(vehicle.vehicle_type, "BIKE")
        self.assertEqual(vehicle.current_odometer, 1000)
        self.assertEqual(vehicle.owner, self.user)
        
    def test_vehicle_str_representation(self):
        """Test vehicle string representation"""
        vehicle = Vehicle.objects.create(
            owner=self.user,
            name="Test Car",
            current_odometer=5000
        )
        self.assertEqual(str(vehicle), "Test Car (5000 km)")
        
    def test_vehicle_types(self):
        """Test different vehicle types"""
        for vtype, _ in Vehicle.VEHICLE_TYPES:
            vehicle = Vehicle.objects.create(
                owner=self.user,
                name=f"Test {vtype}",
                vehicle_type=vtype
            )
            self.assertEqual(vehicle.vehicle_type, vtype)


class MaintenanceReminderModelTest(TestCase):
    """Test MaintenanceReminder model functionality"""
    
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.vehicle = Vehicle.objects.create(
            owner=self.user,
            name="Test Bike",
            current_odometer=1000
        )
        
    def test_reminder_creation(self):
        """Test creating a maintenance reminder"""
        reminder = MaintenanceReminder.objects.create(
            vehicle=self.vehicle,
            name="Oil Change",
            interval_km=2000,
            last_performed_km=1000
        )
        self.assertEqual(reminder.name, "Oil Change")
        self.assertEqual(reminder.interval_km, 2000)
        self.assertEqual(reminder.last_performed_km, 1000)
        
    def test_next_due_km_calculation(self):
        """Test automatic calculation of next_due_km"""
        reminder = MaintenanceReminder.objects.create(
            vehicle=self.vehicle,
            name="Oil Change",
            interval_km=2000,
            last_performed_km=1000
        )
        # next_due_km should be automatically calculated
        self.assertEqual(reminder.next_due_km, 3000)
        
    def test_reminder_update_recalculates_next_due(self):
        """Test that updating reminder recalculates next_due_km"""
        reminder = MaintenanceReminder.objects.create(
            vehicle=self.vehicle,
            name="Oil Change",
            interval_km=2000,
            last_performed_km=1000
        )
        self.assertEqual(reminder.next_due_km, 3000)
        
        # Update last_performed_km
        reminder.last_performed_km = 3000
        reminder.save()
        self.assertEqual(reminder.next_due_km, 5000)
        
    def test_reminder_str_representation(self):
        """Test reminder string representation"""
        reminder = MaintenanceReminder.objects.create(
            vehicle=self.vehicle,
            name="Tire Rotation",
            interval_km=5000,
            last_performed_km=0
        )
        expected = f"Tire Rotation for {self.vehicle.name} - Due at 5000"
        self.assertEqual(str(reminder), expected)


class OdometerLogModelTest(TestCase):
    """Test OdometerLog model functionality"""
    
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.vehicle = Vehicle.objects.create(
            owner=self.user,
            name="Test Bike",
            current_odometer=1000
        )
        
    def test_odometer_log_creation(self):
        """Test creating an odometer log"""
        log = OdometerLog.objects.create(
            vehicle=self.vehicle,
            reading=1500
        )
        self.assertEqual(log.reading, 1500)
        self.assertEqual(log.vehicle, self.vehicle)
        self.assertIsNotNone(log.date)
        
    def test_odometer_updates_vehicle_current_reading(self):
        """Test that logging odometer updates vehicle's current_odometer"""
        self.assertEqual(self.vehicle.current_odometer, 1000)
        
        # Log a higher reading
        OdometerLog.objects.create(vehicle=self.vehicle, reading=1500)
        
        # Refresh vehicle from database
        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.current_odometer, 1500)
        
    def test_odometer_does_not_decrease(self):
        """Test that lower readings don't decrease vehicle odometer"""
        self.vehicle.current_odometer = 2000
        self.vehicle.save()
        
        # Log a lower reading
        OdometerLog.objects.create(vehicle=self.vehicle, reading=1500)
        
        # Vehicle odometer should remain at 2000
        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.current_odometer, 2000)
        
    def test_multiple_logs(self):
        """Test creating multiple odometer logs"""
        readings = [1200, 1500, 1800, 2100]
        for reading in readings:
            OdometerLog.objects.create(vehicle=self.vehicle, reading=reading)
        
        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.current_odometer, 2100)
        self.assertEqual(self.vehicle.logs.count(), 4)


class APIAuthTest(TestCase):
    """Test authentication endpoints"""
    
    def setUp(self):
        self.client = Client()
        
    def test_login_creates_user(self):
        """Test that login creates a new user if doesn't exist"""
        response = self.client.post('/api/auth/login', {'username': 'newuser'})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['username'], 'newuser')
        
        # Verify user was created
        self.assertTrue(User.objects.filter(username='newuser').exists())
        
    def test_login_existing_user(self):
        """Test login with existing user"""
        User.objects.create_user(username='existinguser', password='pass')
        response = self.client.post('/api/auth/login', {'username': 'existinguser'})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])


class APIVehicleTest(TestCase):
    """Test vehicle API endpoints"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.client.force_login(self.user)
        
    def test_create_vehicle(self):
        """Test creating a vehicle via API"""
        payload = {
            "name": "My Bike",
            "vehicle_type": "BIKE",
            "current_odometer": 500
        }
        response = self.client.post(
            '/api/vehicles',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['name'], "My Bike")
        self.assertEqual(data['vehicle_type'], "BIKE")
        self.assertEqual(data['current_odometer'], 500)
        
    def test_list_vehicles(self):
        """Test listing vehicles"""
        # Create some vehicles
        Vehicle.objects.create(owner=self.user, name="Bike 1", current_odometer=1000)
        Vehicle.objects.create(owner=self.user, name="Car 1", vehicle_type="CAR", current_odometer=5000)
        
        response = self.client.get('/api/vehicles')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 2)
        
    def test_list_vehicles_unauthenticated(self):
        """Test that unauthenticated users get empty list"""
        self.client.logout()
        response = self.client.get('/api/vehicles')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 0)
        
    def test_get_vehicle_by_id(self):
        """Test getting a specific vehicle"""
        vehicle = Vehicle.objects.create(owner=self.user, name="Test Bike", current_odometer=1000)
        response = self.client.get(f'/api/vehicles/{vehicle.id}')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['id'], vehicle.id)
        self.assertEqual(data['name'], "Test Bike")
        
    def test_get_nonexistent_vehicle(self):
        """Test getting a vehicle that doesn't exist"""
        response = self.client.get('/api/vehicles/99999')
        self.assertEqual(response.status_code, 404)


class APIReminderTest(TestCase):
    """Test reminder API endpoints"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.client.force_login(self.user)
        self.vehicle = Vehicle.objects.create(
            owner=self.user,
            name="Test Bike",
            current_odometer=1000
        )
        
    def test_create_reminder(self):
        """Test creating a reminder via API"""
        payload = {
            "name": "Oil Change",
            "interval_km": 2000,
            "last_performed_km": 1000
        }
        response = self.client.post(
            f'/api/vehicles/{self.vehicle.id}/reminders',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['name'], "Oil Change")
        self.assertEqual(data['next_due_km'], 3000)
        self.assertFalse(data['is_due'])
        
    def test_list_reminders(self):
        """Test listing reminders for a vehicle"""
        MaintenanceReminder.objects.create(
            vehicle=self.vehicle,
            name="Oil Change",
            interval_km=2000,
            last_performed_km=1000
        )
        MaintenanceReminder.objects.create(
            vehicle=self.vehicle,
            name="Tire Rotation",
            interval_km=5000,
            last_performed_km=0
        )
        
        response = self.client.get(f'/api/vehicles/{self.vehicle.id}/reminders')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 2)
        
    def test_reminder_is_due_status(self):
        """Test that is_due status is calculated correctly"""
        # Create reminder due at 3000 km
        MaintenanceReminder.objects.create(
            vehicle=self.vehicle,
            name="Oil Change",
            interval_km=2000,
            last_performed_km=1000
        )
        
        # Vehicle is at 1000 km, so not due yet
        response = self.client.get(f'/api/vehicles/{self.vehicle.id}/reminders')
        data = response.json()
        self.assertFalse(data[0]['is_due'])
        
        # Update vehicle to 3000 km
        self.vehicle.current_odometer = 3000
        self.vehicle.save()
        
        # Now should be due
        response = self.client.get(f'/api/vehicles/{self.vehicle.id}/reminders')
        data = response.json()
        self.assertTrue(data[0]['is_due'])


class APIOdometerLogTest(TestCase):
    """Test odometer log API endpoints"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.client.force_login(self.user)
        self.vehicle = Vehicle.objects.create(
            owner=self.user,
            name="Test Bike",
            current_odometer=1000
        )
        
    def test_add_odometer_reading(self):
        """Test adding an odometer reading"""
        payload = {"reading": 1500}
        response = self.client.post(
            f'/api/vehicles/{self.vehicle.id}/log',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['reading'], 1500)
        
        # Verify vehicle was updated
        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.current_odometer, 1500)
        
    def test_odometer_log_triggers_reminder_status(self):
        """Test that logging odometer affects reminder due status"""
        # Create reminder due at 3000 km
        MaintenanceReminder.objects.create(
            vehicle=self.vehicle,
            name="Oil Change",
            interval_km=2000,
            last_performed_km=1000
        )
        
        # Check not due at 1000 km
        response = self.client.get(f'/api/vehicles/{self.vehicle.id}/reminders')
        data = response.json()
        self.assertFalse(data[0]['is_due'])
        
        # Log reading at 3100 km
        self.client.post(
            f'/api/vehicles/{self.vehicle.id}/log',
            data=json.dumps({"reading": 3100}),
            content_type='application/json'
        )
        
        # Check now due
        response = self.client.get(f'/api/vehicles/{self.vehicle.id}/reminders')
        data = response.json()
        self.assertTrue(data[0]['is_due'])


class IntegrationTest(TestCase):
    """End-to-end integration tests"""
    
    def setUp(self):
        self.client = Client()
        
    def test_complete_workflow(self):
        """Test complete user workflow from login to reminder due"""
        # 1. Login
        response = self.client.post('/api/auth/login', {'username': 'integrationuser'})
        self.assertEqual(response.status_code, 200)
        
        # 2. Create vehicle
        vehicle_data = {
            "name": "Integration Bike",
            "vehicle_type": "BIKE",
            "current_odometer": 1000
        }
        response = self.client.post(
            '/api/vehicles',
            data=json.dumps(vehicle_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        vehicle_id = response.json()['id']
        
        # 3. Create reminder
        reminder_data = {
            "name": "Oil Change",
            "interval_km": 2000,
            "last_performed_km": 1000
        }
        response = self.client.post(
            f'/api/vehicles/{vehicle_id}/reminders',
            data=json.dumps(reminder_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        reminder = response.json()
        self.assertEqual(reminder['next_due_km'], 3000)
        self.assertFalse(reminder['is_due'])
        
        # 4. Log odometer reading (not due yet)
        response = self.client.post(
            f'/api/vehicles/{vehicle_id}/log',
            data=json.dumps({"reading": 1500}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        
        # Verify still not due
        response = self.client.get(f'/api/vehicles/{vehicle_id}/reminders')
        reminders = response.json()
        self.assertFalse(reminders[0]['is_due'])
        
        # 5. Log odometer reading (now due)
        response = self.client.post(
            f'/api/vehicles/{vehicle_id}/log',
            data=json.dumps({"reading": 3100}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        
        # Verify now due
        response = self.client.get(f'/api/vehicles/{vehicle_id}/reminders')
        reminders = response.json()
        self.assertTrue(reminders[0]['is_due'])
        
        # 6. Verify vehicle list
        response = self.client.get('/api/vehicles')
        vehicles = response.json()
        self.assertEqual(len(vehicles), 1)
        self.assertEqual(vehicles[0]['current_odometer'], 3100)
