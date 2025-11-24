"""
JWT Authentication Backend for Django Ninja
Handles JWT token authentication for API requests
"""

from ninja.security import HttpBearer
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import TokenError
from django.contrib.auth.models import User
from typing import Optional


class JWTAuth(HttpBearer):
    """
    JWT Authentication class for Django Ninja
    
    Usage:
        @api.get("/protected", auth=JWTAuth())
        def protected_endpoint(request):
            # request.user will be authenticated user
            return {"user": request.user.username}
    """
    
    def authenticate(self, request, token: str) -> Optional[User]:
        """
        Authenticate request using JWT token
        
        Args:
            request: HTTP request
            token: JWT access token from Authorization header
            
        Returns:
            User object if token is valid, None otherwise
        """
        try:
            # Validate and decode token
            access_token = AccessToken(token)
            
            # Get user ID from token
            user_id = access_token['user_id']
            
            # Get user from database
            user = User.objects.get(id=user_id, is_active=True)
            
            return user
            
        except (TokenError, User.DoesNotExist, KeyError):
            return None


class OptionalJWTAuth(HttpBearer):
    """
    Optional JWT Authentication - allows both authenticated and anonymous access
    
    Usage:
        @api.get("/optional", auth=OptionalJWTAuth())
        def optional_endpoint(request):
            if request.user.is_authenticated:
                return {"user": request.user.username}
            return {"user": "anonymous"}
    """
    
    def authenticate(self, request, token: str) -> Optional[User]:
        """
        Authenticate request using JWT token, but don't fail if token is invalid
        """
        try:
            access_token = AccessToken(token)
            user_id = access_token['user_id']
            user = User.objects.get(id=user_id, is_active=True)
            return user
        except:
            # Return None but don't raise exception
            # This allows the request to continue as anonymous
            return None
