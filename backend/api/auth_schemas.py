"""
Authentication Schemas for KMS Notify API
Defines all request/response schemas for authentication endpoints
"""

from ninja import Schema
from typing import Optional
from datetime import datetime


class RegisterSchema(Schema):
    """Schema for user registration"""
    username: str
    password: str
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None


class LoginSchema(Schema):
    """Schema for user login"""
    username: str
    password: str


class TokenResponseSchema(Schema):
    """Schema for JWT token response"""
    access: str
    refresh: str
    user: dict


class RefreshTokenSchema(Schema):
    """Schema for token refresh request"""
    refresh: str


class ChangePasswordSchema(Schema):
    """Schema for password change"""
    old_password: str
    new_password: str


class ResetPasswordRequestSchema(Schema):
    """Schema for password reset request"""
    email: str


class ResetPasswordConfirmSchema(Schema):
    """Schema for password reset confirmation"""
    uid: str
    token: str
    new_password: str


class UserProfileSchema(Schema):
    """Schema for user profile"""
    id: int
    username: str
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_joined: datetime
    is_active: bool


class MessageResponseSchema(Schema):
    """Generic message response"""
    success: bool
    message: str
    data: Optional[dict] = None


class ErrorResponseSchema(Schema):
    """Error response schema"""
    success: bool = False
    error: str
    details: Optional[dict] = None
