import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from faculty.models import Faculty

print("Existing Faculty Records in Database:")
print("=" * 80)

faculties = Faculty.objects.all()

for f in faculties:
    print(f"Faculty ID: {f.faculty_id}")
    print(f"Name: {f.name}")
    print(f"Email: {f.email}")
    print(f"Department: {f.department}")
    print(f"Designation: {f.designation}")
    print(f"Has User: {'Yes - ' + f.user.username if f.user else 'No'}")
    print("-" * 80)

print(f"\nTotal Faculty: {faculties.count()}")
