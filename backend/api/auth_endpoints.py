"""
Authentication Endpoints for KMS Notify API
Production-grade JWT-based authentication with comprehensive security features
"""

from ninja import Router
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django_ratelimit.decorators import ratelimit
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings

from .auth_schemas import (
    RegisterSchema,
    LoginSchema,
    TokenResponseSchema,
    RefreshTokenSchema,
    ChangePasswordSchema,
    UserProfileSchema,
    MessageResponseSchema,
    ErrorResponseSchema,
    ResetPasswordRequestSchema,
    ResetPasswordConfirmSchema,
)
from .auth_utils import (
    create_user,
    generate_tokens_for_user,
    get_user_data,
    change_user_password,
)
from .auth_backend import JWTAuth


# Create authentication router
auth_router = Router(tags=["Authentication"])

# Initialize JWT auth
jwt_auth = JWTAuth()


@auth_router.post("/register", response={200: TokenResponseSchema, 400: ErrorResponseSchema})
@ratelimit(key='ip', rate='5/h', method='POST')
def register(request, payload: RegisterSchema):
    """
    Register a new user account
    
    Rate limit: 5 registrations per hour per IP
    
    Returns:
        - 200: User created successfully with JWT tokens
        - 400: Validation error or user already exists
    """
    # Create user with validation
    user, error = create_user(
        username=payload.username,
        password=payload.password,
        email=payload.email,
        first_name=payload.first_name,
        last_name=payload.last_name
    )
    
    if error:
        return 400, {
            "success": False,
            "error": error
        }
    
    # Generate JWT tokens
    tokens = generate_tokens_for_user(user)
    
    return 200, {
        "access": tokens['access'],
        "refresh": tokens['refresh'],
        "user": get_user_data(user)
    }


@auth_router.post("/login", response={200: TokenResponseSchema, 401: ErrorResponseSchema})
@ratelimit(key='ip', rate='10/m', method='POST')
def login(request, payload: LoginSchema):
    """
    Login with username and password
    
    Rate limit: 10 attempts per minute per IP
    
    Returns:
        - 200: Login successful with JWT tokens
        - 401: Invalid credentials
    """
    # Authenticate user
    user = authenticate(
        request,
        username=payload.username,
        password=payload.password
    )
    
    if user is None:
        return 401, {
            "success": False,
            "error": "Invalid username or password"
        }
    
    if not user.is_active:
        return 401, {
            "success": False,
            "error": "Account is disabled"
        }
    
    # Generate JWT tokens
    tokens = generate_tokens_for_user(user)
    
    return 200, {
        "access": tokens['access'],
        "refresh": tokens['refresh'],
        "user": get_user_data(user)
    }


@auth_router.post("/refresh", response={200: dict, 401: ErrorResponseSchema})
@ratelimit(key='ip', rate='20/m', method='POST')
def refresh_token(request, payload: RefreshTokenSchema):
    """
    Refresh access token using refresh token
    
    Rate limit: 20 refreshes per minute per IP
    
    Returns:
        - 200: New access token
        - 401: Invalid or expired refresh token
    """
    try:
        refresh = RefreshToken(payload.refresh)
        return 200, {
            "access": str(refresh.access_token)
        }
    except TokenError:
        return 401, {
            "success": False,
            "error": "Invalid or expired refresh token"
        }


@auth_router.post("/logout", response={200: MessageResponseSchema})
def logout(request, payload: RefreshTokenSchema):
    """
    Logout user by blacklisting refresh token
    
    Note: Requires token blacklisting to be enabled in settings
    
    Returns:
        - 200: Logout successful
    """
    try:
        refresh = RefreshToken(payload.refresh)
        refresh.blacklist()
        return 200, {
            "success": True,
            "message": "Logged out successfully"
        }
    except Exception:
        # Even if blacklisting fails, return success
        # Client should delete tokens anyway
        return 200, {
            "success": True,
            "message": "Logged out successfully"
        }


@auth_router.get("/me", response={200: UserProfileSchema, 401: ErrorResponseSchema}, auth=jwt_auth)
def get_current_user(request):
    """
    Get current authenticated user profile
    
    Requires: JWT token in Authorization header
    
    Returns:
        - 200: User profile data
        - 401: Not authenticated
    """
    # JWT auth sets request.auth to the authenticated user
    return 200, get_user_data(request.auth)


@auth_router.post("/change-password", response={200: MessageResponseSchema, 400: ErrorResponseSchema, 401: ErrorResponseSchema}, auth=jwt_auth)
@ratelimit(key='user', rate='5/h', method='POST')
def change_password(request, payload: ChangePasswordSchema):
    """
    Change user password
    
    Requires: JWT token in Authorization header
    Rate limit: 5 attempts per hour per user
    
    Returns:
        - 200: Password changed successfully
        - 400: Validation error
        - 401: Not authenticated or incorrect current password
    """
    success, error = change_user_password(
        request.auth,  # JWT auth sets request.auth to the user
        payload.old_password,
        payload.new_password
    )
    
    if not success:
        return 400, {
            "success": False,
            "error": error
        }
    
    return 200, {
        "success": True,
        "message": "Password changed successfully"
    }


@auth_router.post("/verify-token", response={200: MessageResponseSchema, 401: ErrorResponseSchema}, auth=jwt_auth)
def verify_token(request):
    """
    Verify if the current JWT token is valid
    
    Requires: JWT token in Authorization header
    
    Returns:
        - 200: Token is valid
        - 401: Token is invalid or expired
    """
    return 200, {
        "success": True,
        "message": "Token is valid",
        "data": {
            "user_id": request.auth.id,
            "username": request.auth.username
        }
    }


@auth_router.get("/check-username/{username}", response={200: MessageResponseSchema})
def check_username_availability(request, username: str):
    """
    Check if username is available
    
    Returns:
        - 200: Username availability status
    """
    is_available = not User.objects.filter(username=username).exists()
    
    return 200, {
        "success": True,
        "message": "Available" if is_available else "Username already taken",
        "data": {
            "available": is_available,
            "username": username
        }
    }


@auth_router.get("/check-email/{email}", response={200: MessageResponseSchema})
def check_email_availability(request, email: str):
    """
    Check if email is available
    
    Returns:
        - 200: Email availability status
    """
    is_available = not User.objects.filter(email=email).exists()
    
    return 200, {
        "success": True,
        "message": "Available" if is_available else "Email already registered",
        "data": {
            "available": is_available,
            "email": email
        }
    }


@auth_router.post("/password-reset", response={200: MessageResponseSchema, 400: ErrorResponseSchema})
@ratelimit(key='ip', rate='5/h', method='POST')
def request_password_reset(request, payload: ResetPasswordRequestSchema):
    """
    Request a password reset email
    """
    try:
        user = User.objects.get(email=payload.email)
    except User.DoesNotExist:
        # Return success even if user not found to prevent email enumeration
        return 200, {
            "success": True,
            "message": "If an account exists with this email, a password reset link has been sent."
        }

    token = default_token_generator.make_token(user)
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    
    # Construct reset link
    # Assuming frontend route is /reset-password/:uid/:token
    frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:5173')
    reset_link = f"{frontend_url}/reset-password/{uid}/{token}"
    
    # Send email
    try:
        send_mail(
            subject="Password Reset Request - KMS Notify",
            message=f"Click the following link to reset your password:\n\n{reset_link}\n\nIf you did not request this, please ignore this email.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
    except Exception as e:
        return 400, {
            "success": False,
            "error": "Failed to send email. Please try again later."
        }

    return 200, {
        "success": True,
        "message": "If an account exists with this email, a password reset link has been sent."
    }


@auth_router.post("/password-reset/confirm", response={200: MessageResponseSchema, 400: ErrorResponseSchema})
@ratelimit(key='ip', rate='5/h', method='POST')
def confirm_password_reset(request, payload: ResetPasswordConfirmSchema):
    """
    Confirm password reset with token and new password
    """
    try:
        uid = force_str(urlsafe_base64_decode(payload.uid))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return 400, {
            "success": False,
            "error": "Invalid reset link"
        }

    if not default_token_generator.check_token(user, payload.token):
        return 400, {
            "success": False,
            "error": "Invalid or expired reset link"
        }

    user.set_password(payload.new_password)
    user.save()

    return 200, {
        "success": True,
        "message": "Password has been reset successfully. You can now login with your new password."
    }
