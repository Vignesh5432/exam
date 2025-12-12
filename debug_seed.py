
import os
import django
import csv
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from faculty.models import Faculty
from django.contrib.auth.models import User

print(f"Current Faculty Count: {Faculty.objects.count()}")

csv_path = os.path.abspath(os.path.join(os.getcwd(), '..', '..', 'faculty_credentials.csv'))
print(f"Checking CSV at: {csv_path}")

if os.path.exists(csv_path):
    print("CSV exists.")
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        row = next(reader)
        print(f"First row: {row}")
else:
    print("CSV NOT FOUND!")

# Try manual creation
if Faculty.objects.count() == 0:
    print("Attempting manual creation of one faculty...")
    try:
        user, _ = User.objects.get_or_create(username='TEST001', email='test@test.com')
        user.set_password('password123')
        user.save()
        
        fac = Faculty.objects.create(
            user=user,
            faculty_id='TEST001',
            name='Test Faculty',
            email='test@test.com',
            department='CSE',
            designation='Prof'
        )
        print(f"Created: {fac}")
    except Exception as e:
        print(f"Creation failed: {e}")

print(f"Final Faculty Count: {Faculty.objects.count()}")
