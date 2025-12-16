"""
URL configuration for exam_portal project.
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from exams.api_upload import upload_student_seating

urlpatterns = [
    # CRITICAL: API routes MUST come before admin to prevent hijacking
    path('api/admin/upload-student-seating/', upload_student_seating),
    
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='login.html'), name='login'),
    path('api/', include('exams.urls')),
    path('api/faculty/', include('faculty.urls')),
]
