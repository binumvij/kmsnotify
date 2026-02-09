#!/bin/bash
# Generate a fresh password reset token for testing

cd /mnt/harddrive2/Binu/Coding\ Projects/python/kmsnotify/backend

python manage.py shell << 'PYTHON_EOF'
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes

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
    print(f"Created new test user: {user.username}")
else:
    print(f"Using existing user: {user.username} ({user.email})")

# Generate reset token
token = default_token_generator.make_token(user)
uid = urlsafe_base64_encode(force_bytes(user.pk))

print(f"\n=== PASSWORD RESET LINK ===")
print(f"http://localhost:5173/reset-password/{uid}/{token}")
print(f"\nUID: {uid}")
print(f"Token: {token}")
print(f"\nCopy the link above and use it to test password reset!")
PYTHON_EOF
