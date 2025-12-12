#!/usr/bin/env python
"""
Fix faculty user passwords and ensure they are active.
This script updates all existing faculty users to have the default password.
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from django.contrib.auth.models import User
from faculty.models import Faculty

def fix_passwords():
    """Fix passwords for all faculty users."""
    print("=" * 60)
    print("FIXING FACULTY USER PASSWORDS")
    print("=" * 60)
    print()
    
    faculty_count = Faculty.objects.count()
    print(f"Total Faculty Records: {faculty_count}")
    print()
    
    fixed_count = 0
    error_count = 0
    
    for faculty in Faculty.objects.all():
        if faculty.user:
            try:
                # Set password and ensure user is active
                faculty.user.set_password('faculty@12345')
                faculty.user.is_active = True
                faculty.user.save()
                
                fixed_count += 1
                print(f"[OK] Fixed: {faculty.name} ({faculty.faculty_id}) - User: {faculty.user.username}")
            except Exception as e:
                error_count += 1
                print(f"[ERROR] Error fixing {faculty.name} ({faculty.faculty_id}): {e}")
        else:
            error_count += 1
            print(f"[WARN] No user linked to faculty: {faculty.name} ({faculty.faculty_id})")
    
    print()
    print("=" * 60)
    print(f"SUMMARY:")
    print(f"  [OK] Fixed: {fixed_count} users")
    print(f"  [ERROR] Errors: {error_count} users")
    print("=" * 60)
    print()
    print("Default password set for all faculty: faculty@12345")
    print("All users have been set to active status.")
    print()

if __name__ == '__main__':
    fix_passwords()

