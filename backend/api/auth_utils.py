"""
Authentication Utilities for KMS Notify API
Provides helper functions for authentication, token generation, and validation
"""

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework_simplejwt.tokens import RefreshToken
from typing import Dict, Tuple, Optional
import re


def validate_username(username: str) -> Tuple[bool, Optional[str]]:
    """
    Validate username format and availability
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check length
    if len(username) < 3:
        return False, "Username must be at least 3 characters long"
    
    if len(username) > 150:
        return False, "Username must be less than 150 characters"
    
    # Check format (alphanumeric, underscores, hyphens)
    if not re.match(r'^[a-zA-Z0-9_-]+$', username):
        return False, "Username can only contain letters, numbers, underscores, and hyphens"
    
    # Check availability
    if User.objects.filter(username=username).exists():
        return False, "Username already taken"
    
    return True, None


def validate_email_format(email: str) -> Tuple[bool, Optional[str]]:
    """
    Validate email format and availability
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not email:
        return True, None  # Email is optional
    
    # Basic email format check
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        return False, "Invalid email format"
    
    # Check if email already exists
    if User.objects.filter(email=email).exists():
        return False, "Email already registered"
    
    return True, None


def validate_password_strength(password: str) -> Tuple[bool, Optional[str]]:
    """
    Validate password strength using Django's validators
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        validate_password(password)
        return True, None
    except ValidationError as e:
        return False, "; ".join(e.messages)


def create_user(username: str, password: str, email: Optional[str] = None, 
                first_name: Optional[str] = None, last_name: Optional[str] = None) -> Tuple[Optional[User], Optional[str]]:
    """
    Create a new user with validation
    
    Returns:
        Tuple of (user, error_message)
    """
    # Validate username
    is_valid, error = validate_username(username)
    if not is_valid:
        return None, error
    
    # Validate email if provided
    if email:
        is_valid, error = validate_email_format(email)
        if not is_valid:
            return None, error
    
    # Validate password
    is_valid, error = validate_password_strength(password)
    if not is_valid:
        return None, error
    
    try:
        # Create user (password is automatically hashed)
        user = User.objects.create_user(
            username=username,
            email=email or '',
            password=password,
            first_name=first_name or '',
            last_name=last_name or ''
        )
        return user, None
    except Exception as e:
        return None, f"Failed to create user: {str(e)}"


def generate_tokens_for_user(user: User) -> Dict[str, str]:
    """
    Generate JWT access and refresh tokens for a user
    
    Returns:
        Dictionary with 'access' and 'refresh' tokens
    """
    refresh = RefreshToken.for_user(user)
    return {
        'access': str(refresh.access_token),
        'refresh': str(refresh),
    }


def get_user_data(user: User) -> Dict:
    """
    Get user data for response
    
    Returns:
        Dictionary with user information
    """
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'date_joined': user.date_joined.isoformat(),
        'is_active': user.is_active,
    }


def verify_password(user: User, password: str) -> bool:
    """
    Verify user password
    
    Returns:
        True if password is correct, False otherwise
    """
    return user.check_password(password)


def change_user_password(user: User, old_password: str, new_password: str) -> Tuple[bool, Optional[str]]:
    """
    Change user password with validation
    
    Returns:
        Tuple of (success, error_message)
    """
    # Verify old password
    if not verify_password(user, old_password):
        return False, "Current password is incorrect"
    
    # Validate new password
    is_valid, error = validate_password_strength(new_password)
    if not is_valid:
        return False, error
    
    # Check if new password is same as old
    if old_password == new_password:
        return False, "New password must be different from current password"
    
    try:
        user.set_password(new_password)
        user.save()
        return True, None
    except Exception as e:
        return False, f"Failed to change password: {str(e)}"
