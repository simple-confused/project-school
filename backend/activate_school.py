#!/usr/bin/env python
"""
Script to activate school subscription
"""
import os
import django
from datetime import datetime, timedelta

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from school.models import School

def activate_school(school_name):
    try:
        school = School.objects.get(name=school_name)
        
        # Set subscription dates
        school.subscription_start = datetime.now().date()
        school.subscription_end = datetime.now().date() + timedelta(days=365)  # 1 year
        school.active = True
        school.payment_amount = 50000  # Example amount
        school.last_payment_date = datetime.now().date()
        school.save()
        
        print(f"\n✅ SUCCESS: {school.name} subscription activated!")
        print(f"   - Subscription Start: {school.subscription_start}")
        print(f"   - Subscription End: {school.subscription_end}")
        print(f"   - Active: {school.active}")
        print(f"   - Payment Amount: ₹{school.payment_amount}")
        print(f"\n🎉 You can now login with this school's admin account!")
        
    except School.DoesNotExist:
        print(f"\n❌ ERROR: School '{school_name}' not found!")

if __name__ == '__main__':
    # Activate Green Valley School
    activate_school("Green Valley School")
