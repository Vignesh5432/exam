
import sys
import traceback

with open('test_log.txt', 'w') as log_file:
    try:
        import os
        import json
        import django
        from django.conf import settings
        from django.test import RequestFactory
        
        # Configure env
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
        django.setup()

        from django.contrib.auth.models import User
        from faculty.models import Faculty
        from faculty.views import faculty_login

        # Get a Faculty
        fac = Faculty.objects.first()
        if not fac:
            log_file.write("No faculty found!\n")
            exit()

        log_file.write(f"Testing login for: {fac.faculty_id}\n")

        # Create Request
        factory = RequestFactory()
        data = {
            'faculty_id': fac.faculty_id,
            'password': 'password123' 
        }

        request = factory.post(
            '/api/faculty/login/', 
            data=json.dumps(data), 
            content_type='application/json'
        )

        # Add session
        from django.contrib.sessions.middleware import SessionMiddleware
        middleware = SessionMiddleware(lambda x: None)
        middleware.process_request(request)
        request.session.save()

        # Call View
        response = faculty_login(request)
        log_file.write(f"Status Code: {response.status_code}\n")
        log_file.write(f"Response Body: {response.content.decode('utf-8')}\n")

        if response.status_code == 200:
            log_file.write("✅ Login Test Passed\n")
        else:
            log_file.write("❌ Login Test Failed\n")

    except Exception:
        traceback.print_exc(file=log_file)
