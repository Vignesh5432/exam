import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from faculty.models import Faculty
from django.contrib.auth.models import User

DEFAULT_PASSWORD = 'faculty123'

print("Updating existing faculty user accounts...")
print("=" * 60)

# Get all existing faculty records
faculties = Faculty.objects.all()

if not faculties:
    print("❌ No faculty records found in database!")
    print("Please upload faculty data first using admin dashboard.")
else:
    updated_count = 0
    created_count = 0
    
    for faculty in faculties:
        email = faculty.email
        faculty_name = faculty.name
        
        # Use email as username
        username = email
        
        try:
            # Get or create user with email as username
            user, user_created = User.objects.get_or_create(username=username)
            user.email = email
            user.set_password(DEFAULT_PASSWORD)
            user.save()
            
            # Link user to faculty if not already linked
            if faculty.user != user:
                faculty.user = user
                faculty.save()
            
            if user_created:
                created_count += 1
                status = "✅ CREATED USER"
            else:
                updated_count += 1
                status = "🔄 UPDATED PASSWORD"
            
            print(f"{status}")
            print(f"   Name: {faculty_name}")
            print(f"   Email/Username: {username}")
            print(f"   Faculty ID: {faculty.faculty_id}")
            print(f"   Department: {faculty.department}")
            print(f"   Designation: {faculty.designation}")
            print(f"   Password: {DEFAULT_PASSWORD}")
            print()
            
        except Exception as e:
            print(f"❌ ERROR for {email}: {str(e)}")
            print()
    
    print("=" * 60)
    print(f"Summary:")
    print(f"  Users Created: {created_count}")
    print(f"  Passwords Updated: {updated_count}")
    print(f"  Total Faculty: {faculties.count()}")
    print()
    print(f"✅ All faculty can now login with:")
    print(f"   Username: Their email address (e.g., faculty@kgkite.ac.in)")
    print(f"   Password: {DEFAULT_PASSWORD}")
    print()
    print(f"Faculty Login URL: http://127.0.0.1:8000/api/faculty/login/")
