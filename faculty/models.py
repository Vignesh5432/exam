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
    
    DUTY_TYPE_CHOICES = [
        ('Hall', 'Hall Invigilation'),
        ('Squad', 'Squad Duty'),
    ]
    
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='assignments')
    # Using specific fields instead of FKs to exams for flexibility/speed in porting
    # But ideally should link to ExamRecord or a new ExamSession model.
    # For now, mirroring the "hall allocation" logic:
    hall_number = models.CharField(max_length=20) # Keeping as char to match legacy
    exam_date = models.DateField()
    session = models.CharField(max_length=20, choices=SESSION_CHOICES)
    status = models.CharField(max_length=20, default='Confirmed')
    duty_type = models.CharField(max_length=20, choices=DUTY_TYPE_CHOICES, default='Hall')
    duties_remaining = models.IntegerField(default=5)
    
    # Substitution fields
    is_available = models.BooleanField(default=True)
    unavailability_reason = models.TextField(null=True, blank=True)
    substitute_faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, blank=True, related_name='substitute_assignments')
    is_substituted = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.faculty.name} - {self.exam_date} ({self.session})"

class DepartmentRotationTracker(models.Model):
    """Track the last position used for faculty selection in each department (bottom-to-top rotation)"""
    department = models.CharField(max_length=100, unique=True)
    last_index = models.IntegerField(default=-1)  # -1 means start from bottom
    last_updated = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.department} - Last Index: {self.last_index}"
