from django.db import models
from django.contrib.auth.models import User
from exams.models import Room

class Faculty(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    faculty_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    department = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    mobile = models.CharField(max_length=15, null=True, blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.faculty_id})"

class FacultyAvailability(models.Model):
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE)
    exam_date = models.DateField()
    is_available = models.BooleanField(default=True)
    reason = models.TextField(null=True, blank=True)
    
    class Meta:
        unique_together = ('faculty', 'exam_date')

class FacultyAssignment(models.Model):
    SESSION_CHOICES = [
        ('Morning', 'Morning'),
        ('Evening', 'Evening'),
    ]
    
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE)
    # Using specific fields instead of FKs to exams for flexibility/speed in porting
    # But ideally should link to ExamRecord or a new ExamSession model.
    # For now, mirroring the "hall allocation" logic:
    hall_number = models.CharField(max_length=20) # Keeping as char to match legacy
    exam_date = models.DateField()
    session = models.CharField(max_length=20, choices=SESSION_CHOICES)
    status = models.CharField(max_length=20, default='Confirmed')
    
    def __str__(self):
        return f"{self.faculty.name} - {self.exam_date} ({self.session})"
