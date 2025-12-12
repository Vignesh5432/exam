
import sys
import traceback
import os
import json
import django
from django.conf import settings
from django.test import RequestFactory

# Setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from faculty.models import Faculty, FacultyAssignment
from faculty.views import faculty_login, faculty_dashboard
from django.contrib.sessions.middleware import SessionMiddleware

def test_login_and_dashboard():
    print("--- Starting Verification ---")
    
    # 1. Get a Faculty
    fac = Faculty.objects.first()
    if not fac:
        print("❌ No faculty found!")
        return

    print(f"Testing with Faculty: {fac.name} (ID: {fac.faculty_id}, Email: {fac.email})")

    # 2. Test Login with EMAIL
    print(f"\n[Test 1] Login with Email: {fac.email}")
    factory = RequestFactory()
    data = {'faculty_id': fac.email, 'password': 'password123'} # Using Email in 'faculty_id' field
    
    request = factory.post('/api/faculty/login/', data=json.dumps(data), content_type='application/json')
    middleware = SessionMiddleware(lambda x: None)
    middleware.process_request(request)
    request.session.save()
    
    response = faculty_login(request)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("✅ Login Successful")
    else:
        print(f"❌ Login Failed: {response.content}")
        return

    # 3. Test Dashboard Data
    print(f"\n[Test 2] Fetch Dashboard")
    # Simulate authenticated request
    request = factory.get('/api/faculty/dashboard/')
    request.user = fac.user # Manually attach user
    
    response = faculty_dashboard(request)
    print(f"Status: {response.status_code}")
    content = response.content.decode('utf-8')
    
    if fac.name in content:
        print(f"✅ Dashboard contains Faculty Name: {fac.name}")
    else:
        print(f"❌ Dashboard missing Faculty Name")

    # Check for assignments
    assignments = FacultyAssignment.objects.filter(faculty=fac)
    print(f"Found {assignments.count()} assignments in DB")
    
    if assignments.exists():
        first_hall = assignments.first().hall_number
        if first_hall in content:
             print(f"✅ Dashboard contains assignment hall: {first_hall}")
        else:
             print(f"❌ Dashboard missing assignment data")
    else:
        print("ℹ️ No assignments to verify in HTML")

if __name__ == "__main__":
    try:
        test_login_and_dashboard()
    except Exception:
        traceback.print_exc()
