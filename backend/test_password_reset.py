"""
Test script to verify password reset functionality
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str

def test_password_reset():
    """Test password reset token generation and validation"""
    
    # Get or create a test user
    user, created = User.objects.get_or_create(
        username='testuser',
        defaults={
            'email': 'test@example.com',
            'is_active': True
        }
    )
    
    if created:
        user.set_password('testpassword123')
        user.save()
        print(f"✓ Created test user: {user.username}")
    else:
        print(f"✓ Using existing user: {user.username}")
    
    # Generate reset token
    token = default_token_generator.make_token(user)
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    
    print(f"\n📧 Password Reset Details:")
    print(f"   User ID (encoded): {uid}")
    print(f"   Token: {token}")
    print(f"   Reset URL: http://localhost:5173/reset-password/{uid}/{token}")
    
    # Test token validation
    try:
        decoded_uid = force_str(urlsafe_base64_decode(uid))
        test_user = User.objects.get(pk=decoded_uid)
        is_valid = default_token_generator.check_token(test_user, token)
        
        if is_valid:
            print(f"\n✅ Token is VALID")
            print(f"   You can use this URL to test password reset:")
            print(f"   http://localhost:5173/reset-password/{uid}/{token}")
        else:
            print(f"\n❌ Token is INVALID")
    except Exception as e:
        print(f"\n❌ Error validating token: {e}")
    
    # Show all users for reference
    print(f"\n👥 All users in database:")
    for u in User.objects.all():
        print(f"   - {u.username} ({u.email}) - Active: {u.is_active}")

if __name__ == '__main__':
    test_password_reset()
