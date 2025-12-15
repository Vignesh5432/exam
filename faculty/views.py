from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth import authenticate, login, logout
import json
from .models import Faculty

@csrf_exempt
@require_http_methods(["POST"])
def faculty_login(request):
    """Handle faculty login (Email or ID)."""
    try:
        data = json.loads(request.body)
        identifier = data.get('faculty_id', '').strip() # We will use this field for Email OR ID
        password = data.get('password', '')
        
        if not identifier or not password:
            return JsonResponse({
                'success': False,
                'error': 'Email/ID and Password are required'
            }, status=400)
            
        print(f"LOGIN_ATTEMPT: identifier='{identifier}'")
        
        # Try to find faculty by Email OR Faculty ID
        user = None
        faculty = None
        
        # 1. Try by Email (Case Insensitive)
        try:
            faculty = Faculty.objects.get(email__iexact=identifier)
            print(f"  -> Found Faculty by email: {faculty.email} (User: {faculty.user})")
            user = faculty.user
        except Faculty.DoesNotExist:
            print(f"  -> No Faculty found by email '{identifier}'")
            pass
            
        # 2. Try by Faculty ID
        if not user:
            try:
                faculty = Faculty.objects.get(faculty_id__iexact=identifier)
                print(f"  -> Found Faculty by ID: {faculty.faculty_id}")
                user = faculty.user
            except Faculty.DoesNotExist:
                pass
        
        if user:
             print(f"  -> Authenticating user '{user.username}'...")
             auth_user = authenticate(request, username=user.username, password=password)
             print(f"  -> Auth Result: {auth_user}")
             
             if auth_user and auth_user.is_active:
                 login(request, auth_user)
                 return JsonResponse({
                    'success': True,
                    'message': 'Login successful',
                    'data': {
                        'faculty_id': faculty.faculty_id,
                        'name': faculty.name,
                        'department': faculty.department
                    },
                    'redirect_url': '/api/faculty/dashboard/' 
                })
             else:
                 print("  -> Auth failed or inactive.")

        return JsonResponse({
            'success': False,
            'error': 'Invalid credentials (Email not linked or wrong password)'
        }, status=401)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@csrf_exempt
def faculty_dashboard(request):
    """Render Faculty Dashboard with Rich Assignments Data - Updated for HOD/Dean/Principal."""
    if not request.user.is_authenticated:
         return JsonResponse({'error': 'Unauthorized'}, status=403)
         
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
        return render(request, 'faculty_dashboard.html', {'error': 'Profile not found'})
        
    from .models import FacultyAssignment
    from exams.models import Room, ExamRecord, Dataset
    from django.db.models import Count
    from django.utils import timezone
    
    # Check if any active dataset exists for students
    active_dataset = Dataset.objects.filter(is_active_for_students=True).first()
    if not active_dataset:
        return render(request, 'faculty_dashboard.html', {
            'error': 'No active exam data available',
            'message': 'No data is currently available. Please check back later.'
        })
    
    # Check if faculty is HOD/DEAN/PRINCIPAL
    designation_upper = faculty.designation.upper()
    is_senior = any(title in designation_upper for title in ['HOD', 'DEAN', 'PRINCIPAL'])
    
    # Get TODAY's date
    today = timezone.now().date()
    
    # Get today's duty
    today_assignment = FacultyAssignment.objects.filter(
        faculty=faculty,
        exam_date=today
    ).first()
    
    # 1. Basic Stats
    assignments_qs = FacultyAssignment.objects.filter(faculty=faculty).order_by('exam_date', 'session')
    
    total = assignments_qs.count()
    confirmed = assignments_qs.filter(status='Confirmed').count()
    pending = assignments_qs.filter(status='Pending').count()
    
    stats = {
        'total': total,
        'confirmed': confirmed,
        'pending': pending
    }
    
    # 2. Today's Duty Info
    today_duty = None
    squad_on_duty = False
    
    if today_assignment:
        if today_assignment.duty_type == 'Squad':
            squad_on_duty = True
            today_duty = {
                'type': 'Squad',
                'hall': today_assignment.hall_number,
                'session': today_assignment.session,
                'is_substituted': today_assignment.is_substituted,
                'substitute': today_assignment.substitute_faculty.name if today_assignment.substitute_faculty else None,
                'unavailable_reason': today_assignment.unavailability_reason
            }
        else:
            # Get course/student details for hall duty
            students = ExamRecord.objects.filter(
                exam_date=today,
                exam_session=today_assignment.session,
                exam_hall_number=today_assignment.hall_number
            )
            
            course_info = students.values('course_code', 'course_title').first()
            
            today_duty = {
                'type': 'Hall',
                'hall': today_assignment.hall_number,
                'session': today_assignment.session,
                'course_code': course_info.get('course_code', 'N/A') if course_info else 'N/A',
                'course_name': course_info.get('course_title', 'N/A') if course_info else 'N/A',
                'total_students': students.count(),
                'is_substituted': today_assignment.is_substituted,
                'substitute': today_assignment.substitute_faculty.name if today_assignment.substitute_faculty else None,
                'unavailable_reason': today_assignment.unavailability_reason,
                'duty_status': 'Substituted' if today_assignment.is_substituted else 'Normal'
            }
    
    # 4. Enrich Allocations (for table view)
    allocations = []
    for assign in assignments_qs:
        # Get Room Details
        try:
            room = Room.objects.get(room_number=assign.hall_number)
            capacity = room.capacity
        except Room.DoesNotExist:
            capacity = 'N/A'
            
        # Get Student Distribution
        students = ExamRecord.objects.filter(
            exam_date=assign.exam_date,
            exam_session=assign.session,
            exam_hall_number=assign.hall_number
        )
        
        dept_dist = {}
        student_count = students.count()
        if student_count > 0:
            dept_dist['Students'] = student_count
            
        allocations.append({
            'hall_number': assign.hall_number,
            'floor_number': 'N/A',
            'exam_date': assign.exam_date,
            'session': assign.session,
            'faculty_assigned': faculty.name,
            'capacity': capacity,
            'dept_distribution': dept_dist,
            'status': assign.status,
            'duty_type': assign.duty_type,
            'is_substituted': assign.is_substituted
        })
    
    context = {
        'faculty': faculty,
        'stats': stats,
        'allocations': allocations,
        'is_senior': is_senior,
        'squad_on_duty': squad_on_duty,
        'today_duty': today_duty,
        'today': today
    }
    return render(request, 'faculty_dashboard.html', context)

@csrf_exempt
def faculty_availability(request):
    if not request.user.is_authenticated:
        return render(request, 'login.html')
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
         return render(request, 'login.html')
         
    from .models import FacultyAvailability
    # Get all availability records
    availabilities = FacultyAvailability.objects.filter(faculty=faculty).order_by('exam_date')
    
    # Format for template
    data = []
    for a in availabilities:
        data.append({
            'availability_id': a.id,
            'exam_date': a.exam_date,
            'is_available': a.is_available,
            'status': 'Available' if a.is_available else 'Not Available',
            'action_text': 'Mark Not Available' if a.is_available else 'Mark Available'
        })
        
    return render(request, 'faculty_availability.html', {'availabilities': data})

# faculty_allocation_view has been removed - replaced with student_hall_seating

@csrf_exempt
def allocation_status(request):
    if not request.user.is_authenticated: return render(request, 'login.html')
    try:
        faculty = Faculty.objects.get(user=request.user)
    except:
        return render(request, 'login.html')
        
    from .models import FacultyAssignment
    from exams.models import Room, ExamRecord

    qs = FacultyAssignment.objects.filter(faculty=faculty)
    
    stats = {
        'total': qs.count(),
        'confirmed': qs.filter(status='Confirmed').count(),
        'pending': qs.filter(status='Pending').count(),
        'cancelled': qs.filter(status='Cancelled').count()
    }
    
    hall_summary = []
    for assign in qs:
        # Simple student count
        count = ExamRecord.objects.filter(exam_date=assign.exam_date, exam_hall_number=assign.hall_number).count()
        hall_summary.append({
            'hall': assign.hall_number,
            'floor': 'N/A',
            'faculty': faculty.name,
            'students': count,
            'exam_date': assign.exam_date,
            'session': assign.session
        })

    return render(request, 'allocation_status.html', {'stats': stats, 'hall_summary': hall_summary})

@csrf_exempt
def substitute_faculty(request):
    """View for managing substitutions - faculty can mark unavailable and see substitute."""
    if not request.user.is_authenticated:
        return render(request, 'login.html')
    
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
        return render(request, 'login.html')
    
    # Check if HOD/DEAN/PRINCIPAL - they don't have access to this
    designation_upper = faculty.designation.upper()
    is_senior = any(title in designation_upper for title in ['HOD', 'DEAN', 'PRINCIPAL'])
    
    if is_senior:
        return JsonResponse({'error': 'HOD/DEAN/PRINCIPAL cannot access substitution page'}, status=403)
    
    from .models import FacultyAssignment
    from django.utils import timezone
    
    today = timezone.now().date()
    
    # Get today's assignment
    today_assignment = FacultyAssignment.objects.filter(
        faculty=faculty,
        exam_date=today,
        duty_type='Hall'  # Only hall duties can be substituted
    ).first()
    
    context = {
        'faculty': faculty,
        'today_assignment': today_assignment,
        'today': today
    }
    
    return render(request, 'substitute_faculty.html', context)

@csrf_exempt
@require_http_methods(["POST"])
def mark_availability(request):
    """Handle faculty marking themselves unavailable and trigger auto-substitution."""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Unauthorized'}, status=401)
    
    try:
        faculty = Faculty.objects.get(user=request.user)
        data = json.loads(request.body)
        
        assignment_id = data.get('assignment_id')
        is_available = data.get('is_available', True)
        reason = data.get('reason', '')
        
        from .models import FacultyAssignment
        
        assignment = FacultyAssignment.objects.get(id=assignment_id, faculty=faculty)
        
        if not is_available:
            # Mark as unavailable
            assignment.is_available = False
            assignment.unavailability_reason = reason
            
            # Trigger auto-substitution
            substitute = find_substitute_faculty(assignment, faculty)
            
            if substitute:
                assignment.substitute_faculty = substitute
                assignment.is_substituted = True
                assignment.save()
                
                return JsonResponse({
                    'success': True,
                    'message': f'Marked unavailable. {substitute.name} has been assigned as substitute.',
                    'substitute': {
                        'name': substitute.name,
                        'faculty_id': substitute.faculty_id,
                        'department': substitute.department
                    }
                })
            else:
                assignment.save()
                return JsonResponse({
                    'success': True,
                    'message': 'Marked unavailable. No suitable substitute found. Admin will be notified.',
                    'substitute': None
                })
        else:
            # Mark as available again
            assignment.is_available = True
            assignment.unavailability_reason = None
            assignment.substitute_faculty = None
            assignment.is_substituted = False
            assignment.save()
            
            return JsonResponse({
                'success': True,
                'message': 'Marked as available. Substitution removed.'
            })
            
    except FacultyAssignment.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Assignment not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


def find_substitute_faculty(assignment, original_faculty):
    """
    Find suitable substitute faculty based on rules:
    - Same department
    - Exclude HOD/DEAN/PRINCIPAL
    - Highest duties remaining
    - Bottom-to-top order
    """
    from .models import FacultyAssignment
    
    # Get all faculty from same department
    same_dept_faculty = Faculty.objects.filter(department=original_faculty.department).exclude(
        id=original_faculty.id
    )
    
    # Exclude senior positions
    eligible_faculty = []
    for fac in same_dept_faculty:
        designation_upper = fac.designation.upper()
        if not any(title in designation_upper for title in ['HOD', 'DEAN', 'PRINCIPAL']):
            eligible_faculty.append(fac)
    
    if not eligible_faculty:
        return None
    
    # Get duties remaining for each
    faculty_duties = []
    for fac in eligible_faculty:
        # Check if they already have duty on this date/session
        has_duty = FacultyAssignment.objects.filter(
            faculty=fac,
            exam_date=assignment.exam_date,
            session=assignment.session
        ).exists()
        
        if not has_duty:
            # Get their latest duties_remaining count
            latest_assignment = FacultyAssignment.objects.filter(faculty=fac).order_by('-exam_date').first()
            duties_remaining = latest_assignment.duties_remaining if latest_assignment else 5
            
            faculty_duties.append({
                'faculty': fac,
                'duties_remaining': duties_remaining
            })
    
    if not faculty_duties:
        return None
    
    # Sort by duties remaining (descending) - highest first
    faculty_duties.sort(key=lambda x: x['duties_remaining'], reverse=True)
    
    return faculty_duties[0]['faculty']


@csrf_exempt
def student_hall_seating(request):
    """NEW PAGE: Show student hall seating for faculty's assigned halls today."""
    if not request.user.is_authenticated:
        return render(request, 'login.html')
    
    try:
        faculty = Faculty.objects.get(user=request.user)
    except Faculty.DoesNotExist:
        return render(request, 'login.html')
    
    from .models import FacultyAssignment
    from exams.models import ExamRecord
    from django.utils import timezone
    
    today = timezone.now().date()
    
    # Get today's hall assignment
    today_assignment = FacultyAssignment.objects.filter(
        faculty=faculty,
        exam_date=today,
        duty_type='Hall'  # Only hall duties have student seating
    ).first()
    
    students = []
    hall_info = None
    
    if today_assignment:
        # Get all students in this hall
        students_qs = ExamRecord.objects.filter(
            exam_date=today,
            exam_session=today_assignment.session,
            exam_hall_number=today_assignment.hall_number
        ).order_by('exam_seat_number')
        
        students = list(students_qs.values(
            'register_no', 'student_name', 'course_code', 
            'course_title', 'exam_seat_number'
        ))
        
        # Extract department from register number
        for student in students:
            reg_no = student['register_no']
            # Extract dept code (usually 3 letters in register number)
            dept_code = ''.join([c for c in reg_no if c.isalpha()])[-3:] if len(reg_no) >= 6 else 'N/A'
            student['department'] = dept_code.upper()
        
        hall_info = {
            'hall_number': today_assignment.hall_number,
            'session': today_assignment.session,
            'total_students': len(students)
        }
    
    context = {
        'faculty': faculty,
        'hall_info': hall_info,
        'students': students,
        'today': today
    }
    
    return render(request, 'student_hall_seating.html', context)

