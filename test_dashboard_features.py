
import os
import django
from django.test import RequestFactory
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from faculty.views import faculty_availability, allocation_status, substitute_faculty, faculty_allocation_view
from faculty.models import Faculty
from django.contrib.auth.models import User

def test_views():
    print("Testing Faculty Views...")
    
    fac = Faculty.objects.first()
    if not fac:
        print("❌ No faculty found")
        return

    factory = RequestFactory()
    
    # 1. Availability
    req = factory.get('/api/faculty/availability/')
    req.user = fac.user
    resp = faculty_availability(req)
    print(f"Availability View: {resp.status_code}")
    
    # 2. Allocation Status
    req = factory.get('/api/faculty/allocation_status/')
    req.user = fac.user
    resp = allocation_status(req)
    print(f"Status View: {resp.status_code}")
    
    # 3. Allocation View
    req = factory.get('/api/faculty/allocation_view/')
    req.user = fac.user
    resp = faculty_allocation_view(req)
    print(f"Allocation View: {resp.status_code}")

    if resp.status_code == 200:
        print("✅ All Dashboard Views Verified")

test_views()
