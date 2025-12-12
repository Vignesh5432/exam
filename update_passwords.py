
import os
import django
from django.contrib.auth.models import User
from faculty.models import Faculty

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

NEW_PASSWORD = 'faculty@12345'

users_updated = 0

# Get all users linked to Faculty profiles
faculty_users = User.objects.filter(faculty__isnull=False)

print(f"Found {faculty_users.count()} faculty users to update.")

for user in faculty_users:
    user.set_password(NEW_PASSWORD)
    user.save()
    users_updated += 1
    
print(f"Successfully updated {users_updated} faculty passwords to '{NEW_PASSWORD}'.")
