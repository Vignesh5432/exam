
import os
import django
import csv
import sys

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from faculty.models import Faculty
from django.contrib.auth.models import User

CSV_PATH = '../../faculty_credentials.csv'
DEFAULT_PASS = 'faculty@12345'

def sync_users():
    print(f"--- Syncing Faculty from {CSV_PATH} ---")
    
    if not os.path.exists(CSV_PATH):
        print(f"❌ CSV File not found at {CSV_PATH}")
        return

    count_created = 0
    count_updated = 0
    count_failed = 0

    with open(CSV_PATH, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            email = row.get('email', '').strip()
            # If CSV has password column, ignore it and use universal default as requested
            
            if not email:
                continue
                
            username = email.split('@')[0]
            # Simple sanitization for username
            username = "".join(c for c in username if c.isalnum() or c in ['.', '_', '-'])

            try:
                # 1. Ensure User Exists
                user, created = User.objects.get_or_create(username=username)
                if created:
                    user.email = email
                    user.set_password(DEFAULT_PASS)
                    user.save()
                    # print(f"   Created User: {username}")
                else:
                    # Reset password to be sure
                    user.set_password(DEFAULT_PASS)
                    user.save()
                
                # 2. Ensure Faculty Exists and is Linked
                faculty = Faculty.objects.filter(email=email).first()
                if not faculty:
                    # Create Faculty
                    faculty = Faculty.objects.create(
                        faculty_id=f"FAC{user.id:03d}", # Generate ID
                        name=username.replace('.', ' ').title(),
                        email=email,
                        department="General", # Default
                        user=user
                    )
                    count_created += 1
                    print(f"✅ Created Faculty: {email}")
                else:
                    # Update Link
                    if faculty.user != user:
                        faculty.user = user
                        faculty.save()
                        print(f"🔄 Relinked User for: {email}")
                    count_updated += 1
            
            except Exception as e:
                print(f"❌ Failed for {email}: {e}")
                count_failed += 1

    print("-" * 30)
    print(f"Sync Complete.")
    print(f"Created/Fixed: {count_created}")
    print(f"Verified/Updated: {count_updated}")
    print(f"Failed: {count_failed}")

if __name__ == "__main__":
    sync_users()
