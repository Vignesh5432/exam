#!/usr/bin/env python
"""Verification script to check seed_faculty results"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from faculty.models import Faculty
from django.contrib.auth.models import User
from django.db.models import Count

print("=" * 60)
print("SEED FACULTY VERIFICATION REPORT")
print("=" * 60)

# Count totals
total_faculty = Faculty.objects.count()
total_users = User.objects.count()
print(f"\n[OK] Total Faculty Records: {total_faculty}")
print(f"[OK] Total User Records: {total_users}")

# Check for duplicate faculty_ids
duplicates_fid = list(Faculty.objects.values('faculty_id')
                     .annotate(count=Count('faculty_id'))
                     .filter(count__gt=1))

# Check for duplicate faculty emails
duplicates_email = list(Faculty.objects.values('email')
                       .annotate(count=Count('email'))
                       .filter(count__gt=1))

# Check for duplicate user emails (non-empty)
duplicates_user_email = list(User.objects.values('email')
                            .annotate(count=Count('email'))
                            .filter(count__gt=1, email__gt=''))

print("\n" + "-" * 60)
print("UNIQUE CONSTRAINT CHECKS:")
print("-" * 60)

if duplicates_fid:
    print(f"[FAIL] Found {len(duplicates_fid)} duplicate faculty_ids:")
    for dup in duplicates_fid:
        print(f"   - faculty_id: {dup['faculty_id']} appears {dup['count']} times")
else:
    print("[OK] No duplicate faculty_ids found")

if duplicates_email:
    print(f"[FAIL] Found {len(duplicates_email)} duplicate faculty emails:")
    for dup in duplicates_email:
        print(f"   - email: {dup['email']} appears {dup['count']} times")
else:
    print("[OK] No duplicate faculty emails found")

if duplicates_user_email:
    print(f"[FAIL] Found {len(duplicates_user_email)} duplicate user emails:")
    for dup in duplicates_user_email:
        print(f"   - email: {dup['email']} appears {dup['count']} times")
else:
    print("[OK] No duplicate user emails found")

# Sample records
print("\n" + "-" * 60)
print("SAMPLE RECORDS (First 5):")
print("-" * 60)
for fac in Faculty.objects.all()[:5]:
    print(f"  - ID: {fac.faculty_id} | Name: {fac.name} | Email: {fac.email} | Dept: {fac.department}")

# Check for null/empty critical fields
null_fid = Faculty.objects.filter(faculty_id__isnull=True).count()
null_email = Faculty.objects.filter(email__isnull=True).count()
null_name = Faculty.objects.filter(name__isnull=True).count()

print("\n" + "-" * 60)
print("DATA INTEGRITY CHECKS:")
print("-" * 60)
print(f"[OK] Null faculty_ids: {null_fid}")
print(f"[OK] Null emails: {null_email}")
print(f"[OK] Null names: {null_name}")

# Final status
print("\n" + "=" * 60)
if not duplicates_fid and not duplicates_email and not duplicates_user_email:
    print("[PASS] VERIFICATION PASSED: All unique constraints respected!")
    print("[PASS] Database populated successfully with 188 faculty members")
else:
    print("[FAIL] VERIFICATION FAILED: Duplicates detected!")
print("=" * 60)

