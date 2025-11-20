import requests
import json

BASE_URL = "http://127.0.0.1:8000/api"

def run_tests():
    session = requests.Session()
    
    print("--- 1. Testing Auth ---")
    # Login (Simulated)
    resp = session.post(f"{BASE_URL}/auth/login", params={"username": "test_user"})
    assert resp.status_code == 200
    print("Login successful:", resp.json())
    
    print("\n--- 2. Testing Vehicle Creation ---")
    vehicle_data = {
        "name": "Test Bike",
        "vehicle_type": "BIKE",
        "current_odometer": 1000
    }
    resp = session.post(f"{BASE_URL}/vehicles", json=vehicle_data)
    assert resp.status_code == 200
    vehicle = resp.json()
    print("Vehicle created:", vehicle)
    vehicle_id = vehicle['id']
    
    print("\n--- 3. Testing Reminder Creation ---")
    reminder_data = {
        "name": "Oil Change",
        "interval_km": 2000,
        "last_performed_km": 1000
    }
    # Next due should be 1000 + 2000 = 3000
    resp = session.post(f"{BASE_URL}/vehicles/{vehicle_id}/reminders", json=reminder_data)
    assert resp.status_code == 200
    reminder = resp.json()
    print("Reminder created:", reminder)
    assert reminder['next_due_km'] == 3000
    assert reminder['is_due'] == False
    
    print("\n--- 4. Testing Odometer Log (Update) ---")
    # Log reading: 1500 (Not due yet)
    log_data = {"reading": 1500}
    resp = session.post(f"{BASE_URL}/vehicles/{vehicle_id}/log", json=log_data)
    assert resp.status_code == 200
    print("Log added:", resp.json())
    
    # Verify vehicle updated
    resp = session.get(f"{BASE_URL}/vehicles/{vehicle_id}")
    vehicle = resp.json()
    assert vehicle['current_odometer'] == 1500
    print("Vehicle odometer updated verified:", vehicle['current_odometer'])
    
    # Verify reminder still not due
    resp = session.get(f"{BASE_URL}/vehicles/{vehicle_id}/reminders")
    reminders = resp.json()
    assert reminders[0]['is_due'] == False
    print("Reminder status verified (Not Due)")
    
    print("\n--- 5. Testing Odometer Log (Trigger Due) ---")
    # Log reading: 3100 (Due now, > 3000)
    log_data = {"reading": 3100}
    resp = session.post(f"{BASE_URL}/vehicles/{vehicle_id}/log", json=log_data)
    assert resp.status_code == 200
    
    # Verify reminder IS due
    resp = session.get(f"{BASE_URL}/vehicles/{vehicle_id}/reminders")
    reminders = resp.json()
    assert reminders[0]['is_due'] == True
    print("Reminder status verified (IS DUE!)")
    
    print("\n--- ALL TESTS PASSED ---")

if __name__ == "__main__":
    try:
        run_tests()
    except AssertionError as e:
        print("TEST FAILED")
        raise e
    except Exception as e:
        print(f"An error occurred: {e}")
