
from django.core.management.base import BaseCommand
from faculty.models import Faculty, FacultyAvailability, FacultyAssignment
from exams.models import ExamRecord
from django.db.models import Count
import random

class Command(BaseCommand):
    help = 'Allocates faculty to exam halls based on student records'

    def handle(self, *args, **kwargs):
        # 1. Clear existing assignments
        # FacultyAssignment.objects.all().delete() # Optional: Clear before run
        
        # 2. Group ExamRecords by Date, Session, Hall
        # We need to know which Halls are active on which dates/sessions
        slots = ExamRecord.objects.values('exam_date', 'exam_session', 'exam_hall_number').distinct()
        
        self.stdout.write(f"Found {slots.count()} unique invigilation slots (Hall/Date/Session).")
        
        assignments_count = 0
        
        for slot in slots:
            date = slot['exam_date']
            session = slot['exam_session']
            hall = slot['exam_hall_number']
            
            # Check if already assigned
            if FacultyAssignment.objects.filter(exam_date=date, session=session, hall_number=hall).exists():
                self.stdout.write(f"Skipping {date} {session} {hall} - already assigned.")
                continue

            # Find available faculty
            # Must be available on that date
            # Must Not be HOD (designation check - simplistic)
            # Must Not already be assigned in this session (Morning/Evening)
            
            # Get IDs of faculty assigned in this session on this date
            busy_faculty_ids = FacultyAssignment.objects.filter(
                exam_date=date, 
                session=session
            ).values_list('faculty_id', flat=True)
            
            available_faculty = FacultyAvailability.objects.filter(
                exam_date=date,
                is_available=True
            ).exclude(
                faculty__id__in=busy_faculty_ids
            ).exclude(
                faculty__designation__in=['HOD', 'Head of Department']
            ).select_related('faculty')
            
            staff_list = list(available_faculty)
            if not staff_list:
                self.stdout.write(self.style.ERROR(f"No available faculty for {date} {session} {hall}!"))
                continue
                
            # Randomly pick one
            chosen = random.choice(staff_list).faculty
            
            # Create Assignment
            FacultyAssignment.objects.create(
                faculty=chosen,
                hall_number=hall,
                exam_date=date,
                session=session,
                status='Confirmed'
            )
            self.stdout.write(self.style.SUCCESS(f"Assigned {chosen.name} to {hall} on {date} ({session})"))
            assignments_count += 1
            
        self.stdout.write(self.style.SUCCESS(f"Total Allocations Created: {assignments_count}"))
