"""
Quick test for start_subscription endpoint with proper date parsing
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

# Get superuser
superuser = User.objects.filter(role='superuser').first()
if not superuser:
    print("❌ No superuser found!")
    exit(1)

print(f"✅ Using superuser: {superuser.username}")

# Login
response = client.post('/api/v1/school/auth/login/', {
    'username': superuser.username,  # Use actual username
    'password': 'aryan'
}, format='json')

if response.status_code != 200:
    print(f"❌ Login failed: {response.status_code}")
    print(response.json())
    exit(1)

token = response.json()['access']
print(f"✅ Login successful!")

# Set auth header
client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

# Get first school
school = School.objects.first()
if not school:
    print("❌ No schools found!")
    exit(1)

print(f"\n📋 Testing with school: {school.name} (ID: {school.id})")
print(f"   Current status: Active={school.active}, End={school.subscription_end}")

# Test start_subscription endpoint with date strings
subscription_data = {
    'subscription_start': '2025-11-03',  # String format
    'subscription_end': '2026-11-03',    # String format
    'payment_amount': 30000.00
}

print(f"\n🚀 Sending POST to /api/v1/school/schools/{school.id}/start_subscription/")
print(f"   Data: {subscription_data}")

response = client.post(
    f'/api/v1/school/schools/{school.id}/start_subscription/',
    subscription_data,
    format='json'
)

print(f"\n📊 Response Status: {response.status_code}")

if response.status_code == 200:
    data = response.json()
    print(f"✅ SUCCESS!")
    print(f"   Message: {data.get('message')}")
    print(f"   School Active: {data['school'].get('active')}")
    print(f"   Subscription End: {data['school'].get('subscription_end')}")
    print(f"   Is Active: {data['school'].get('is_subscription_active')}")
    
    # Verify in database
    school.refresh_from_db()
    print(f"\n✅ Database verified:")
    print(f"   Active: {school.active}")
    print(f"   Start: {school.subscription_start} (type: {type(school.subscription_start).__name__})")
    print(f"   End: {school.subscription_end} (type: {type(school.subscription_end).__name__})")
    print(f"   Is Active Property: {school.is_subscription_active}")
else:
    print(f"❌ FAILED!")
    print(f"   Response: {response.json() if response.status_code != 500 else response.content}")
