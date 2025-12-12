
from django.core.management.base import BaseCommand
from faculty.models import Faculty, FacultyAvailability
from exams.models import ExamRecord
from datetime import date, timedelta

class Command(BaseCommand):
    help = 'Seeds faculty availability based on exam dates'

    def handle(self, *args, **kwargs):
        # 1. Get all unique exam dates from ExamRecord
        exam_dates = ExamRecord.objects.values_list('exam_date', flat=True).distinct()
        if not exam_dates:
            self.stdout.write(self.style.WARNING("No ExamRecords found. Cannot seed availability."))
            return

        self.stdout.write(f"Found exam dates: {list(exam_dates)}")
        
        # 2. Get all faculty
        faculties = Faculty.objects.all()
        self.stdout.write(f"Seeding availability for {faculties.count()} faculty members...")
        
        count = 0
        for fac in faculties:
            for d in exam_dates:
                # Default to Available
                obj, created = FacultyAvailability.objects.get_or_create(
                    faculty=fac,
                    exam_date=d,
                    defaults={'is_available': True}
                )
                if created:
                    count += 1
        
        self.stdout.write(self.style.SUCCESS(f"Created {count} availability records."))
