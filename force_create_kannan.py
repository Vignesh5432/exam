
import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from faculty.models import Faculty
from django.contrib.auth.models import User

TARGET_EMAIL = "kannan.rsr@kgkite.ac.in"
DEFAULT_PASS = "faculty@12345"

print("--- FORCE FIX START ---")

# 1. Check if ANY faculty exists with similar email
print("Searching for similar emails...")
all_fac = Faculty.objects.all()
found = False
for f in all_fac:
    if "kannan" in f.email.lower():
        print(f" - Found similar: '{f.email}' (ID: {f.faculty_id})")
        if f.email.lower() == TARGET_EMAIL.lower():
            found = True

if not found:
    print(f"❌ {TARGET_EMAIL} NOT found in Faculty table.")
    
    # Check User
    u = User.objects.filter(email=TARGET_EMAIL).first()
    if not u:
        print(f"Creating User {TARGET_EMAIL}...")
        u = User.objects.create_user(username="kannan.rsr", email=TARGET_EMAIL, password=DEFAULT_PASS)
        u.save()
    else:
        print(f"User {u.username} exists. Resetting password...")
        u.set_password(DEFAULT_PASS)
        u.save()
        
    # Create Faculty
    print("Creating Faculty entry...")
    fac = Faculty.objects.create(
        faculty_id="FAC_KANNAN",
        name="Kannan RSR",
        email=TARGET_EMAIL,
        department="IT",
        user=u
    )
    fac.save()
    print(f"✅ Created Faculty: {fac.name} - {fac.email}")
    
else:
    print(f"⚠️ Faculty entry ALREADY EXISTS. Checking linkage...")
    f = Faculty.objects.get(email=TARGET_EMAIL)
    if not f.user:
        print("Creating User link...")
        u, _ = User.objects.get_or_create(username="kannan.rsr", email=TARGET_EMAIL)
        u.set_password(DEFAULT_PASS)
        u.save()
        f.user = u
        f.save()
        print("✅ Link restored.")
    else:
        print(f"✅ Link OK: {f.user.username}")
        f.user.set_password(DEFAULT_PASS)
        f.user.save()
        print("✅ Password reset.")

print("--- VERIFICATION ---")
try:
    final_f = Faculty.objects.get(email__iexact=TARGET_EMAIL)
    print(f"SUCCESS: Found '{final_f.email}' in DB.")
except Exception as e:
    print(f"FAILURE: {e}")
