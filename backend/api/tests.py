import json
import re
from urllib.parse import quote

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase, override_settings
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Vehicle, MaintenanceReminder, OdometerLog, VehicleNote


def _auth_headers(token: str):
    return {"HTTP_AUTHORIZATION": f"Bearer {token}"}


def _post_json(client, url, payload, headers=None):
    headers = headers or {}
    return client.post(
        url,
        data=json.dumps(payload),
        content_type="application/json",
        **headers,
    )


def _put_json(client, url, payload, headers=None):
    headers = headers or {}
    return client.put(
        url,
        data=json.dumps(payload),
        content_type="application/json",
        **headers,
    )


@override_settings(RATELIMIT_ENABLE=False)
class HealthCheckTests(TestCase):
    def test_health_check(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "healthy")


@override_settings(RATELIMIT_ENABLE=False)
class AuthEndpointTests(TestCase):
    def setUp(self):
        self.password = "SecurePass123!"
        self.user = User.objects.create_user(
            username="testuser",
            password=self.password,
            email="testuser@example.com",
        )

    def test_register_and_login(self):
        register_payload = {
            "username": "newuser",
            "password": "NewPass123!",
            "email": "newuser@example.com",
            "first_name": "New",
            "last_name": "User",
        }
        response = _post_json(self.client, "/api/auth/register", register_payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("access", data)
        self.assertIn("refresh", data)
        self.assertEqual(data["user"]["username"], "newuser")

        login_payload = {
            "username": "newuser",
            "password": "NewPass123!",
        }
        response = _post_json(self.client, "/api/auth/login", login_payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("access", data)
        self.assertIn("refresh", data)

    def test_login_invalid_password(self):
        response = _post_json(
            self.client,
            "/api/auth/login",
            {"username": "testuser", "password": "wrongpass"},
        )
        self.assertEqual(response.status_code, 401)

    def test_me_refresh_verify_and_logout(self):
        refresh = RefreshToken.for_user(self.user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)

        response = self.client.get("/api/auth/me", **_auth_headers(access_token))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["username"], "testuser")

        response = _post_json(
            self.client,
            "/api/auth/refresh",
            {"refresh": refresh_token},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.json())

        response = self.client.post("/api/auth/verify-token", **_auth_headers(access_token))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])

        response = _post_json(
            self.client,
            "/api/auth/logout",
            {"refresh": refresh_token},
        )
        self.assertEqual(response.status_code, 200)

        # Refresh with blacklisted token should fail
        response = _post_json(
            self.client,
            "/api/auth/refresh",
            {"refresh": refresh_token},
        )
        self.assertEqual(response.status_code, 401)

    def test_change_password(self):
        refresh = RefreshToken.for_user(self.user)
        access_token = str(refresh.access_token)

        bad_payload = {"old_password": "wrongpass", "new_password": "NewPass456!"}
        response = _post_json(
            self.client,
            "/api/auth/change-password",
            bad_payload,
            headers=_auth_headers(access_token),
        )
        self.assertEqual(response.status_code, 400)

        good_payload = {"old_password": self.password, "new_password": "NewPass456!"}
        response = _post_json(
            self.client,
            "/api/auth/change-password",
            good_payload,
            headers=_auth_headers(access_token),
        )
        self.assertEqual(response.status_code, 200)

        # Login with new password
        response = _post_json(
            self.client,
            "/api/auth/login",
            {"username": "testuser", "password": "NewPass456!"},
        )
        self.assertEqual(response.status_code, 200)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_password_reset_flow(self):
        response = _post_json(
            self.client,
            "/api/auth/password-reset",
            {"email": "testuser@example.com"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)

        message = mail.outbox[0].body
        link_line = next(line for line in message.splitlines() if "reset-password" in line)
        match = re.search(r"/reset-password/([^/]+)/([^/]+)$", link_line.strip())
        self.assertIsNotNone(match)
        uid, token = match.group(1), match.group(2)

        response = _post_json(
            self.client,
            "/api/auth/password-reset/confirm",
            {"uid": uid, "token": token, "new_password": "ResetPass789!"},
        )
        self.assertEqual(response.status_code, 200)

        # Login with new password
        response = _post_json(
            self.client,
            "/api/auth/login",
            {"username": "testuser", "password": "ResetPass789!"},
        )
        self.assertEqual(response.status_code, 200)

    def test_check_username_and_email(self):
        response = self.client.get("/api/auth/check-username/testuser")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["data"]["available"])

        email_path = quote("testuser@example.com")
        response = self.client.get(f"/api/auth/check-email/{email_path}")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["data"]["available"])


@override_settings(RATELIMIT_ENABLE=False)
class AuthenticatedApiTests(TestCase):
    def setUp(self):
        self.password = "SecurePass123!"
        self.user = User.objects.create_user(
            username="apiuser",
            password=self.password,
            email="apiuser@example.com",
        )
        self.access_token = str(RefreshToken.for_user(self.user).access_token)
        self.headers = _auth_headers(self.access_token)

    def test_auth_required(self):
        response = self.client.get("/api/vehicles")
        self.assertEqual(response.status_code, 401)

    def test_vehicle_crud(self):
        payload = {"name": "My Bike", "vehicle_type": "BIKE", "current_odometer": 500}
        response = _post_json(self.client, "/api/vehicles", payload, headers=self.headers)
        self.assertEqual(response.status_code, 200)
        vehicle_id = response.json()["id"]

        response = self.client.get("/api/vehicles", **self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

        response = self.client.get(f"/api/vehicles/{vehicle_id}", **self.headers)
        self.assertEqual(response.status_code, 200)

        update_payload = {"name": "My Bike 2", "vehicle_type": "CAR", "current_odometer": 750}
        response = _put_json(
            self.client,
            f"/api/vehicles/{vehicle_id}",
            update_payload,
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["name"], "My Bike 2")

        response = self.client.delete(f"/api/vehicles/{vehicle_id}", **self.headers)
        self.assertEqual(response.status_code, 200)

        response = self.client.get(f"/api/vehicles/{vehicle_id}", **self.headers)
        self.assertEqual(response.status_code, 404)

    def test_vehicle_access_control(self):
        other_user = User.objects.create_user(username="other", password="OtherPass123!")
        vehicle = Vehicle.objects.create(owner=other_user, name="Other Bike", current_odometer=100)

        response = self.client.get(f"/api/vehicles/{vehicle.id}", **self.headers)
        self.assertEqual(response.status_code, 404)

    def test_reminders_and_logs(self):
        vehicle = Vehicle.objects.create(owner=self.user, name="Bike", current_odometer=1000)

        reminder_payload = {"name": "Oil Change", "interval_km": 2000, "last_performed_km": 1000}
        response = _post_json(
            self.client,
            f"/api/vehicles/{vehicle.id}/reminders",
            reminder_payload,
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        reminder_id = response.json()["id"]
        self.assertEqual(response.json()["next_due_km"], 3000)

        response = self.client.get(f"/api/vehicles/{vehicle.id}/reminders", **self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()[0]["is_due"])

        vehicle.current_odometer = 3000
        vehicle.save()
        response = self.client.get(f"/api/vehicles/{vehicle.id}/reminders", **self.headers)
        self.assertTrue(response.json()[0]["is_due"])

        update_payload = {"name": "Oil Change+", "interval_km": 2500, "last_performed_km": 2000}
        response = _put_json(
            self.client,
            f"/api/vehicles/{vehicle.id}/reminders/{reminder_id}",
            update_payload,
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["next_due_km"], 4500)

        log_payload = {"reading": 3200}
        response = _post_json(
            self.client,
            f"/api/vehicles/{vehicle.id}/log",
            log_payload,
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)

        response = self.client.get(f"/api/vehicles/{vehicle.id}/logs", **self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["reading"], 3200)

        response = self.client.delete(
            f"/api/vehicles/{vehicle.id}/reminders/{reminder_id}",
            **self.headers,
        )
        self.assertEqual(response.status_code, 200)

    def test_notes_crud(self):
        vehicle = Vehicle.objects.create(owner=self.user, name="Bike", current_odometer=1000)

        note_payload = {"title": "Note 1", "content": "First note"}
        response = _post_json(
            self.client,
            f"/api/vehicles/{vehicle.id}/notes",
            note_payload,
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        note_id = response.json()["id"]

        response = self.client.get(f"/api/vehicles/{vehicle.id}/notes", **self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

        update_payload = {"title": "Note 1 updated", "content": "Updated"}
        response = _put_json(
            self.client,
            f"/api/vehicles/{vehicle.id}/notes/{note_id}",
            update_payload,
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["title"], "Note 1 updated")

        response = self.client.delete(
            f"/api/vehicles/{vehicle.id}/notes/{note_id}",
            **self.headers,
        )
        self.assertEqual(response.status_code, 200)

    def test_dashboard_stats_and_due_reminders(self):
        vehicle_due = Vehicle.objects.create(owner=self.user, name="Bike", current_odometer=3000)
        vehicle_upcoming = Vehicle.objects.create(owner=self.user, name="Car", current_odometer=2600)

        MaintenanceReminder.objects.create(
            vehicle=vehicle_due,
            name="Oil Change",
            interval_km=2000,
            last_performed_km=1000,
        )
        MaintenanceReminder.objects.create(
            vehicle=vehicle_upcoming,
            name="Tire Rotation",
            interval_km=2000,
            last_performed_km=1000,
        )

        response = self.client.get("/api/dashboard/stats", **self.headers)
        self.assertEqual(response.status_code, 200)
        stats = response.json()
        self.assertEqual(stats["total_vehicles"], 2)
        self.assertEqual(stats["total_reminders"], 2)
        self.assertEqual(stats["due_reminders"], 1)
        self.assertEqual(stats["upcoming_reminders"], 1)

        response = self.client.get("/api/dashboard/due-reminders", **self.headers)
        self.assertEqual(response.status_code, 200)
        due = response.json()
        self.assertEqual(len(due), 1)
        self.assertEqual(due[0]["vehicle_name"], "Bike")
