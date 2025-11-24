# KMS Notify API Documentation
## Production-Grade JWT Authentication API

**Version:** 2.0.0  
**Base URL:** `http://localhost:8000/api`  
**Authentication:** JWT (JSON Web Tokens)

---

## Table of Contents

1. [Authentication](#authentication)
2. [Vehicles](#vehicles)
3. [Reminders](#reminders)
4. [Odometer Logs](#odometer-logs)
5. [Dashboard](#dashboard)
6. [Error Handling](#error-handling)
7. [Rate Limiting](#rate-limiting)

---

## Authentication

All endpoints except `/auth/*` and `/health` require JWT authentication.

### Headers

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

### Token Lifetimes

- **Access Token:** 60 minutes
- **Refresh Token:** 7 days

---

## Authentication Endpoints

### 1. Register

Create a new user account.

**Endpoint:** `POST /api/auth/register`  
**Rate Limit:** 5 requests per hour per IP  
**Authentication:** Not required

**Request Body:**
```json
{
  "username": "string (required, 3-150 chars, alphanumeric + _ -)",
  "password": "string (required, min 8 chars)",
  "email": "string (optional)",
  "first_name": "string (optional)",
  "last_name": "string (optional)"
}
```

**Success Response (200):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "date_joined": "2025-11-20T14:45:00Z",
    "is_active": true
  }
}
```

**Error Response (400):**
```json
{
  "success": false,
  "error": "Username already taken"
}
```

---

### 2. Login

Authenticate with username and password.

**Endpoint:** `POST /api/auth/login`  
**Rate Limit:** 10 requests per minute per IP  
**Authentication:** Not required

**Request Body:**
```json
{
  "username": "john_doe",
  "password": "securepassword123"
}
```

**Success Response (200):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "date_joined": "2025-11-20T14:45:00Z",
    "is_active": true
  }
}
```

**Error Response (401):**
```json
{
  "success": false,
  "error": "Invalid username or password"
}
```

---

### 3. Refresh Token

Get a new access token using refresh token.

**Endpoint:** `POST /api/auth/refresh`  
**Rate Limit:** 20 requests per minute per IP  
**Authentication:** Not required

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Success Response (200):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Error Response (401):**
```json
{
  "success": false,
  "error": "Invalid or expired refresh token"
}
```

---

### 4. Logout

Blacklist refresh token (logout).

**Endpoint:** `POST /api/auth/logout`  
**Authentication:** Not required (but should send refresh token)

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

---

### 5. Get Current User

Get authenticated user profile.

**Endpoint:** `GET /api/auth/me`  
**Authentication:** Required (JWT)

**Success Response (200):**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "date_joined": "2025-11-20T14:45:00Z",
  "is_active": true
}
```

---

### 6. Change Password

Change user password.

**Endpoint:** `POST /api/auth/change-password`  
**Rate Limit:** 5 requests per hour per user  
**Authentication:** Required (JWT)

**Request Body:**
```json
{
  "old_password": "currentpassword",
  "new_password": "newsecurepassword123"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "Password changed successfully"
}
```

---

### 7. Verify Token

Check if JWT token is valid.

**Endpoint:** `POST /api/auth/verify-token`  
**Authentication:** Required (JWT)

**Success Response (200):**
```json
{
  "success": true,
  "message": "Token is valid",
  "data": {
    "user_id": 1,
    "username": "john_doe"
  }
}
```

---

### 8. Check Username Availability

Check if username is available.

**Endpoint:** `GET /api/auth/check-username/{username}`  
**Authentication:** Not required

**Success Response (200):**
```json
{
  "success": true,
  "message": "Available",
  "data": {
    "available": true,
    "username": "john_doe"
  }
}
```

---

### 9. Check Email Availability

Check if email is available.

**Endpoint:** `GET /api/auth/check-email/{email}`  
**Authentication:** Not required

**Success Response (200):**
```json
{
  "success": true,
  "message": "Available",
  "data": {
    "available": true,
    "email": "john@example.com"
  }
}
```

---

## Vehicles

### 1. List Vehicles

Get all vehicles for authenticated user.

**Endpoint:** `GET /api/vehicles`  
**Authentication:** Required (JWT)

**Success Response (200):**
```json
[
  {
    "id": 1,
    "name": "Honda CB350",
    "vehicle_type": "BIKE",
    "current_odometer": 5000,
    "owner": {
      "username": "john_doe",
      "email": "john@example.com"
    }
  }
]
```

---

### 2. Create Vehicle

Create a new vehicle.

**Endpoint:** `POST /api/vehicles`  
**Authentication:** Required (JWT)

**Request Body:**
```json
{
  "name": "Honda CB350",
  "vehicle_type": "BIKE",
  "current_odometer": 5000
}
```

**Vehicle Types:** `BIKE`, `CAR`, `OTHER`

**Success Response (200):**
```json
{
  "id": 1,
  "name": "Honda CB350",
  "vehicle_type": "BIKE",
  "current_odometer": 5000,
  "owner": {
    "username": "john_doe",
    "email": "john@example.com"
  }
}
```

---

### 3. Get Vehicle

Get vehicle details.

**Endpoint:** `GET /api/vehicles/{vehicle_id}`  
**Authentication:** Required (JWT)

**Success Response (200):**
```json
{
  "id": 1,
  "name": "Honda CB350",
  "vehicle_type": "BIKE",
  "current_odometer": 5000,
  "owner": {
    "username": "john_doe",
    "email": "john@example.com"
  }
}
```

---

### 4. Update Vehicle

Update vehicle details.

**Endpoint:** `PUT /api/vehicles/{vehicle_id}`  
**Authentication:** Required (JWT)

**Request Body:**
```json
{
  "name": "Honda CB350 Updated",
  "vehicle_type": "BIKE",
  "current_odometer": 5500
}
```

**Success Response (200):**
```json
{
  "id": 1,
  "name": "Honda CB350 Updated",
  "vehicle_type": "BIKE",
  "current_odometer": 5500,
  "owner": {
    "username": "john_doe",
    "email": "john@example.com"
  }
}
```

---

### 5. Delete Vehicle

Delete a vehicle.

**Endpoint:** `DELETE /api/vehicles/{vehicle_id}`  
**Authentication:** Required (JWT)

**Success Response (200):**
```json
{
  "success": true,
  "message": "Vehicle deleted successfully"
}
```

---

## Reminders

### 1. List Reminders

Get all reminders for a vehicle.

**Endpoint:** `GET /api/vehicles/{vehicle_id}/reminders`  
**Authentication:** Required (JWT)

**Success Response (200):**
```json
[
  {
    "id": 1,
    "name": "Oil Change",
    "interval_km": 2000,
    "last_performed_km": 3000,
    "next_due_km": 5000,
    "is_due": true
  }
]
```

---

### 2. Create Reminder

Create a new maintenance reminder.

**Endpoint:** `POST /api/vehicles/{vehicle_id}/reminders`  
**Authentication:** Required (JWT)

**Request Body:**
```json
{
  "name": "Oil Change",
  "interval_km": 2000,
  "last_performed_km": 3000
}
```

**Success Response (200):**
```json
{
  "id": 1,
  "name": "Oil Change",
  "interval_km": 2000,
  "last_performed_km": 3000,
  "next_due_km": 5000,
  "is_due": false
}
```

---

### 3. Get Reminder

Get reminder details.

**Endpoint:** `GET /api/vehicles/{vehicle_id}/reminders/{reminder_id}`  
**Authentication:** Required (JWT)

---

### 4. Update Reminder

Update a reminder.

**Endpoint:** `PUT /api/vehicles/{vehicle_id}/reminders/{reminder_id}`  
**Authentication:** Required (JWT)

---

### 5. Delete Reminder

Delete a reminder.

**Endpoint:** `DELETE /api/vehicles/{vehicle_id}/reminders/{reminder_id}`  
**Authentication:** Required (JWT)

---

## Odometer Logs

### 1. List Logs

Get all odometer logs for a vehicle.

**Endpoint:** `GET /api/vehicles/{vehicle_id}/logs`  
**Authentication:** Required (JWT)

**Success Response (200):**
```json
[
  {
    "id": 1,
    "reading": 5500,
    "date": "2025-11-20"
  }
]
```

---

### 2. Add Odometer Reading

Log a new odometer reading.

**Endpoint:** `POST /api/vehicles/{vehicle_id}/log`  
**Authentication:** Required (JWT)

**Request Body:**
```json
{
  "reading": 5500
}
```

**Success Response (200):**
```json
{
  "id": 1,
  "reading": 5500,
  "date": "2025-11-20"
}
```

---

## Dashboard

### 1. Get Dashboard Stats

Get statistics for authenticated user.

**Endpoint:** `GET /api/dashboard/stats`  
**Authentication:** Required (JWT)

**Success Response (200):**
```json
{
  "total_vehicles": 3,
  "due_reminders": 2,
  "upcoming_reminders": 1,
  "total_reminders": 8
}
```

---

### 2. Get Due Reminders

Get all due reminders with vehicle info.

**Endpoint:** `GET /api/dashboard/due-reminders`  
**Authentication:** Required (JWT)

**Success Response (200):**
```json
[
  {
    "reminder_id": 1,
    "reminder_name": "Oil Change",
    "vehicle_id": 1,
    "vehicle_name": "Honda CB350",
    "current_odometer": 5500,
    "next_due_km": 5000,
    "overdue_by": 500
  }
]
```

---

## System

### Health Check

Check API status.

**Endpoint:** `GET /api/health`  
**Authentication:** Not required

**Success Response (200):**
```json
{
  "status": "healthy",
  "version": "2.0.0",
  "authentication": "JWT"
}
```

---

## Error Handling

### Standard Error Response

```json
{
  "success": false,
  "error": "Error message here",
  "details": {
    "field": "Additional error details"
  }
}
```

### HTTP Status Codes

- `200` - Success
- `400` - Bad Request (validation error)
- `401` - Unauthorized (authentication required or failed)
- `403` - Forbidden (authenticated but not authorized)
- `404` - Not Found
- `429` - Too Many Requests (rate limit exceeded)
- `500` - Internal Server Error

---

## Rate Limiting

Rate limits are applied per IP address or per user (when authenticated).

| Endpoint | Limit |
|----------|-------|
| `/auth/register` | 5 per hour |
| `/auth/login` | 10 per minute |
| `/auth/refresh` | 20 per minute |
| `/auth/change-password` | 5 per hour |

When rate limit is exceeded, you'll receive a `429 Too Many Requests` response.

---

## Example Usage

### JavaScript (Fetch API)

```javascript
// Register
const response = await fetch('http://localhost:8000/api/auth/register', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    username: 'john_doe',
    password: 'securepassword123',
    email: 'john@example.com'
  })
});

const data = await response.json();
const accessToken = data.access;
const refreshToken = data.refresh;

// Use access token for authenticated requests
const vehiclesResponse = await fetch('http://localhost:8000/api/vehicles', {
  headers: {
    'Authorization': `Bearer ${accessToken}`,
    'Content-Type': 'application/json',
  }
});

const vehicles = await vehiclesResponse.json();
```

### Python (requests)

```python
import requests

# Register
response = requests.post('http://localhost:8000/api/auth/register', json={
    'username': 'john_doe',
    'password': 'securepassword123',
    'email': 'john@example.com'
})

data = response.json()
access_token = data['access']
refresh_token = data['refresh']

# Use access token
headers = {
    'Authorization': f'Bearer {access_token}',
    'Content-Type': 'application/json'
}

vehicles = requests.get('http://localhost:8000/api/vehicles', headers=headers)
print(vehicles.json())
```

### cURL

```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"john_doe","password":"securepassword123","email":"john@example.com"}'

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"john_doe","password":"securepassword123"}'

# Get vehicles (replace TOKEN with your access token)
curl -X GET http://localhost:8000/api/vehicles \
  -H "Authorization: Bearer TOKEN"
```

---

## Interactive API Documentation

Visit `http://localhost:8000/api/docs` for interactive Swagger/OpenAPI documentation.

---

**Last Updated:** November 20, 2025  
**API Version:** 2.0.0  
**Authentication:** JWT (Production-Grade)
