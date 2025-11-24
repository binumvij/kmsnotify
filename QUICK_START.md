# 🚀 Quick Start Guide - JWT Authentication

## For Frontend Developers

### 1. Register a New User

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "SecurePass123!",
    "email": "john@example.com"
  }'
```

**Response:**
```json
{
  "access": "eyJhbGc...",
  "refresh": "eyJhbGc...",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com"
  }
}
```

### 2. Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "SecurePass123!"
  }'
```

### 3. Use Access Token

```bash
curl -X GET http://localhost:8000/api/vehicles \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 4. Refresh Token

```bash
curl -X POST http://localhost:8000/api/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "YOUR_REFRESH_TOKEN"
  }'
```

---

## JavaScript/React Example

```javascript
// 1. Register/Login
const auth = async (username, password) => {
  const response = await fetch('http://localhost:8000/api/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password })
  });
  
  const data = await response.json();
  localStorage.setItem('access_token', data.access);
  localStorage.setItem('refresh_token', data.refresh);
  return data;
};

// 2. Create API client with auto-token
const apiClient = {
  async request(url, options = {}) {
    const token = localStorage.getItem('access_token');
    const response = await fetch(`http://localhost:8000${url}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
        ...options.headers
      }
    });
    
    // Auto-refresh on 401
    if (response.status === 401) {
      const refreshed = await this.refreshToken();
      if (refreshed) {
        return this.request(url, options); // Retry
      }
    }
    
    return response.json();
  },
  
  async refreshToken() {
    const refresh = localStorage.getItem('refresh_token');
    const response = await fetch('http://localhost:8000/api/auth/refresh', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh })
    });
    
    if (response.ok) {
      const data = await response.json();
      localStorage.setItem('access_token', data.access);
      return true;
    }
    return false;
  }
};

// 3. Use the API
const vehicles = await apiClient.request('/api/vehicles');
const newVehicle = await apiClient.request('/api/vehicles', {
  method: 'POST',
  body: JSON.stringify({
    name: 'Honda CB350',
    vehicle_type: 'BIKE',
    current_odometer: 5000
  })
});
```

---

## Python Example

```python
import requests

class KMSNotifyClient:
    def __init__(self, base_url='http://localhost:8000'):
        self.base_url = base_url
        self.access_token = None
        self.refresh_token = None
    
    def register(self, username, password, email=''):
        response = requests.post(f'{self.base_url}/api/auth/register', json={
            'username': username,
            'password': password,
            'email': email
        })
        data = response.json()
        self.access_token = data['access']
        self.refresh_token = data['refresh']
        return data
    
    def login(self, username, password):
        response = requests.post(f'{self.base_url}/api/auth/login', json={
            'username': username,
            'password': password
        })
        data = response.json()
        self.access_token = data['access']
        self.refresh_token = data['refresh']
        return data
    
    def _get_headers(self):
        return {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
    
    def get_vehicles(self):
        response = requests.get(
            f'{self.base_url}/api/vehicles',
            headers=self._get_headers()
        )
        return response.json()
    
    def create_vehicle(self, name, vehicle_type='BIKE', current_odometer=0):
        response = requests.post(
            f'{self.base_url}/api/vehicles',
            json={
                'name': name,
                'vehicle_type': vehicle_type,
                'current_odometer': current_odometer
            },
            headers=self._get_headers()
        )
        return response.json()

# Usage
client = KMSNotifyClient()
client.login('john_doe', 'SecurePass123!')
vehicles = client.get_vehicles()
```

---

## Mobile (React Native) Example

```javascript
import AsyncStorage from '@react-native-async-storage/async-storage';

class AuthService {
  static async login(username, password) {
    const response = await fetch('http://localhost:8000/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    });
    
    const data = await response.json();
    await AsyncStorage.setItem('access_token', data.access);
    await AsyncStorage.setItem('refresh_token', data.refresh);
    return data;
  }
  
  static async getAccessToken() {
    return await AsyncStorage.getItem('access_token');
  }
  
  static async apiRequest(url, options = {}) {
    const token = await this.getAccessToken();
    return fetch(`http://localhost:8000${url}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
        ...options.headers
      }
    });
  }
}

// Usage
await AuthService.login('john_doe', 'SecurePass123!');
const response = await AuthService.apiRequest('/api/vehicles');
const vehicles = await response.json();
```

---

## Important Notes

### Token Lifetimes
- **Access Token:** 60 minutes
- **Refresh Token:** 7 days

### When to Refresh
- Refresh access token when you get a 401 response
- Or refresh proactively before expiration

### Security Best Practices
1. **Never** store tokens in localStorage on web (use httpOnly cookies in production)
2. **Always** use HTTPS in production
3. **Never** log tokens
4. **Always** validate tokens server-side
5. **Implement** token refresh logic

### Rate Limits
- Registration: 5 per hour
- Login: 10 per minute
- Token refresh: 20 per minute

---

## Testing

Run the comprehensive test suite:

```bash
cd backend
.\venv\Scripts\Activate.ps1
python test_jwt_auth.py
```

Expected output: **16/16 tests passed** ✅

---

## Documentation

- **Full API Docs:** `API_DOCUMENTATION.md`
- **Interactive Docs:** http://localhost:8000/api/docs
- **Implementation Details:** `AUTHENTICATION_IMPLEMENTATION_COMPLETE.md`

---

## Support

For issues or questions:
1. Check the API documentation
2. Review the test file for examples
3. Check server logs in `backend/logs/django.log`

---

**Quick Start Guide**  
**Version:** 2.0.0  
**Last Updated:** November 20, 2025
