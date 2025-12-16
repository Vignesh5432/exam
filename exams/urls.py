from django.urls import path
from . import views

urlpatterns = [
    path('student/login/', views.student_login, name='student_login'),
    path('admin/login/', views.admin_login, name='admin_login'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/records/', views.get_all_records, name='get_all_records'),
    path('admin/records/<int:record_id>/', views.get_record, name='get_record'),
    path('admin/records/create/', views.create_record, name='create_record'),
    path('admin/records/<int:record_id>/update/', views.update_record, name='update_record'),
    path('admin/records/<int:record_id>/delete/', views.delete_record, name='delete_record'),
    path('admin/rooms/', views.get_rooms, name='get_rooms'),
    path('admin/rooms/<int:room_id>/toggle/', views.toggle_room_status, name='toggle_room_status'),
    path('admin/rooms/add/', views.add_room, name='add_room'),
    path('admin/upload/', views.upload_csv, name='upload_csv'),
    path('admin/generate-seating/', views.generate_seating_api, name='generate_seating'),
    path('admin/refresh-allocation/', views.refresh_allocation, name='refresh_allocation'),
    path('admin/upload_faculty_data/', views.upload_faculty_data, name='upload_faculty_data'),
    path('admin/faculty_assignments/', views.faculty_assignments_view, name='faculty_assignments_view'),
    path('admin/department_faculty_count/', views.department_faculty_count_page, name='department_faculty_count_page'),
    path('admin/fetch_department_faculty/', views.fetch_department_faculty, name='fetch_department_faculty'),
    path('admin/logout/', views.admin_logout, name='admin_logout'),
    
    # New Admin Module URLs
    path('api/exams/upload-student-seating/', views.upload_student_seating, name='upload_student_seating'),
    path('api/admin/activate-dataset/', views.activate_dataset, name='activate_dataset'),
    path('api/admin/active-status/', views.get_active_status, name='get_active_status'),
    path('api/admin/refresh-allocation/', views.refresh_allocation_new, name='refresh_allocation_new'),
    path('api/admin/view-faculty-assignments/', views.view_faculty_assignments_page, name='view_faculty_assignments_page'),
    path('api/admin/faculty-data/', views.manage_faculty_data_page, name='manage_faculty_data_page'),
    path('api/admin/fetch-faculty/', views.fetch_faculty_by_department, name='fetch_faculty_by_department'),
]
