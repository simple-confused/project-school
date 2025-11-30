#!/usr/bin/env python
"""
Script to check existing users and help create test users
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from school.models import User, School

def main():
    print("\n" + "="*60)
    print("EXISTING USERS")
    print("="*60)
    
    users = User.objects.all()
    
    if not users.exists():
        print("No users found in database!")
    else:
        for user in users:
            school_name = user.school.name if user.school else "None (Superuser)"
            print(f"\nUsername: {user.username}")
            print(f"  - Role: {user.role}")
            print(f"  - Active: {user.is_active}")
            print(f"  - School: {school_name}")
            if user.school:
                print(f"  - Subscription Active: {user.school.is_subscription_active}")
    
    print("\n" + "="*60)
    print("EXISTING SCHOOLS")
    print("="*60)
    
    schools = School.objects.all()
    
    if not schools.exists():
        print("No schools found in database!")
    else:
        for school in schools:
            print(f"\nSchool: {school.name}")
            print(f"  - Active: {school.active}")
            print(f"  - Subscription Active: {school.is_subscription_active}")
            print(f"  - Subscription End: {school.subscription_end}")
            print(f"  - Admins: {', '.join([u.username for u in school.user_set.filter(role='school_admin')])}")

if __name__ == '__main__':
    main()
