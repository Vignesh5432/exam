from django.core.management.base import BaseCommand
from faculty.models import Faculty
import pandas as pd
import os


class Command(BaseCommand):
    help = 'Load faculty data from FACULTY_DATASET Excel file into database (one-time)'

    def handle(self, *args, **options):
        # Check if faculty data already exists
        if Faculty.objects.exists():
            self.stdout.write(self.style.WARNING(
                f'Faculty table already has {Faculty.objects.count()} records. Skipping load.'
            ))
            return

        # Path to the faculty dataset Excel file
        file_path = r'D:\integration\FACULTY_DATASET (1).xlsx'
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(
                f'Faculty dataset file not found at: {file_path}'
            ))
            return

        try:
            xls = pd.ExcelFile(file_path)
            total_loaded = 0
            
            self.stdout.write(self.style.SUCCESS(
                f'Found {len(xls.sheet_names)} department sheets: {", ".join(xls.sheet_names)}'
            ))

            for sheet_name in xls.sheet_names:
                df = pd.read_excel(xls, sheet_name=sheet_name)
                
                # Normalize column names
                df.columns = df.columns.str.strip().str.upper()
                
                # Remove completely empty rows
                df = df.dropna(how='all')
                
                loaded_in_sheet = 0
                
                for _, row in df.iterrows():
                    # Get employee code (try multiple column name variations)
                    emp_code = None
                    for col in ['EMP CODE', 'EMPLOYEE CODE', 'FACULTY ID', 'ID']:
                        if col in df.columns and pd.notna(row.get(col)):
                            emp_code = str(row[col]).strip()
                            break
                    
                    # Get name
                    name = None
                    for col in ['NAME', 'FACULTY NAME']:
                        if col in df.columns and pd.notna(row.get(col)):
                            name = str(row[col]).strip()
                            break
                    
                    # Skip if essential fields are missing
                    if not emp_code or not name or name.lower() == 'nan':
                        continue
                    
                    # Get email (optional)
                    email = None
                    for col in ['KITE MAIL ID', 'EMAIL', 'E-MAIL', 'MAIL']:
                        if col in df.columns and pd.notna(row.get(col)):
                            email = str(row[col]).strip()
                            break
                    
                    # Generate email if not provided
                    if not email or email.lower() == 'nan':
                        email = f"{emp_code}@kgkite.ac.in"
                    
                    # Get designation (optional)
                    designation = 'Faculty'
                    for col in ['DESIGNATION', 'POSITION']:
                        if col in df.columns and pd.notna(row.get(col)):
                            designation = str(row[col]).strip()
                            break
                    
                    # Get mobile (optional)
                    mobile = None
                    for col in ['MOBILE NUMBER', 'MOBILE', 'PHONE']:
                        if col in df.columns and pd.notna(row.get(col)):
                            mobile = str(row[col]).strip()
                            break
                    
                    # Create or update faculty record
                    faculty, created = Faculty.objects.update_or_create(
                        faculty_id=emp_code,
                        defaults={
                            'name': name,
                            'email': email,
                            'department': sheet_name.strip(),
                            'designation': designation,
                            'mobile': mobile if mobile and mobile.lower() != 'nan' else None
                        }
                    )
                    
                    if created:
                        loaded_in_sheet += 1
                        total_loaded += 1
                
                self.stdout.write(
                    f'  ✓ {sheet_name}: Loaded {loaded_in_sheet} faculty members'
                )
            
            self.stdout.write(self.style.SUCCESS(
                f'\n✅ Successfully loaded {total_loaded} faculty members from Excel into database!'
            ))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(
                f'Error loading faculty data: {str(e)}'
            ))
            import traceback
            self.stdout.write(traceback.format_exc())
