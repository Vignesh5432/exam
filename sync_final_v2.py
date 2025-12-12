
import os
import django
import csv
import sys

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from faculty.models import Faculty
from django.contrib.auth.models import User

# Absolute path to ensure we hit the right file
CSV_PATH = os.path.abspath(os.path.join(os.getcwd(), '../../faculty_credentials.csv'))
DEFAULT_PASS = 'faculty@12345'

def sync_users():
    print(f"--- SYNC V2 STARTING ---")
    print(f"Target CSV: {CSV_PATH}")
    
    if not os.path.exists(CSV_PATH):
        print(f"❌ FATAL: CSV File not found at {CSV_PATH}")
        return

    # Use utf-8-sig to handle BOM if present
    try:
        with open(CSV_PATH, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            
            # Print headers to debug
            print(f"CSV Headers: {reader.fieldnames}")
            
            count = 0
            for row in reader:
                count += 1
                # Flexible key access in case of whitespace
                email = None
                for key in row.keys():
                    if key and 'email' in key.lower().strip():
                        email = row[key]
                        break
                
                if not email:
                    print(f"⚠️ Row {count}: No email found in row: {row}")
                    continue
                    
                email = email.strip()
                if not email: 
                    continue

                username = email.split('@')[0]
                # Sanitization
                username = "".join(c for c in username if c.isalnum() or c in ['.', '_', '-']).lower()

                # 1. User
                user, created = User.objects.get_or_create(username=username)
                if created:
                    user.email = email
                    user.set_password(DEFAULT_PASS)
                    user.save()
                    print(f"   [+] User Created: {username}")
                else:
                    # Always ensure password is set correctly logic
                    user.set_password(DEFAULT_PASS)
                    user.email = email
                    user.is_active = True
                    user.save()
                    # print(f"   [.] User Updated: {username}")

                # 2. Faculty
                fac = Faculty.objects.filter(email__iexact=email).first()
                if not fac:
                    fac = Faculty.objects.create(
                        faculty_id=f"FAC{user.id:04d}", 
                        name=username.replace('.', ' ').title(),
                        email=email,
                        department="General",
                        user=user
                    )
                    print(f"   [+] Faculty Created: {email}")
                else:
                    if fac.user != user:
                        fac.user = user
                        fac.save()
                        print(f"   [~] Faculty Relinked: {email}")
    
    except Exception as e:
        print(f"❌ ERROR reading CSV: {e}")

    print(f"--- SYNC COMPLETED (Processed {count} rows) ---")

if __name__ == "__main__":
    sync_users()
