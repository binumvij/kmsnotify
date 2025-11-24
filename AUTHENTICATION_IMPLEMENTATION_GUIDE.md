# Quick Guide: Implementing Proper Authentication

## 🚀 Step-by-Step Implementation

This guide shows how to upgrade from the current demo authentication to production-ready authentication.

---

## Phase 1: Add Password Authentication (2 hours)

### Step 1: Update Backend Login Endpoint

**File:** `backend/api/api.py`

Replace the current login function with:

```python
from django.contrib.auth import authenticate, login, logout
from ninja import Schema

class LoginSchema(Schema):
    username: str
    password: str

class RegisterSchema(Schema):
    username: str
    password: str
    email: str = ""

@api.post("/auth/login")
def login_user(request, payload: LoginSchema):
    """
    Authenticate user with username and password
    """
    user = authenticate(
        request, 
        username=payload.username, 
        password=payload.password
    )
    
    if user is not None:
        login(request, user)
        return {
            "success": True, 
            "username": user.username,
            "email": user.email
        }
    else:
        return api.create_response(
            request,
            {"success": False, "error": "Invalid username or password"},
            status=401
        )
```

### Step 2: Add Registration Endpoint

Add this to `backend/api/api.py`:

```python
@api.post("/auth/register")
def register_user(request, payload: RegisterSchema):
    """
    Register a new user
    """
    # Check if username already exists
    if User.objects.filter(username=payload.username).exists():
        return api.create_response(
            request,
            {"success": False, "error": "Username already taken"},
            status=400
        )
    
    # Check if email already exists (if provided)
    if payload.email and User.objects.filter(email=payload.email).exists():
        return api.create_response(
            request,
            {"success": False, "error": "Email already registered"},
            status=400
        )
    
    # Create user (password is automatically hashed by Django)
    user = User.objects.create_user(
        username=payload.username,
        email=payload.email,
        password=payload.password
    )
    
    # Auto-login after registration
    login(request, user)
    
    return {
        "success": True, 
        "username": user.username,
        "message": "Registration successful"
    }
```

### Step 3: Add Logout Endpoint

Add this to `backend/api/api.py`:

```python
@api.post("/auth/logout")
def logout_user(request):
    """
    Logout current user
    """
    logout(request)
    return {"success": True, "message": "Logged out successfully"}

@api.get("/auth/me")
def get_current_user(request):
    """
    Get current authenticated user info
    """
    if request.user.is_authenticated:
        return {
            "authenticated": True,
            "username": request.user.username,
            "email": request.user.email
        }
    else:
        return api.create_response(
            request,
            {"authenticated": False},
            status=401
        )
```

---

## Phase 2: Update Frontend (2 hours)

### Step 1: Update Login Page

**File:** `frontend/src/pages/Login.jsx`

```javascript
import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { loginUser } from '../api/endpoints';
import { Car } from 'lucide-react';

export default function Login() {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');
        
        try {
            const response = await loginUser(username, password);
            if (response.success) {
                // Store user info in localStorage
                localStorage.setItem('user', JSON.stringify({
                    username: response.username,
                    email: response.email
                }));
                navigate('/dashboard');
            } else {
                setError(response.error || 'Login failed');
            }
        } catch (error) {
            console.error("Login failed", error);
            setError("Login failed. Please check your credentials.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex items-center justify-center bg-background p-4">
            <div className="w-full max-w-md space-y-8">
                <div className="text-center">
                    <div className="mx-auto h-16 w-16 bg-primary/20 rounded-2xl flex items-center justify-center mb-4">
                        <Car className="h-10 w-10 text-primary" />
                    </div>
                    <h2 className="text-3xl font-bold tracking-tight text-white">Welcome Back</h2>
                    <p className="mt-2 text-sm text-gray-400">Sign in to access your garage</p>
                </div>

                <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
                    {error && (
                        <div className="rounded-lg bg-red-500/10 border border-red-500/20 p-3 text-sm text-red-400">
                            {error}
                        </div>
                    )}

                    <div className="space-y-4">
                        <div>
                            <label htmlFor="username" className="block text-sm font-medium text-gray-300 mb-2">
                                Username
                            </label>
                            <input
                                id="username"
                                name="username"
                                type="text"
                                required
                                className="relative block w-full rounded-lg border-0 bg-surface py-3 px-4 text-white placeholder-gray-500 focus:ring-2 focus:ring-primary focus:outline-none sm:text-sm"
                                placeholder="Enter your username"
                                value={username}
                                onChange={(e) => setUsername(e.target.value)}
                            />
                        </div>

                        <div>
                            <label htmlFor="password" className="block text-sm font-medium text-gray-300 mb-2">
                                Password
                            </label>
                            <input
                                id="password"
                                name="password"
                                type="password"
                                required
                                className="relative block w-full rounded-lg border-0 bg-surface py-3 px-4 text-white placeholder-gray-500 focus:ring-2 focus:ring-primary focus:outline-none sm:text-sm"
                                placeholder="Enter your password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                            />
                        </div>
                    </div>

                    <div>
                        <button
                            type="submit"
                            disabled={loading}
                            className="group relative flex w-full justify-center rounded-lg bg-primary py-3 px-4 text-sm font-semibold text-white hover:bg-primary/90 focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 focus:ring-offset-background disabled:opacity-50 transition-all"
                        >
                            {loading ? 'Signing in...' : 'Sign In'}
                        </button>
                    </div>

                    <div className="text-center">
                        <p className="text-sm text-gray-400">
                            Don't have an account?{' '}
                            <Link to="/register" className="text-primary hover:text-primary/80 font-medium">
                                Sign up
                            </Link>
                        </p>
                    </div>
                </form>
            </div>
        </div>
    );
}
```

### Step 2: Create Registration Page

**File:** `frontend/src/pages/Register.jsx`

```javascript
import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { registerUser } from '../api/endpoints';
import { Car } from 'lucide-react';

export default function Register() {
    const [username, setUsername] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');

        // Validation
        if (password !== confirmPassword) {
            setError("Passwords don't match");
            return;
        }

        if (password.length < 6) {
            setError("Password must be at least 6 characters");
            return;
        }

        setLoading(true);
        
        try {
            const response = await registerUser(username, password, email);
            if (response.success) {
                localStorage.setItem('user', JSON.stringify({
                    username: response.username
                }));
                navigate('/dashboard');
            } else {
                setError(response.error || 'Registration failed');
            }
        } catch (error) {
            console.error("Registration failed", error);
            setError("Registration failed. Please try again.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex items-center justify-center bg-background p-4">
            <div className="w-full max-w-md space-y-8">
                <div className="text-center">
                    <div className="mx-auto h-16 w-16 bg-primary/20 rounded-2xl flex items-center justify-center mb-4">
                        <Car className="h-10 w-10 text-primary" />
                    </div>
                    <h2 className="text-3xl font-bold tracking-tight text-white">Create Account</h2>
                    <p className="mt-2 text-sm text-gray-400">Join us and start tracking your vehicle</p>
                </div>

                <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
                    {error && (
                        <div className="rounded-lg bg-red-500/10 border border-red-500/20 p-3 text-sm text-red-400">
                            {error}
                        </div>
                    )}

                    <div className="space-y-4">
                        <div>
                            <label htmlFor="username" className="block text-sm font-medium text-gray-300 mb-2">
                                Username
                            </label>
                            <input
                                id="username"
                                type="text"
                                required
                                className="relative block w-full rounded-lg border-0 bg-surface py-3 px-4 text-white placeholder-gray-500 focus:ring-2 focus:ring-primary focus:outline-none sm:text-sm"
                                placeholder="Choose a username"
                                value={username}
                                onChange={(e) => setUsername(e.target.value)}
                            />
                        </div>

                        <div>
                            <label htmlFor="email" className="block text-sm font-medium text-gray-300 mb-2">
                                Email (optional)
                            </label>
                            <input
                                id="email"
                                type="email"
                                className="relative block w-full rounded-lg border-0 bg-surface py-3 px-4 text-white placeholder-gray-500 focus:ring-2 focus:ring-primary focus:outline-none sm:text-sm"
                                placeholder="your@email.com"
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                            />
                        </div>

                        <div>
                            <label htmlFor="password" className="block text-sm font-medium text-gray-300 mb-2">
                                Password
                            </label>
                            <input
                                id="password"
                                type="password"
                                required
                                className="relative block w-full rounded-lg border-0 bg-surface py-3 px-4 text-white placeholder-gray-500 focus:ring-2 focus:ring-primary focus:outline-none sm:text-sm"
                                placeholder="Create a password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                            />
                        </div>

                        <div>
                            <label htmlFor="confirmPassword" className="block text-sm font-medium text-gray-300 mb-2">
                                Confirm Password
                            </label>
                            <input
                                id="confirmPassword"
                                type="password"
                                required
                                className="relative block w-full rounded-lg border-0 bg-surface py-3 px-4 text-white placeholder-gray-500 focus:ring-2 focus:ring-primary focus:outline-none sm:text-sm"
                                placeholder="Confirm your password"
                                value={confirmPassword}
                                onChange={(e) => setConfirmPassword(e.target.value)}
                            />
                        </div>
                    </div>

                    <div>
                        <button
                            type="submit"
                            disabled={loading}
                            className="group relative flex w-full justify-center rounded-lg bg-primary py-3 px-4 text-sm font-semibold text-white hover:bg-primary/90 focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 focus:ring-offset-background disabled:opacity-50 transition-all"
                        >
                            {loading ? 'Creating account...' : 'Create Account'}
                        </button>
                    </div>

                    <div className="text-center">
                        <p className="text-sm text-gray-400">
                            Already have an account?{' '}
                            <Link to="/" className="text-primary hover:text-primary/80 font-medium">
                                Sign in
                            </Link>
                        </p>
                    </div>
                </form>
            </div>
        </div>
    );
}
```

### Step 3: Update API Endpoints

**File:** `frontend/src/api/endpoints.js`

```javascript
import api from './client';

// Update login to accept password
export const loginUser = async (username, password) => {
    const response = await api.post('/auth/login', { username, password });
    return response.data;
};

// Add register function
export const registerUser = async (username, password, email = '') => {
    const response = await api.post('/auth/register', { username, password, email });
    return response.data;
};

// Add logout function
export const logoutUser = async () => {
    const response = await api.post('/auth/logout');
    return response.data;
};

// Add get current user
export const getCurrentUser = async () => {
    const response = await api.get('/auth/me');
    return response.data;
};

// ... rest of your existing functions
```

### Step 4: Update App Routes

**File:** `frontend/src/App.jsx`

Add the registration route:

```javascript
import Register from './pages/Register';

// In your routes:
<Route path="/register" element={<Register />} />
```

---

## Phase 3: Add Protected Routes (1 hour)

### Create Auth Context

**File:** `frontend/src/context/AuthContext.jsx`

```javascript
import { createContext, useContext, useState, useEffect } from 'react';
import { getCurrentUser, logoutUser } from '../api/endpoints';

const AuthContext = createContext();

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        checkAuth();
    }, []);

    const checkAuth = async () => {
        try {
            const data = await getCurrentUser();
            if (data.authenticated) {
                setUser(data);
            }
        } catch (error) {
            console.error('Auth check failed', error);
        } finally {
            setLoading(false);
        }
    };

    const logout = async () => {
        try {
            await logoutUser();
            setUser(null);
            localStorage.removeItem('user');
        } catch (error) {
            console.error('Logout failed', error);
        }
    };

    return (
        <AuthContext.Provider value={{ user, setUser, logout, loading }}>
            {children}
        </AuthContext.Provider>
    );
}

export const useAuth = () => useContext(AuthContext);
```

### Create Protected Route Component

**File:** `frontend/src/components/ProtectedRoute.jsx`

```javascript
import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function ProtectedRoute({ children }) {
    const { user, loading } = useAuth();

    if (loading) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-background">
                <div className="text-white">Loading...</div>
            </div>
        );
    }

    if (!user) {
        return <Navigate to="/" replace />;
    }

    return children;
}
```

### Update App.jsx to Use Protected Routes

```javascript
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';

function App() {
    return (
        <AuthProvider>
            <Routes>
                <Route path="/" element={<Login />} />
                <Route path="/register" element={<Register />} />
                <Route 
                    path="/dashboard" 
                    element={
                        <ProtectedRoute>
                            <Dashboard />
                        </ProtectedRoute>
                    } 
                />
                <Route 
                    path="/vehicle/:id" 
                    element={
                        <ProtectedRoute>
                            <VehicleDetail />
                        </ProtectedRoute>
                    } 
                />
            </Routes>
        </AuthProvider>
    );
}
```

---

## Phase 4: Security Enhancements (2 hours)

### 1. Move Secret Key to Environment Variable

**File:** `backend/config/settings.py`

```python
import os
from pathlib import Path

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'django-insecure-dev-key-change-in-production')
DEBUG = os.environ.get('DEBUG', 'True') == 'True'
```

Install python-dotenv:
```bash
pip install python-dotenv
```

Create `.env` file:
```
DJANGO_SECRET_KEY=your-super-secret-key-here
DEBUG=True
```

### 2. Add Rate Limiting

Install django-ratelimit:
```bash
pip install django-ratelimit
```

Update login endpoint:
```python
from django_ratelimit.decorators import ratelimit

@api.post("/auth/login")
@ratelimit(key='ip', rate='5/m', method='POST')
def login_user(request, payload: LoginSchema):
    # ... existing code
```

---

## Testing the New Authentication

### 1. Create a Test User

```bash
cd backend
.\venv\Scripts\Activate.ps1
python manage.py createsuperuser
```

### 2. Test Registration

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"testpass123","email":"test@example.com"}'
```

### 3. Test Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"testpass123"}'
```

---

## Summary

### What You'll Have After Implementation:

✅ **Password-protected authentication**  
✅ **User registration system**  
✅ **Logout functionality**  
✅ **Protected routes in frontend**  
✅ **Secure session management**  
✅ **Environment-based configuration**  
✅ **Basic rate limiting**

### Total Time: ~6-8 hours

### Files to Create/Modify:

**Backend:**
- Modify: `backend/api/api.py`
- Modify: `backend/config/settings.py`
- Create: `backend/.env`
- Update: `backend/requirements.txt`

**Frontend:**
- Modify: `frontend/src/pages/Login.jsx`
- Create: `frontend/src/pages/Register.jsx`
- Modify: `frontend/src/api/endpoints.js`
- Create: `frontend/src/context/AuthContext.jsx`
- Create: `frontend/src/components/ProtectedRoute.jsx`
- Modify: `frontend/src/App.jsx`

---

**Ready to implement? Let me know if you want me to make these changes!**
