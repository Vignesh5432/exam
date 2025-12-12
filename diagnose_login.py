
import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from faculty.models import Faculty
from django.contrib.auth.models import User
from django.contrib.auth import authenticate

TARGET = "kannan.rsr@kgkite.ac.in"
PASS = "faculty@12345"

def diagnose():
    print(f"--- DIAGNOSIS FOR: {TARGET} ---")
    
    # 1. Exact Match
    try:
        fac = Faculty.objects.get(email=TARGET)
        print(f"✅ Faculty found by exact email.")
        print(f"   Name: {fac.name}, ID: {fac.faculty_id}")
        
        if fac.user:
            print(f"✅ User linked: {fac.user.username} (Active: {fac.user.is_active})")
            
            # Check Password
            if fac.user.check_password(PASS):
                print(f"✅ Password '{PASS}' is CORRECT.")
            else:
                print(f"❌ Password check FAILED.")
                
            # Authenticate
            user = authenticate(username=fac.user.username, password=PASS)
            if user:
                print(f"✅ authenticate() returned User.")
            else:
                print(f"❌ authenticate() returned None (Check backend/is_active).")
                
        else:
            print(f"❌ Faculty found but NO USER linked.")
            
    except Faculty.DoesNotExist:
        print(f"❌ Faculty NOT found by exact email.")
        # Try iexact
        facs = Faculty.objects.filter(email__iexact=TARGET)
        if facs.exists():
            print(f"⚠️ But {facs.count()} found via case-insensitive match (iexact).")
            for f in facs:
                print(f"   - {f.email}")
        else:
            print(f"❌ No match even with iexact.")

diagnose()
