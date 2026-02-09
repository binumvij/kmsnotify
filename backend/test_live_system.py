"""
Live System Test - Verifies both backend and frontend are running and connected
"""

import requests
import sys
import time
from datetime import datetime


def print_status(message, status):
    """Print formatted status message"""
    symbol = "✅" if status else "❌"
    print(f"{symbol} {message}")
    return status


def test_backend_health():
    """Test if backend is running and responding"""
    print("\n" + "=" * 60)
    print("BACKEND HEALTH CHECK")
    print("=" * 60)
    
    try:
        # Test basic connectivity
        response = requests.get("http://localhost:8000/api/health", timeout=5)
        print_status(f"Backend is running on port 8000", True)
        print_status(f"API responds with status {response.status_code}", True)
        return True
    except requests.exceptions.ConnectionError:
        print_status("Backend is NOT running on port 8000", False)
        print("   ⚠️  Please start the backend: python manage.py runserver")
        return False
    except Exception as e:
        print_status(f"Backend error: {e}", False)
        return False


def test_frontend_health():
    """Test if frontend is running"""
    print("\n" + "=" * 60)
    print("FRONTEND HEALTH CHECK")
    print("=" * 60)
    
    try:
        response = requests.get("http://localhost:5173", timeout=5)
        print_status(f"Frontend is running on port 5173", True)
        print_status(f"Frontend responds with status {response.status_code}", True)
        return True
    except requests.exceptions.ConnectionError:
        print_status("Frontend is NOT running on port 5173", False)
        print("   ⚠️  Please start the frontend: npm run dev")
        return False
    except Exception as e:
        print_status(f"Frontend error: {e}", False)
        return False


def test_api_endpoints():
    """Test critical API endpoints"""
    print("\n" + "=" * 60)
    print("API ENDPOINT TESTS")
    print("=" * 60)
    
    all_passed = True
    
    # Test 1: Register and get token
    try:
        username = f"live_test_user_{int(time.time())}"
        response = requests.post(
            "http://localhost:8000/api/auth/register",
            json={
                "username": username,
                "password": "SecurePass123!",
                "email": f"{username}@example.com",
                "first_name": "Live",
                "last_name": "Test",
            },
        )
        all_passed &= print_status(
            f"POST /api/auth/register - Status {response.status_code}",
            response.status_code == 200
        )
        if response.status_code == 200:
            access_token = response.json()["access"]
            headers = {"Authorization": f"Bearer {access_token}"}
        else:
            headers = {}
    except Exception as e:
        all_passed &= print_status(f"POST /api/auth/register - Error: {e}", False)
        headers = {}
    
    # Test 2: Get vehicles
    try:
        response = requests.get("http://localhost:8000/api/vehicles", headers=headers)
        all_passed &= print_status(
            f"GET /api/vehicles - Status {response.status_code}",
            response.status_code == 200
        )
    except Exception as e:
        all_passed &= print_status(f"GET /api/vehicles - Error: {e}", False)
    
    # Test 3: Create vehicle
    try:
        session = requests.Session()
        session.headers.update(headers)
        response = session.post(
            "http://localhost:8000/api/vehicles",
            json={
                "name": "Live Test Vehicle",
                "vehicle_type": "BIKE",
                "current_odometer": 1000
            }
        )
        all_passed &= print_status(
            f"POST /api/vehicles - Status {response.status_code}",
            response.status_code == 200
        )
        
        if response.status_code == 200:
            vehicle_id = response.json()['id']
            print(f"   Created vehicle with ID: {vehicle_id}")
            
            # Test 4: Create reminder
            response = session.post(
                f"http://localhost:8000/api/vehicles/{vehicle_id}/reminders",
                json={
                    "name": "Test Reminder",
                    "interval_km": 2000,
                    "last_performed_km": 1000
                }
            )
            all_passed &= print_status(
                f"POST /api/vehicles/{vehicle_id}/reminders - Status {response.status_code}",
                response.status_code == 200
            )
            
            # Test 5: Log odometer
            response = session.post(
                f"http://localhost:8000/api/vehicles/{vehicle_id}/log",
                json={"reading": 1500}
            )
            all_passed &= print_status(
                f"POST /api/vehicles/{vehicle_id}/log - Status {response.status_code}",
                response.status_code == 200
            )
            
    except Exception as e:
        all_passed &= print_status(f"API workflow test - Error: {e}", False)
    
    return all_passed


def test_cors():
    """Test CORS configuration"""
    print("\n" + "=" * 60)
    print("CORS CONFIGURATION TEST")
    print("=" * 60)
    
    try:
        response = requests.get(
            "http://localhost:8000/api/health",
            headers={"Origin": "http://localhost:5173"}
        )
        has_cors = "Access-Control-Allow-Origin" in response.headers
        print_status(
            "CORS headers present",
            has_cors
        )
        if has_cors:
            print(f"   Allowed origin: {response.headers.get('Access-Control-Allow-Origin')}")
        return has_cors
    except Exception as e:
        print_status(f"CORS test error: {e}", False)
        return False


def main():
    """Run all live system tests"""
    print("\n" + "=" * 60)
    print("KMS NOTIFY - LIVE SYSTEM TEST")
    print("=" * 60)
    print(f"Test started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = []
    
    # Run tests
    results.append(("Backend Health", test_backend_health()))
    results.append(("Frontend Health", test_frontend_health()))
    results.append(("API Endpoints", test_api_endpoints()))
    results.append(("CORS Configuration", test_cors()))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, status in results if status)
    total = len(results)
    
    for name, status in results:
        symbol = "✅" if status else "❌"
        print(f"{symbol} {name}")
    
    print(f"\nPassed: {passed}/{total}")
    print(f"Success Rate: {(passed/total*100):.1f}%")
    
    if passed == total:
        print("\n🎉 ALL LIVE TESTS PASSED! 🎉")
        print("\n✅ System is fully operational and ready to use!")
        print("   - Backend: http://localhost:8000")
        print("   - Frontend: http://localhost:5173")
        print("   - API Docs: http://localhost:8000/api/docs")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        print("\nPlease ensure both servers are running:")
        print("   Backend:  cd backend && python manage.py runserver")
        print("   Frontend: cd frontend && npm run dev")
        return 1


if __name__ == "__main__":
    sys.exit(main())
