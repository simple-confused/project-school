"""
Test script to verify the start-subscription endpoint
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from rest_framework.test import APIClient
from school.models import User, School
from datetime import date, timedelta

# Create API client
client = APIClient()

# Get or create superuser
superuser = User.objects.filter(role='superuser').first()
if not superuser:
    print("No superuser found! Please create one first.")
    exit(1)

print(f"Using superuser: {superuser.username}")

# Login to get token
response = client.post('/api/v1/school/auth/login/', {
    'username': superuser.username,
    'password': 'admin123'  # Update this with actual password
}, format='json')

if response.status_code != 200:
    print(f"Login failed: {response.status_code}")
    print(response.json())
    exit(1)

token = response.json()['access']
print(f"Login successful! Token: {token[:20]}...")

# Set auth header
client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

# Get first school
school = School.objects.first()
if not school:
    print("No schools found!")
    exit(1)

print(f"\nTesting with school: {school.name} (ID: {school.id})")

# Test start-subscription endpoint
subscription_data = {
    'subscription_start': str(date.today()),
    'subscription_end': str(date.today() + timedelta(days=365)),
    'payment_amount': '30000.00'
}

print(f"\nSending POST to /api/v1/school/schools/{school.id}/start-subscription/")
print(f"Data: {subscription_data}")

response = client.post(
    f'/api/v1/school/schools/{school.id}/start-subscription/',
    subscription_data,
    format='json'
)

print(f"\nResponse Status: {response.status_code}")
print(f"Response Body: {response.json() if response.status_code != 404 else response.content}")

if response.status_code == 200:
    print("\n✅ SUCCESS! Endpoint is working correctly.")
else:
    print(f"\n❌ FAILED with status {response.status_code}")
    
    # Debug: Check available routes
    print("\n\nChecking registered ViewSet actions...")
    from school.views import SchoolViewSet
    viewset = SchoolViewSet()
    
    # Get all methods that are decorated with @action
    actions = []
    for attr_name in dir(viewset):
        attr = getattr(viewset, attr_name)
        if hasattr(attr, 'mapping'):
            actions.append(attr_name)
    
    print(f"Available actions: {actions}")
