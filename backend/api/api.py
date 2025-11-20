from ninja import NinjaAPI, Schema
from typing import List
from django.shortcuts import get_object_or_404
from .models import Vehicle, MaintenanceReminder, OdometerLog
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.http import HttpRequest

api = NinjaAPI()

# --- Schemas ---

class UserSchema(Schema):
    username: str
    email: str = None

class VehicleIn(Schema):
    name: str
    vehicle_type: str = "BIKE"
    current_odometer: int = 0

class VehicleOut(Schema):
    id: int
    name: str
    vehicle_type: str
    current_odometer: int
    owner: UserSchema

class ReminderIn(Schema):
    name: str
    interval_km: int
    last_performed_km: int = 0

class ReminderOut(Schema):
    id: int
    name: str
    interval_km: int
    last_performed_km: int
    next_due_km: int
    is_due: bool

    @staticmethod
    def resolve_is_due(obj):
        return obj.vehicle.current_odometer >= obj.next_due_km

class LogIn(Schema):
    reading: int

class LogOut(Schema):
    id: int
    reading: int
    date: str

# --- Endpoints ---

@api.post("/auth/login")
def login_user(request, username: str):
    # SIMPLIFIED LOGIN FOR DEMO: Just gets or creates a user by username
    # In production, use proper password auth
    user, _ = User.objects.get_or_create(username=username)
    login(request, user)
    return {"success": True, "username": user.username}

@api.get("/vehicles", response=List[VehicleOut])
def list_vehicles(request):
    if not request.user.is_authenticated:
        return []
    return Vehicle.objects.filter(owner=request.user)

@api.post("/vehicles", response=VehicleOut)
def create_vehicle(request, payload: VehicleIn):
    if not request.user.is_authenticated:
        # Fallback for demo if no user logged in, assign to first user or error
        # For now, let's assume we just use the first user if not logged in for easy testing
        user = User.objects.first()
        if not user:
            user = User.objects.create(username="demo_user")
    else:
        user = request.user
        
    vehicle = Vehicle.objects.create(owner=user, **payload.dict())
    return vehicle

@api.get("/vehicles/{vehicle_id}", response=VehicleOut)
def get_vehicle(request, vehicle_id: int):
    return get_object_or_404(Vehicle, id=vehicle_id)

@api.get("/vehicles/{vehicle_id}/reminders", response=List[ReminderOut])
def list_reminders(request, vehicle_id: int):
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)
    return vehicle.reminders.all()

@api.post("/vehicles/{vehicle_id}/reminders", response=ReminderOut)
def create_reminder(request, vehicle_id: int, payload: ReminderIn):
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)
    reminder = MaintenanceReminder.objects.create(vehicle=vehicle, **payload.dict())
    return reminder

@api.post("/vehicles/{vehicle_id}/log", response=LogOut)
def add_reading(request, vehicle_id: int, payload: LogIn):
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)
    log = OdometerLog.objects.create(vehicle=vehicle, reading=payload.reading)
    return {
        "id": log.id,
        "reading": log.reading,
        "date": str(log.date)
    }
