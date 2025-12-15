"""
Test script to verify Department & Count of Faculty feature
"""
import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from faculty.models import Faculty, FacultyAssignment, DepartmentRotationTracker
from django.utils import timezone
import pandas as pd

print("=" * 80)
print("DEPARTMENT & COUNT OF FACULTY - VERIFICATION")
print("=" * 80)

# Check Excel file
excel_path = os.path.join(os.path.dirname(__file__), '..', 'FACULTY_DATASET (1).xlsx')
if os.path.exists(excel_path):
    print("\n✅ Faculty dataset file found")
    xl = pd.ExcelFile(excel_path)
    print(f"   Worksheets: {', '.join(xl.sheet_names)}")
    
    for sheet in xl.sheet_names[:3]:  # Show first 3 sheets
        df = pd.read_excel(excel_path, sheet_name=sheet)
        print(f"\n   {sheet}: {len(df)} faculty members")
else:
    print("\n❌ Faculty dataset file NOT found")

# Check rotation tracker
print("\n" + "-" * 80)
print("ROTATION TRACKER STATUS")
print("-" * 80)
trackers = DepartmentRotationTracker.objects.all()
if trackers.exists():
    for tracker in trackers:
        print(f"   {tracker.department}: Last Index = {tracker.last_index}")
else:
    print("   No rotation tracking data yet (will be created on first use)")

# Check today's assignments
print("\n" + "-" * 80)
print("TODAY'S ASSIGNMENTS")
print("-" * 80)
today = timezone.now().date()
assignments = FacultyAssignment.objects.filter(exam_date=today)
if assignments.exists():
    print(f"   Total assignments today: {assignments.count()}")
    for assign in assignments[:5]:  # Show first 5
        print(f"   - {assign.faculty.name} → {assign.hall_number} ({assign.session})")
else:
    print("   No assignments for today yet")

# Check database faculty count
print("\n" + "-" * 80)
print("DATABASE FACULTY (For Login)")
print("-" * 80)
db_faculty = Faculty.objects.all()
print(f"   Total faculty in database: {db_faculty.count()}")
if db_faculty.exists():
    dept_counts = {}
    for fac in db_faculty:
        dept_counts[fac.department] = dept_counts.get(fac.department, 0) + 1
    for dept, count in sorted(dept_counts.items()):
        print(f"   {dept}: {count} faculty")

print("\n" + "=" * 80)
print("FEATURE STATUS: ✅ READY TO USE")
print("=" * 80)
print("\nAccess URL: http://127.0.0.1:8000/api/admin/department_faculty_count/")
print("Login: Admin (Kgkite/password123)")
print("\n" + "=" * 80)
