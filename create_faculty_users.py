import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from faculty.models import Faculty
from django.contrib.auth.models import User

# Sample faculty data
faculty_data = [
    {
        'faculty_id': 'FAC001', 
        'name': 'Dr. Anitha M', 
        'email': 'anitha.m@kgkite.ac.in', 
        'department': 'Computer Science', 
        'designation': 'Assistant Professor'
    },
    {
        'faculty_id': 'FAC002', 
        'name': 'Dr. Rajesh Kumar', 
        'email': 'rajesh.k@kgkite.ac.in', 
        'department': 'Mathematics', 
        'designation': 'Assistant Professor'
    },
    {
        'faculty_id': 'FAC003', 
        'name': 'Prof. Priya Sharma', 
        'email': 'priya.s@kgkite.ac.in', 
        'department': 'Physics', 
        'designation': 'HOD'
    },
    {
        'faculty_id': 'FAC004', 
        'name': 'Dr. Mohammed Ali', 
        'email': 'mohammed.a@kgkite.ac.in', 
        'department': 'Chemistry', 
        'designation': 'Associate Professor'
    },
]

DEFAULT_PASSWORD = 'faculty123'
print("Creating Faculty Users...")
print("=" * 50)

created_count = 0
updated_count = 0

for fac_data in faculty_data:
    email = fac_data['email']
    username = email.split('@')[0]
    
    try:
        # Create or get user
        user, user_created = User.objects.get_or_create(username=username)
        user.email = email
        user.set_password(DEFAULT_PASSWORD)
        user.save()
        
        # Create or update faculty
        faculty, fac_created = Faculty.objects.update_or_create(
            faculty_id=fac_data['faculty_id'],
            defaults={
                'user': user,
                'name': fac_data['name'],
                'email': email,
                'department': fac_data['department'],
                'designation': fac_data['designation']
            }
        )
        
        if fac_created:
            created_count += 1
            status = "✅ CREATED"
        else:
            updated_count += 1
            status = "🔄 UPDATED"
        
        print(f"{status}: {fac_data['name']}")
        print(f"   Email: {email}")
        print(f"   Username: {username}")
        print(f"   Password: {DEFAULT_PASSWORD}")
        print()
        
    except Exception as e:
        print(f"❌ ERROR for {email}: {str(e)}")
        print()

print("=" * 50)
print(f"Summary:")
print(f"  Created: {created_count}")
print(f"  Updated: {updated_count}")
print(f"  Total: {len(faculty_data)}")
print()
print(f"Default Password: {DEFAULT_PASSWORD}")
print(f"Login URL: http://127.0.0.1:8000/api/faculty/login/")
