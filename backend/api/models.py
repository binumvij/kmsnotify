from django.db import models
from django.contrib.auth.models import User

class Vehicle(models.Model):
    VEHICLE_TYPES = [
        ('BIKE', 'Bike'),
        ('CAR', 'Car'),
        ('OTHER', 'Other'),
    ]
    
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='vehicles')
    name = models.CharField(max_length=100)
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPES, default='BIKE')
    current_odometer = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.current_odometer} km)"

class MaintenanceReminder(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='reminders')
    name = models.CharField(max_length=100)  # e.g. "Oil Change"
    interval_km = models.IntegerField(help_text="Interval in kms")
    last_performed_km = models.IntegerField(default=0)
    next_due_km = models.IntegerField(editable=False)
    
    def save(self, *args, **kwargs):
        self.next_due_km = self.last_performed_km + self.interval_km
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} for {self.vehicle.name} - Due at {self.next_due_km}"

class VehicleNote(models.Model):
    """Independent notes/reminders for mechanics or general vehicle maintenance"""
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='notes')
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.vehicle.name}"

class OdometerLog(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='logs')
    reading = models.IntegerField()
    date = models.DateField(auto_now_add=True)
    
    def save(self, *args, **kwargs):
        # Update vehicle current odometer if this is a new high
        if self.reading > self.vehicle.current_odometer:
            self.vehicle.current_odometer = self.reading
            self.vehicle.save()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.vehicle.name} - {self.reading} km on {self.date}"
