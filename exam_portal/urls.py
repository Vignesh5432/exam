"""
URL configuration for exam_portal project.
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='login.html'), name='login'),
    path('api/', include('exams.urls')),
    path('api/faculty/', include('faculty.urls')),
]
