
import os
import django
import sys

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from faculty.models import Faculty
from django.contrib.auth.models import User

TARGET_EMAIL = "kannan.rsr@kgkite.ac.in"
DEFAULT_PASS = "faculty@12345"

def run_debug():
    print(f"--- Debugging {TARGET_EMAIL} ---")
    
    # 1. Check Faculty Model
    fac = Faculty.objects.filter(email=TARGET_EMAIL).first()
    if fac:
        print(f"✅ Found Faculty object: {fac.name} (ID: {fac.faculty_id})")
        
        # 2. Check User Model linkage
        if fac.user:
            print(f"✅ Linked to User: {fac.user.username}")
            u = fac.user
            u.set_password(DEFAULT_PASS)
            u.save()
            print(f"✅ Password reset to '{DEFAULT_PASS}' for user '{u.username}'")
        else:
            print("❌ Faculty exists but has NO linked User.")
            # Create user
            username = fac.email.split('@')[0]
            user = User.objects.create_user(username=username, email=fac.email, password=DEFAULT_PASS)
            fac.user = user
            fac.save()
            print(f"✅ Created and linked new User '{username}'")
            
    else:
        print("❌ Faculty object NOT FOUND in database.")
        # Attempt to create from scratch (Mocking data since we don't have the full row handy easily in this script, 
        # but better to re-run seed if many are missing. For now, let's just create this one to unblock the user).
        
        # Determine a safe ID
        last_fac = Faculty.objects.order_by('-faculty_id').first()
        new_id = "FAC001"
        if last_fac:
            # simple logic, assuming FACxxx format, but let's just use email user part as ID if unknown format
            new_id = "FAC_" + TARGET_EMAIL.split('@')[0].upper()
            
        print(f"⚠️ Creating new Faculty entry for {TARGET_EMAIL}...")
        
        # Create User first
        username = TARGET_EMAIL.split('@')[0]
        if User.objects.filter(username=username).exists():
             user = User.objects.get(username=username)
             user.set_password(DEFAULT_PASS)
             user.save()
             print(f"   - Found existing user '{username}', updated password.")
        else:
             user = User.objects.create_user(username=username, email=TARGET_EMAIL, password=DEFAULT_PASS)
             print(f"   - Created new user '{username}'")
             
        # Create Faculty
        fac = Faculty.objects.create(
            faculty_id=new_id,
            name="Kannan RSR", # Placeholder name
            email=TARGET_EMAIL,
            department="Unknown",
            user=user
        )
        print(f"✅ Created Faculty: {fac.name} (ID: {fac.faculty_id})")

    # 3. Final Verification
    from django.contrib.auth import authenticate
    user = User.objects.get(email=TARGET_EMAIL)
    auth_user = authenticate(username=user.username, password=DEFAULT_PASS)
    if auth_user:
        print(f"🎉 FINAL CHECK: Login Successful against username '{user.username}'!")
    else:
        print(f"FAILED: Login check failed even after reset.")

if __name__ == "__main__":
    try:
        run_debug()
    except Exception as e:
        print(f"ERROR: {e}")
