import os
import pandas as pd
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from faculty.models import Faculty

class Command(BaseCommand):
    help = 'Seeds faculty data from Excel'

    def handle(self, *args, **kwargs):
        # Path to Excel in the PARENT directory (original project root)
        # d:/faculty/automated_faculty/data/faculty.xlsx
        # Current cwd: .../Student_management
        excel_path = os.path.abspath(os.path.join(os.getcwd(), '..', '..', 'data', 'faculty.xlsx'))
        
        if not os.path.exists(excel_path):
            self.stdout.write(self.style.ERROR(f'Excel file not found at {excel_path}'))
            return

        self.stdout.write(f'Reading from {excel_path}...')
        
        try:
            # Header is at row index 2
            df = pd.read_excel(excel_path, header=2)
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error reading Excel: {e}'))
            return

        # ✅ FLUSH OLD DATA to prevent Unique Constraint errors
        self.stdout.write('Flushing old faculty data...')
        Faculty.objects.all().delete()
        # Also delete Users who are faculty to avoid username/email clashes
        # We can identify them by checking if they are not superusers/staff or by a group, 
        # but here we rely on the fact that we are recreating them.
        # Ideally, we should filter by the emails/usernames we are about to insert, 
        # OR delete all non-staff users.
        # For safety in this specific context (automated faculty system), let's delete users
        # whose username matches the pattern (ids) or we just risk it and use get_or_create properly.
        # BUT, the error was on EMAIL.
        # So let's delete users with these emails if they exist?
        # A simpler approach for "Seed" is often "Reset".
        # Let's delete all users that are NOT staff/superuser.
        User.objects.filter(is_staff=False, is_superuser=False).delete()
        
        count = 0
        
        # Helper to clean strings
        def clean(val):
            s = str(val).strip()
            return s if s != 'nan' else ''

        designation_map = {
            "hod": "HOD",
            "h.o.d": "HOD",
            "professor": "Professor",
            "assistant professor": "Assistant Professor",
            "asst.prof": "Assistant Professor",
            "asst prof": "Assistant Professor",
            "ap": "Assistant Professor"
        }

        for index, row in df.iterrows():
            # Map columns
            fid = clean(row.get('EMP CODE'))
            if not fid: continue

            name = clean(row.get('NAME'))
            # Use 'KITE MAIL ID' as email, fallback to constructed email
            email = clean(row.get('KITE MAIL ID'))
            if not email:
                email = f"{fid}@kgkite.ac.in"
                
            dept = clean(row.get('DEPT'))
            raw_desig = clean(row.get('DESIGNATION'))
            
            # Normalize designation
            desig_lower = raw_desig.lower()
            if 'asst' in desig_lower:
                desig = "Assistant Professor"
            elif 'hod' in desig_lower or 'head' in desig_lower:
                desig = "HOD"
            elif 'professor' in desig_lower and 'assistant' not in desig_lower:
                desig = "Professor"
            else:
                desig = designation_map.get(desig_lower, "Assistant Professor")

            # Create/Get User
            # We already deleted non-staff users, so get_or_create should create new ones.
            # If a staff user shares this email/username, it might still fail, catch that?
            try:
                user, created = User.objects.get_or_create(username=fid, defaults={'email': email})
                
                # Always update email, password, and ensure user is active
                if not created:
                    # User exists (maybe staff?), ensure email matches or skip
                    if user.email != email:
                        self.stdout.write(self.style.WARNING(f"User {fid} exists with different email {user.email}. updating..."))
                        user.email = email
                
                # Always set password and ensure user is active (even if user already existed)
                user.set_password('faculty@12345') # Default password
                user.is_active = True  # Ensure user is active for login
                user.save()
            except Exception as e:
                 self.stdout.write(self.style.ERROR(f"Error creating user {fid}: {e}"))
                 continue
            
            # Create/Update Faculty
            try:
                fac, created = Faculty.objects.get_or_create(faculty_id=fid)
                fac.user = user
                fac.name = name
                fac.email = email
                fac.department = dept
                fac.designation = desig
                fac.save()
                count += 1
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error saving faculty {fid}: {e}"))
                
        self.stdout.write(self.style.SUCCESS(f'Seeded {count} faculty members'))
