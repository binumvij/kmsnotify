import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User

# Create demo user
if not User.objects.filter(username='demo').exists():
    User.objects.create_user('demo', 'demo@example.com', 'demo123456')
    print('✅ Demo user created successfully!')
    print('   Username: demo')
    print('   Password: demo123456')
else:
    print('✅ Demo user already exists')
    print('   Username: demo')
    print('   Password: demo123456')
