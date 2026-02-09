"""
Main API for KMS Notify
Production-grade API with JWT authentication
"""

from ninja import NinjaAPI, Schema
from typing import List
from django.shortcuts import get_object_or_404
from .models import Vehicle, MaintenanceReminder, OdometerLog, VehicleNote
from .auth_backend import JWTAuth
from .auth_endpoints import auth_router

# Initialize API with documentation
api = NinjaAPI(
    title="KMS Notify API",
    version="2.0.0",
    description="Vehicle Maintenance Reminder System with JWT Authentication"
)

# Add authentication router
api.add_router("/auth", auth_router)

# Initialize JWT authentication
jwt_auth = JWTAuth()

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

class NoteIn(Schema):
    title: str
    content: str

class NoteOut(Schema):
    id: int
    title: str
    content: str
    created_at: str
    updated_at: str


# --- Vehicle Endpoints ---

@api.get("/vehicles", response=List[VehicleOut], auth=jwt_auth, tags=["Vehicles"])
def list_vehicles(request):
    """
    List all vehicles for authenticated user
    
    Requires: JWT authentication
    Returns: List of user's vehicles
    """
    return Vehicle.objects.filter(owner=request.auth)


@api.post("/vehicles", response=VehicleOut, auth=jwt_auth, tags=["Vehicles"])
def create_vehicle(request, payload: VehicleIn):
    """
    Create a new vehicle
    
    Requires: JWT authentication
    Returns: Created vehicle
    """
    vehicle = Vehicle.objects.create(owner=request.auth, **payload.dict())
    return vehicle


@api.get("/vehicles/{vehicle_id}", response=VehicleOut, auth=jwt_auth, tags=["Vehicles"])
def get_vehicle(request, vehicle_id: int):
    """
    Get vehicle details
    
    Requires: JWT authentication
    Returns: Vehicle details
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    return vehicle


@api.put("/vehicles/{vehicle_id}", response=VehicleOut, auth=jwt_auth, tags=["Vehicles"])
def update_vehicle(request, vehicle_id: int, payload: VehicleIn):
    """
    Update vehicle details
    
    Requires: JWT authentication
    Returns: Updated vehicle
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    for attr, value in payload.dict().items():
        setattr(vehicle, attr, value)
    vehicle.save()
    return vehicle


@api.delete("/vehicles/{vehicle_id}", auth=jwt_auth, tags=["Vehicles"])
def delete_vehicle(request, vehicle_id: int):
    """
    Delete a vehicle
    
    Requires: JWT authentication
    Returns: Success message
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    vehicle.delete()
    return {"success": True, "message": "Vehicle deleted successfully"}


# --- Reminder Endpoints ---

@api.get("/vehicles/{vehicle_id}/reminders", response=List[ReminderOut], auth=jwt_auth, tags=["Reminders"])
def list_reminders(request, vehicle_id: int):
    """
    List all reminders for a vehicle
    
    Requires: JWT authentication
    Returns: List of reminders
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    return vehicle.reminders.all()


@api.post("/vehicles/{vehicle_id}/reminders", response=ReminderOut, auth=jwt_auth, tags=["Reminders"])
def create_reminder(request, vehicle_id: int, payload: ReminderIn):
    """
    Create a new maintenance reminder
    
    Requires: JWT authentication
    Returns: Created reminder
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    reminder = MaintenanceReminder.objects.create(vehicle=vehicle, **payload.dict())
    return reminder


@api.get("/vehicles/{vehicle_id}/reminders/{reminder_id}", response=ReminderOut, auth=jwt_auth, tags=["Reminders"])
def get_reminder(request, vehicle_id: int, reminder_id: int):
    """
    Get reminder details
    
    Requires: JWT authentication
    Returns: Reminder details
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    reminder = get_object_or_404(MaintenanceReminder, id=reminder_id, vehicle=vehicle)
    return reminder


@api.put("/vehicles/{vehicle_id}/reminders/{reminder_id}", response=ReminderOut, auth=jwt_auth, tags=["Reminders"])
def update_reminder(request, vehicle_id: int, reminder_id: int, payload: ReminderIn):
    """
    Update a reminder
    
    Requires: JWT authentication
    Returns: Updated reminder
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    reminder = get_object_or_404(MaintenanceReminder, id=reminder_id, vehicle=vehicle)
    for attr, value in payload.dict().items():
        setattr(reminder, attr, value)
    reminder.save()
    return reminder


@api.delete("/vehicles/{vehicle_id}/reminders/{reminder_id}", auth=jwt_auth, tags=["Reminders"])
def delete_reminder(request, vehicle_id: int, reminder_id: int):
    """
    Delete a reminder
    
    Requires: JWT authentication
    Returns: Success message
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    reminder = get_object_or_404(MaintenanceReminder, id=reminder_id, vehicle=vehicle)
    reminder.delete()
    return {"success": True, "message": "Reminder deleted successfully"}


# --- Odometer Log Endpoints ---

@api.get("/vehicles/{vehicle_id}/logs", response=List[LogOut], auth=jwt_auth, tags=["Odometer Logs"])
def list_logs(request, vehicle_id: int):
    """
    List all odometer logs for a vehicle
    
    Requires: JWT authentication
    Returns: List of odometer logs
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    logs = vehicle.logs.all().order_by('-date')
    return [
        {
            "id": log.id,
            "reading": log.reading,
            "date": str(log.date)
        }
        for log in logs
    ]


@api.post("/vehicles/{vehicle_id}/log", response=LogOut, auth=jwt_auth, tags=["Odometer Logs"])
def add_reading(request, vehicle_id: int, payload: LogIn):
    """
    Add an odometer reading
    
    Requires: JWT authentication
    Returns: Created log entry
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    log = OdometerLog.objects.create(vehicle=vehicle, reading=payload.reading)
    return {
        "id": log.id,
        "reading": log.reading,
        "date": str(log.date)
    }


# --- Dashboard/Stats Endpoints ---

@api.get("/dashboard/stats", auth=jwt_auth, tags=["Dashboard"])
def get_dashboard_stats(request):
    """
    Get dashboard statistics for authenticated user
    
    Requires: JWT authentication
    Returns: Dashboard statistics
    """
    vehicles = Vehicle.objects.filter(owner=request.auth)
    total_vehicles = vehicles.count()
    
    # Count due reminders
    due_reminders = 0
    upcoming_reminders = 0
    
    for vehicle in vehicles:
        for reminder in vehicle.reminders.all():
            if vehicle.current_odometer >= reminder.next_due_km:
                due_reminders += 1
            elif vehicle.current_odometer >= reminder.next_due_km - 500:  # Within 500km
                upcoming_reminders += 1
    
    return {
        "total_vehicles": total_vehicles,
        "due_reminders": due_reminders,
        "upcoming_reminders": upcoming_reminders,
        "total_reminders": sum(v.reminders.count() for v in vehicles)
    }


@api.get("/dashboard/due-reminders", auth=jwt_auth, tags=["Dashboard"])
def get_due_reminders(request):
    """
    Get all due reminders for authenticated user
    
    Requires: JWT authentication
    Returns: List of due reminders with vehicle info
    """
    vehicles = Vehicle.objects.filter(owner=request.auth)
    due_reminders = []
    
    for vehicle in vehicles:
        for reminder in vehicle.reminders.all():
            if vehicle.current_odometer >= reminder.next_due_km:
                due_reminders.append({
                    "reminder_id": reminder.id,
                    "reminder_name": reminder.name,
                    "vehicle_id": vehicle.id,
                    "vehicle_name": vehicle.name,
                    "current_odometer": vehicle.current_odometer,
                    "next_due_km": reminder.next_due_km,
                    "overdue_by": vehicle.current_odometer - reminder.next_due_km
                })
    
    return due_reminders


# --- Notes Endpoints ---

@api.get("/vehicles/{vehicle_id}/notes", response=List[NoteOut], auth=jwt_auth, tags=["Notes"])
def list_notes(request, vehicle_id: int):
    """
    Get all notes for a vehicle
    
    Requires: JWT authentication
    Returns: List of notes
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    notes = vehicle.notes.all()
    return [
        {
            "id": note.id,
            "title": note.title,
            "content": note.content,
            "created_at": note.created_at.isoformat(),
            "updated_at": note.updated_at.isoformat()
        }
        for note in notes
    ]


@api.post("/vehicles/{vehicle_id}/notes", response=NoteOut, auth=jwt_auth, tags=["Notes"])
def create_note(request, vehicle_id: int, payload: NoteIn):
    """
    Create a new note for a vehicle
    
    Requires: JWT authentication
    Returns: Created note
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    note = VehicleNote.objects.create(
        vehicle=vehicle,
        title=payload.title,
        content=payload.content
    )
    return {
        "id": note.id,
        "title": note.title,
        "content": note.content,
        "created_at": note.created_at.isoformat(),
        "updated_at": note.updated_at.isoformat()
    }


@api.put("/vehicles/{vehicle_id}/notes/{note_id}", response=NoteOut, auth=jwt_auth, tags=["Notes"])
def update_note(request, vehicle_id: int, note_id: int, payload: NoteIn):
    """
    Update a note
    
    Requires: JWT authentication
    Returns: Updated note
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    note = get_object_or_404(VehicleNote, id=note_id, vehicle=vehicle)
    note.title = payload.title
    note.content = payload.content
    note.save()
    return {
        "id": note.id,
        "title": note.title,
        "content": note.content,
        "created_at": note.created_at.isoformat(),
        "updated_at": note.updated_at.isoformat()
    }


@api.delete("/vehicles/{vehicle_id}/notes/{note_id}", auth=jwt_auth, tags=["Notes"])
def delete_note(request, vehicle_id: int, note_id: int):
    """
    Delete a note
    
    Requires: JWT authentication
    Returns: Success message
    """
    vehicle = get_object_or_404(Vehicle, id=vehicle_id, owner=request.auth)
    note = get_object_or_404(VehicleNote, id=note_id, vehicle=vehicle)
    note.delete()
    return {"success": True, "message": "Note deleted successfully"}


# --- Health Check (No Auth Required) ---

@api.get("/health", tags=["System"])
def health_check(request):
    """
    API health check endpoint
    
    No authentication required
    Returns: API status
    """
    return {
        "status": "healthy",
        "version": "2.0.0",
        "authentication": "JWT"
    }
