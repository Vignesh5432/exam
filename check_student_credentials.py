"""
Check student credentials in database
"""
import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from exams.models import ExamRecord

print("=" * 80)
print("STUDENT LOGIN CREDENTIALS")
print("=" * 80)

students = ExamRecord.objects.all()[:10]  # Get first 10 students

if students.count() == 0:
    print("\n⚠️  NO STUDENTS FOUND IN DATABASE")
    print("\nTo add students:")
    print("1. Go to Admin Dashboard: http://127.0.0.1:8000/api/admin/dashboard/")
    print("2. Upload student data CSV file")
    print("3. Or use Django admin to add ExamRecord entries")
else:
    print(f"\nTotal students in database: {ExamRecord.objects.count()}")
    print("\n📝 Sample Student Login Credentials:")
    print("-" * 80)
    
    for student in students:
        dob = student.date_of_birth if student.date_of_birth else "NOT SET"
        print(f"\nRegister No: {student.register_no}")
        print(f"Date of Birth: {dob}")
        print(f"Student Name: {student.student_name}")
        print(f"Course: {student.course_code} - {student.course_title}")
        print("-" * 80)

print("\n🔗 Student Login URL: http://127.0.0.1:8000/ (Use Student Login tab)")
print("\n" + "=" * 80)
