from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.faculty_login, name='faculty_login'),
    path('dashboard/', views.faculty_dashboard, name='faculty_dashboard'),
    path('availability/', views.faculty_availability, name='faculty_availability'),
    path('student_hall_seating/', views.student_hall_seating, name='student_hall_seating'),
    path('allocation_status/', views.allocation_status, name='allocation_status'),
    path('substitute/', views.substitute_faculty, name='substitute_faculty'),
    path('mark_availability/', views.mark_availability, name='mark_availability'),
]
