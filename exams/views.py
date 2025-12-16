from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime
import json
import csv
import io
from .utils import generate_seating_arrangement

from .models import ExamRecord, Room, Dataset


def admin_dashboard(request):
    """Admin dashboard page with CRUD operations."""
    if not request.user.is_authenticated:
        return redirect('login')
    
    if request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized access'}, status=403)
    
    return render(request, 'admin_dashboard.html')


@csrf_exempt
@require_http_methods(["POST"])
def student_login(request):
    """Handle student login with Register Number and Date of Birth."""
    try:
        data = json.loads(request.body)
        register_no = data.get('register_no', '').strip().upper()
        date_of_birth = data.get('date_of_birth', '')
        
        if not register_no or not date_of_birth:
            return JsonResponse({
                'success': False,
                'error': 'Register Number and Date of Birth are required'
            }, status=400)
        
        # Parse date of birth
        try:
            dob = datetime.strptime(date_of_birth, '%Y-%m-%d').date()
        except ValueError:
            return JsonResponse({
                'success': False,
                'error': 'Invalid date format. Use YYYY-MM-DD'
            }, status=400)
        
        # Query database for matching record
        try:
            exam_record = ExamRecord.objects.get(
                register_no=register_no,
                date_of_birth=dob
            )
            
            # Check if dataset is activated for students
            if exam_record.dataset and not exam_record.dataset.is_active_for_students:
                return JsonResponse({
                    'success': False,
                    'error': 'No data available. Please check back later.'
                }, status=404)
            
            # Return student data
            return JsonResponse({
                'success': True,
                'data': {
                    'record': exam_record.record,
                    'register_no': exam_record.register_no,
                    'student_name': exam_record.student_name,
                    'course_code': exam_record.course_code,
                    'course_title': exam_record.course_title,
                    'exam_date': exam_record.exam_date.strftime('%Y-%m-%d'),
                    'exam_session': exam_record.exam_session,
                    'exam_hall_number': exam_record.exam_hall_number,
                    'exam_seat_number': exam_record.exam_seat_number,
                }
            })
        except ExamRecord.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'No data available. Please check back later.'
            }, status=404)
        except ExamRecord.MultipleObjectsReturned:
            # If multiple records exist, return the first one
            exam_record = ExamRecord.objects.filter(
                register_no=register_no,
                date_of_birth=dob
            ).first()
            
            # Check if dataset is activated for students
            if exam_record.dataset and not exam_record.dataset.is_active_for_students:
                return JsonResponse({
                    'success': False,
                    'error': 'No data available. Please check back later.'
                }, status=404)
            
            return JsonResponse({
                'success': True,
                'data': {
                    'record': exam_record.record,
                    'register_no': exam_record.register_no,
                    'student_name': exam_record.student_name,
                    'course_code': exam_record.course_code,
                    'course_title': exam_record.course_title,
                    'exam_date': exam_record.exam_date.strftime('%Y-%m-%d'),
                    'exam_session': exam_record.exam_session,
                    'exam_hall_number': exam_record.exam_hall_number,
                    'exam_seat_number': exam_record.exam_seat_number,
                }
            })
            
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
@require_http_methods(["POST"])
def admin_login(request):
    """Handle admin login."""
    try:
        data = json.loads(request.body)
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        if not username or not password:
            return JsonResponse({
                'success': False,
                'error': 'Username and password are required'
            }, status=400)
        
        # Authenticate user
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.is_active:
            login(request, user)
            return JsonResponse({
                'success': True,
                'message': 'Login successful',
                'redirect_url': '/api/admin/dashboard/'
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Invalid credentials'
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
@require_http_methods(["GET"])
def get_all_records(request):
    """Get all exam records (Admin only)."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    active_id = request.session.get('active_dataset_id')
    dataset = None
    if active_id:
        try:
            dataset = Dataset.objects.get(id=active_id)
        except Dataset.DoesNotExist:
            pass
            
    if not dataset:
        dataset = Dataset.objects.first() # Fallback to first if none active

    if not dataset:
        return JsonResponse({'success': True, 'data': [], 'message': 'No datasets found'})
        
    records = ExamRecord.objects.filter(dataset=dataset).order_by('-exam_date', 'register_no')
    data = [{
        'record': r.record,
        'register_no': r.register_no,
        'student_name': r.student_name,
        'course_code': r.course_code,
        'course_title': r.course_title,
        'exam_date': r.exam_date.strftime('%Y-%m-%d'),
        'exam_session': r.exam_session,
        'exam_hall_number': r.exam_hall_number,
        'exam_seat_number': r.exam_seat_number,
        'date_of_birth': r.date_of_birth.strftime('%Y-%m-%d') if r.date_of_birth else None,
    } for r in records]
    
    return JsonResponse({
        'success': True, 
        'data': data, 
        'active_dataset': dataset.name
    })


@csrf_exempt
@require_http_methods(["GET"])
def get_record(request, record_id):
    """Get a single exam record by ID."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        record = ExamRecord.objects.get(record=record_id)
        return JsonResponse({
            'success': True,
            'data': {
                'record': record.record,
                'register_no': record.register_no,
                'student_name': record.student_name,
                'course_code': record.course_code,
                'course_title': record.course_title,
                'exam_date': record.exam_date.strftime('%Y-%m-%d'),
                'exam_session': record.exam_session,
                'exam_hall_number': record.exam_hall_number,
                'exam_seat_number': record.exam_seat_number,
                'date_of_birth': record.date_of_birth.strftime('%Y-%m-%d') if record.date_of_birth else None,
            }
        })
    except ExamRecord.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Record not found'}, status=404)


@csrf_exempt
@require_http_methods(["POST"])
def create_record(request):
    """Create a new exam record."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        data = json.loads(request.body)
        
        # Parse date fields
        exam_date = datetime.strptime(data['exam_date'], '%Y-%m-%d').date()
        date_of_birth = None
        if data.get('date_of_birth'):
            date_of_birth = datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date()
        
        record = ExamRecord.objects.create(
            register_no=data['register_no'].strip().upper(),
            student_name=data['student_name'],
            course_code=data['course_code'],
            course_title=data['course_title'],
            exam_date=exam_date,
            exam_session=data['exam_session'],
            exam_hall_number=data['exam_hall_number'],
            exam_seat_number=data['exam_seat_number'],
            date_of_birth=date_of_birth,
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Record created successfully',
            'data': {
                'record': record.record,
                'register_no': record.register_no,
                'student_name': record.student_name,
            }
        }, status=201)
        
    except KeyError as e:
        return JsonResponse({
            'success': False,
            'error': f'Missing required field: {str(e)}'
        }, status=400)
    except ValueError as e:
        return JsonResponse({
            'success': False,
            'error': f'Invalid date format: {str(e)}'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["PUT"])
def update_record(request, record_id):
    """Update an existing exam record."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        record = ExamRecord.objects.get(record=record_id)
        data = json.loads(request.body)
        
        # Update fields if provided
        if 'register_no' in data:
            record.register_no = data['register_no'].strip().upper()
        if 'student_name' in data:
            record.student_name = data['student_name']
        if 'course_code' in data:
            record.course_code = data['course_code']
        if 'course_title' in data:
            record.course_title = data['course_title']
        if 'exam_date' in data:
            record.exam_date = datetime.strptime(data['exam_date'], '%Y-%m-%d').date()
        if 'exam_session' in data:
            record.exam_session = data['exam_session']
        if 'exam_hall_number' in data:
            record.exam_hall_number = data['exam_hall_number']
        if 'exam_seat_number' in data:
            record.exam_seat_number = data['exam_seat_number']
        if 'date_of_birth' in data:
            if data['date_of_birth']:
                record.date_of_birth = datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date()
            else:
                record.date_of_birth = None
        
        record.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Record updated successfully',
            'data': {
                'record': record.record,
                'register_no': record.register_no,
                'student_name': record.student_name,
            }
        })
        
    except ExamRecord.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Record not found'}, status=404)
    except ValueError as e:
        return JsonResponse({
            'success': False,
            'error': f'Invalid date format: {str(e)}'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_record(request, record_id):
    """Delete an exam record."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        record = ExamRecord.objects.get(record=record_id)
        record.delete()
        
        return JsonResponse({
            'success': True,
            'message': 'Record deleted successfully'
        })
        
    except ExamRecord.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Record not found'}, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def get_rooms(request):
    """Get all rooms with their status."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    rooms = Room.objects.all().order_by('room_number')
    data = [{
        'id': r.id,
        'room_number': r.room_number,
        'capacity': r.capacity,
        'is_available': r.is_available
    } for r in rooms]
    
    return JsonResponse({'success': True, 'data': data})


@csrf_exempt
@require_http_methods(["POST"])
def toggle_room_status(request, room_id):
    """Toggle room availability."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        room = Room.objects.get(id=room_id)
        room.is_available = not room.is_available
        room.save()
        return JsonResponse({
            'success': True, 
            'data': {'id': room.id, 'is_available': room.is_available}
        })
    except Room.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Room not found'}, status=404)


@csrf_exempt
@require_http_methods(["POST"])
def upload_csv(request):
    """Upload CSV or Excel and populate ExamRecords."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    if 'file' not in request.FILES:
        return JsonResponse({'success': False, 'error': 'No file uploaded'}, status=400)
    
    uploaded_file = request.FILES['file']
    filename = uploaded_file.name.lower()
    
    if not (filename.endswith('.csv') or filename.endswith('.xls') or filename.endswith('.xlsx')):
        return JsonResponse({'success': False, 'error': 'File type not supported. Please upload CSV or Excel file.'}, status=400)
    
    try:
        # Get active dataset
        active_id = request.session.get('active_dataset_id')
        if not active_id:
            # Try to get most recent dataset
            dataset = Dataset.objects.first()
            if not dataset:
                return JsonResponse({
                    'success': False, 
                    'error': 'No dataset available. Please create a dataset first.'
                }, status=400)
            request.session['active_dataset_id'] = dataset.id
        else:
            try:
                dataset = Dataset.objects.get(id=active_id)
            except Dataset.DoesNotExist:
                return JsonResponse({
                    'success': False, 
                    'error': 'Active dataset not found. Please select a dataset.'
                }, status=400)
        
        # Read file using pandas
        import pandas as pd
        import numpy as np
        
        try:
            if filename.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
        except Exception as e:
            return JsonResponse({'success': False, 'error': f'Failed to read file: {str(e)}'}, status=400)
            
        # Replace NaN with None/Empty string
        df = df.replace({np.nan: None})
        
        created_count = 0
        updated_count = 0
        halls_found = {} # Dictionary to store hall_name -> max_seat
        
        # Normalize column names to lowercase/strip for easier matching
        df.columns = df.columns.str.strip().str.lower()
        
        # Helper to find column regardless of specific naming
        def get_val(row, possible_names):
            for name in possible_names:
                name_lower = name.lower()
                if name_lower in row:
                    return row[name_lower]
            return None
        
        # Helper to safely normalize values (handles integers, strings, None)
        def normalize_str(value):
            """Safely convert value to lowercase string"""
            if value is None or (isinstance(value, float) and pd.isna(value)):
                return ""
            return str(value).strip().lower()
        
        # Log column names for debugging
        print(f"DEBUG: DataFrame columns: {list(df.columns)}")
        print(f"DEBUG: Total rows in file: {len(df)}")
        
        for index, row in df.iterrows():
            try:
                # Extract fields with flexible column name matching
                register_no = get_val(row, ['register-no', 'register no', 'reg no', 'regno', 'roll no', 'rollno', 'register number', 'registration number', 'registerno', 'regd no', 'regd.no'])
                student_name = get_val(row, ['student name', 'name', 'studentname', 'student', 'student_name'])
                course_code = get_val(row, ['course code', 'coursecode', 'code', 'subject code', 'course_code', 'subject_code', 'subjectcode'])
                course_title = get_val(row, ['course title', 'coursetitle', 'title', 'course name', 'subject', 'subject name', 'course_title', 'coursename', 'subject_name'])
                exam_date_str = get_val(row, ['exam date', 'examdate', 'date', 'examination date', 'exam_date', 'examdate', 'exam-date'])
                exam_session = get_val(row, ['exam session', 'examsession', 'session', 'exam_session', 'fn/an', 'fn / an', 'forenoon/afternoon'])
                dob_str = get_val(row, ['date of birth', 'dob', 'dateofbirth', 'birth date', 'birthdate', 'date_of_birth', 'd.o.b', 'd.o.b.'])
                
                # Extract hall and seat info (more flexible matching)
                hall_val = get_val(row, ['hall / room', 'hall/room', 'exam hall number', 'examhallnumber', 'hall number', 'hall no', 'exam hall', 'hall', 'room number', 'room', 'hall_number', 'room_number', 'hallno', 'roomno'])
                seat_val = get_val(row, ['seat number', 'exam seat number', 'examseatnumber', 'seat no', 'exam seat', 'seat', 'seat_number', 'seatno'])
                floor_val = get_val(row, ['floor', 'floor number', 'floor no', 'floorno', 'flr'])
                
                # Skip if essential fields are missing
                if not register_no or not student_name:
                    print(f"DEBUG: Skipping row {index} - Missing essential fields: Reg={register_no}, Name={student_name}")
                    continue
                
                # Use 'UNKNOWN' as default course code if missing
                if not course_code:
                    course_code = 'UNKNOWN'
                
                # Normalize register number
                register_no = str(register_no).strip().upper()
                
                # Parse exam date
                exam_date = None
                if exam_date_str:
                    try:
                        if isinstance(exam_date_str, str):
                            # Try different date formats
                            for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%m/%d/%Y', '%d/%m/%Y']:
                                try:
                                    exam_date = datetime.strptime(exam_date_str, fmt).date()
                                    break
                                except ValueError:
                                    continue
                        else:
                            # Handle pandas datetime
                            exam_date = pd.to_datetime(exam_date_str).date()
                    except:
                        pass
                
                # Parse date of birth
                date_of_birth = None
                if dob_str:
                    try:
                        if isinstance(dob_str, str):
                            # Try different date formats
                            for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%m/%d/%Y', '%d/%m/%Y', '%d/%m/%y']:
                                try:
                                    date_of_birth = datetime.strptime(dob_str, fmt).date()
                                    break
                                except ValueError:
                                    continue
                        else:
                            # Handle pandas datetime
                            date_of_birth = pd.to_datetime(dob_str).date()
                    except:
                        pass
                
                # Check if record exists for this register_no in this dataset
                existing = ExamRecord.objects.filter(
                    register_no=register_no,
                    course_code=course_code,
                    dataset=dataset
                ).first()
                
                if existing:
                    # Update existing record
                    existing.student_name = student_name or existing.student_name
                    existing.course_title = course_title or existing.course_title
                    if exam_date:
                        existing.exam_date = exam_date
                    if exam_session:
                        existing.exam_session = exam_session
                    if date_of_birth:
                        existing.date_of_birth = date_of_birth
                    
                    
                    # Update seating if provided (convert to string to handle numeric values)
                    # If Seat Number is updated, we MUST also update Hall Number to ensure consistency.
                    # If Hall is provided, use it. If not (and Seat is provided), reset Hall to 'Pending' (clearing stale system values).
                    if seat_val is not None:
                         existing.exam_seat_number = str(seat_val)
                         existing.exam_hall_number = str(hall_val) if hall_val is not None else 'Pending'
                    elif hall_val is not None:
                         # Only Hall provided? Update it.
                         existing.exam_hall_number = str(hall_val)
                        
                    existing.save()
                    updated_count += 1
                else:
                    # Create new record (convert numeric values to strings)
                    ExamRecord.objects.create(
                        dataset=dataset,
                        register_no=register_no,
                        student_name=str(student_name) if student_name else 'Unknown',
                        course_code=str(course_code) if course_code else 'UNKNOWN',
                        course_title=str(course_title) if course_title else 'Unknown',
                        exam_date=exam_date or timezone.now().date(),
                        exam_session=str(exam_session) if exam_session else 'FN',
                        exam_hall_number=str(hall_val) if hall_val is not None else 'Pending',
                        exam_seat_number=str(seat_val) if seat_val is not None else 'Pending',
                        date_of_birth=date_of_birth
                    )
                    created_count += 1
                    
                # Track hall and seat for Room creation
                if hall_val:
                    current_seat = 0
                    try:
                        current_seat = int(seat_val) if seat_val and str(seat_val).isdigit() else 0
                    except:
                        pass
                    
                    if hall_val not in halls_found:
                        halls_found[hall_val] = current_seat
                    else:
                        if current_seat > halls_found[hall_val]:
                            halls_found[hall_val] = current_seat

            except Exception as row_error:
                # Log error but continue processing other rows
                print(f"Error processing row {index}: {str(row_error)}")
                continue
        
        # Create/Update Rooms from valid collected halls
        new_rooms_count = 0
        for hall_name, max_seat in halls_found.items():
            # Safe type conversion for hall_name (handles integers, strings, None)
            hall_name_str = str(hall_name).strip() if hall_name else ""
            hall_name_lower = hall_name_str.lower()
            
            if not hall_name_str or hall_name_lower == 'pending' or hall_name_lower == 'unknown':
                continue
            
            # Clean hall name
            hall_name_clean = hall_name_str
            if not hall_name_clean:
                continue
                
            # Default capacity to at least 30 if max_seat is small or 0, otherwise use max_seat
            inferred_capacity = max(max_seat, 30)
            
            # Create or get room (only using valid Room model fields)
            room, created = Room.objects.get_or_create(
                room_number=hall_name_clean,
                defaults={
                    'capacity': inferred_capacity,
                    'is_available': True
                }
            )
            if created:
                new_rooms_count += 1
                print(f"DEBUG: Created room '{hall_name_clean}' with capacity {inferred_capacity}")
            else:
                # Update capacity if new data suggests larger room
                if max_seat > room.capacity:
                    room.capacity = max_seat
                    room.save()
                    print(f"DEBUG: Updated room '{hall_name_clean}' capacity to {max_seat}")

        return JsonResponse({
            'success': True,
            'message': f'Upload complete. Created: {created_count}, Updated: {updated_count}, New Rooms: {new_rooms_count}',
            'data': {
                'created': created_count,
                'updated': updated_count,
                'dataset': dataset.name,
                'new_rooms': new_rooms_count
            }
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)



@csrf_exempt
@require_http_methods(["POST"])
def generate_seating_api(request):
    """Trigger seating arrangement generation."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        # Get active dataset
        active_id = request.session.get('active_dataset_id')
        dataset = None
        if active_id:
            try:
                dataset = Dataset.objects.get(id=active_id)
            except Dataset.DoesNotExist:
                pass
        
        if not dataset:
            # Fallback or Error? Ideally require explicit selection
            dataset = Dataset.objects.first()
            if not dataset:
                 return JsonResponse({'success': False, 'error': 'No dataset available'}, status=400)
        
        selected_rooms = list(Room.objects.filter(is_available=True))
        
        if not selected_rooms:
            return JsonResponse({'success': False, 'error': 'No available rooms found for allocation'}, status=400)
            
        # Pass dataset to utility function
        result = generate_seating_arrangement(selected_rooms, dataset=dataset)
        
        # Fetch ALL allocated students to return to frontend (including pre-allocated from CSV)
        all_allocated = ExamRecord.objects.filter(
            dataset=dataset
        ).exclude(
            exam_hall_number='Pending'
        ).order_by('exam_hall_number', 'exam_seat_number')
        
        allocations_data = [{
            'register_no': r.register_no,
            'room': r.exam_hall_number,
            'seat': r.exam_seat_number
        } for r in all_allocated]
        
        result['allocations'] = allocations_data
        result['total_allocated'] = len(allocations_data)
        
        return JsonResponse({
            'success': True, 
            'message': f"Seating plan ready. Total students: {len(allocations_data)}",
            'data': result
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def refresh_allocation(request):
    """Clear existing allocations and regenerate seating arrangement (Admin only)."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        # Get active dataset
        active_id = request.session.get('active_dataset_id')
        dataset = None
        if active_id:
            try:
                dataset = Dataset.objects.get(id=active_id)
            except Dataset.DoesNotExist:
                pass
                
        if not dataset:
             dataset = Dataset.objects.first()
             if not dataset:
                 return JsonResponse({'success': False, 'error': 'No dataset available'}, status=400)

        # Step 1: Reset allocations ONLY for this dataset
        reset_count = ExamRecord.objects.filter(dataset=dataset).update(
            exam_hall_number='Pending',
            exam_seat_number='Pending'
        )
        
        # Step 2: Get available rooms
        selected_rooms = list(Room.objects.filter(is_available=True))
        
        if not selected_rooms:
            return JsonResponse({
                'success': False, 
                'error': 'No available rooms found for allocation'
            }, status=400)
        
        # Step 3: Generate new seating arrangement for this dataset
        result = generate_seating_arrangement(selected_rooms, dataset=dataset)
        
        # Fetch ALL allocated students (should be same as result for refresh, but good for consistency)
        all_allocated = ExamRecord.objects.filter(
            dataset=dataset
        ).exclude(
            exam_hall_number='Pending'
        ).order_by('exam_hall_number', 'exam_seat_number')
        
        allocations_data = [{
            'register_no': r.register_no,
            'room': r.exam_hall_number,
            'seat': r.exam_seat_number
        } for r in all_allocated]
        
        result['allocations'] = allocations_data
        
        return JsonResponse({
            'success': True,
            'message': f"Refreshed allocation. Total students: {len(allocations_data)}",
            'data': result
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def add_room(request):
    """Add a new room manually."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        data = json.loads(request.body)
        room_number = data.get('room_number', '').strip()
        capacity = int(data.get('capacity', 0))
        
        if not room_number or capacity <= 0:
            return JsonResponse({'success': False, 'error': 'Invalid room details'}, status=400)
            
        if Room.objects.filter(room_number=room_number).exists():
            return JsonResponse({'success': False, 'error': 'Room already exists'}, status=400)
            
        room = Room.objects.create(
            room_number=room_number,
            capacity=capacity,
            is_available=True
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Room added successfully',
            'data': {'id': room.id, 'room_number': room.room_number, 'capacity': room.capacity, 'is_available': True}
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
@csrf_exempt
@require_http_methods(["POST"])
def admin_logout(request):
    """Handle admin logout."""
    try:
        from django.contrib.auth import logout as auth_logout
        auth_logout(request)
        return JsonResponse({'success': True, 'message': 'Logged out successfully'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ============ Dataset Management Endpoints ============

@csrf_exempt
@require_http_methods(["GET"])
def get_datasets(request):
    """Get all datasets with metadata."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    datasets = Dataset.objects.all()
    data = [{
        'id': d.id,
        'name': d.name,
        'exam_type': d.exam_type,
        'exam_type_display': d.get_exam_type_display(),
        'created_at': d.created_at.strftime('%Y-%m-%d %H:%M'),
        'is_active': d.is_active,
        'record_count': d.record_count,
        'description': d.description or ''
    } for d in datasets]
    
    return JsonResponse({'success': True, 'data': data})


@csrf_exempt
@require_http_methods(["POST"])
def create_dataset(request):
    """Create a new dataset."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        data = json.loads(request.body)
        exam_type = data.get('exam_type', 'end_semester')
        description = data.get('description', '')
        
        # Auto-generate name based on exam type and timestamp
        exam_type_names = {
            'end_semester': 'End Semester',
            'arrear': 'Arrear',
            'internal': 'Internal'
        }
        timestamp = timezone.now().strftime('%Y-%m-%d %H:%M')
        name = f"{exam_type_names.get(exam_type, 'Exam')} - {timestamp}"
        
        # Create dataset
        dataset = Dataset.objects.create(
            name=name,
            exam_type=exam_type,
            description=description,
            is_active=True
        )
        
        return JsonResponse({
            'success': True,
            'message': f'Dataset "{name}" created successfully',
            'data': {
                'id': dataset.id,
                'name': dataset.name,
                'exam_type': dataset.exam_type,
                'record_count': 0
            }
        }, status=201)
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def switch_dataset(request, dataset_id):
    """Set a dataset as active (for session-based filtering)."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        dataset = Dataset.objects.get(id=dataset_id)
        
        # Store active dataset ID in session
        request.session['active_dataset_id'] = dataset.id
        
        return JsonResponse({
            'success': True,
            'message': f'Switched to dataset: {dataset.name}',
            'data': {
                'id': dataset.id,
                'name': dataset.name,
                'record_count': dataset.record_count
            }
        })
    except Dataset.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Dataset not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def refresh_dataset(request, dataset_id):
    """Clear all records from a dataset."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        dataset = Dataset.objects.get(id=dataset_id)
        deleted_count = dataset.records.count()
        dataset.records.all().delete()
        
        return JsonResponse({
            'success': True,
            'message': f'Deleted {deleted_count} records from dataset "{dataset.name}"'
        })
    except Dataset.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Dataset not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_dataset(request, dataset_id):
    """Delete a dataset and all its records."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        dataset = Dataset.objects.get(id=dataset_id)
        dataset_name = dataset.name
        dataset.delete()
        
        # Clear from session if it was active
        if request.session.get('active_dataset_id') == dataset_id:
            request.session.pop('active_dataset_id', None)
        
        return JsonResponse({
            'success': True,
            'message': f'Dataset "{dataset_name}" deleted successfully'
        })
    except Dataset.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Dataset not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def get_active_dataset(request):
    """Get the currently active dataset."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        # Get active dataset from session, or use most recent
        active_id = request.session.get('active_dataset_id')
        
        if active_id:
            try:
                dataset = Dataset.objects.get(id=active_id)
            except Dataset.DoesNotExist:
                # If stored dataset doesn't exist, get most recent
                dataset = Dataset.objects.first()
                if dataset:
                    request.session['active_dataset_id'] = dataset.id
        else:
            # No active dataset in session, get most recent
            dataset = Dataset.objects.first()
            if dataset:
                request.session['active_dataset_id'] = dataset.id
        
        if dataset:
            return JsonResponse({
                'success': True,
                'data': {
                    'id': dataset.id,
                    'name': dataset.name,
                    'exam_type': dataset.exam_type,
                    'record_count': dataset.record_count
                }
            })
        else:
            return JsonResponse({
                'success': True,
                'data': None,
                'message': 'No datasets available'
            })
            
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def upload_seating_csv(request):
    """Upload CSV with pre-assigned seating and update ExamRecords."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    if 'file' not in request.FILES:
        return JsonResponse({'success': False, 'error': 'No file uploaded'}, status=400)
    
    csv_file = request.FILES['file']
    if not csv_file.name.endswith('.csv'):
        return JsonResponse({'success': False, 'error': 'File is not CSV type'}, status=400)
    
    try:
        # Get active dataset
        active_id = request.session.get('active_dataset_id')
        dataset = None
        if active_id:
            try:
                dataset = Dataset.objects.get(id=active_id)
            except Dataset.DoesNotExist:
                pass
        
        if not dataset:
            # Fallback
            dataset = Dataset.objects.first()
            if not dataset:
                 return JsonResponse({'success': False, 'error': 'No dataset available'}, status=400)

        data_set = csv_file.read().decode('UTF-8-sig') # Handle BOM
        io_string = io.StringIO(data_set)
        reader = csv.DictReader(io_string)
        
        updated_count = 0
        not_found_count = 0
        
        for row in reader:
            # Normalize row keys
            row_norm = {k.lower().replace('-', '_').replace(' ', '_').strip(): v for k, v in row.items()}
            
            # Find Register Number
            register_no = row_norm.get('register_no') or row_norm.get('roll_no') or row_norm.get('reg_no')
            
            # Find Hall Number
            hall_no = row_norm.get('hall_no') or row_norm.get('hall_number') or row_norm.get('exam_hall') or row_norm.get('exam_hall_number')
            
            # Find Seat Number
            seat_no = row_norm.get('seat_no') or row_norm.get('seat_number') or row_norm.get('exam_seat') or row_norm.get('exam_seat_number')
            
            if register_no and hall_no and seat_no:
                try:
                    record = ExamRecord.objects.get(
                        register_no=register_no.strip().upper(),
                        dataset=dataset
                    )
                    record.exam_hall_number = hall_no.strip()
                    record.exam_seat_number = seat_no.strip()
                    record.save()
                    updated_count += 1
                except ExamRecord.DoesNotExist:
                    not_found_count += 1
                    
        return JsonResponse({
            'success': True, 
            'message': f'Updated seating for {updated_count} students. {not_found_count} students from CSV not found in dataset "{dataset.name}".'
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def upload_faculty_data(request):
    """
    Upload faculty data CSV and assign to halls based on assignment rules.
    
    CSV should contain: faculty_id, name, department, designation, duties_remaining, exam_date, session
    Optional: hall_id (if pre-assigned)
    
    Assignment Rules Applied:
    1. Department Mismatch: faculty.department != hall.department
    2. Duty Count Priority: Highest duties_remaining assigned first
    3. Designation Restriction: HOD/DEAN/PRINCIPAL only for squad duty (1 per 8 halls)
    4. Bottom-to-Top: Lower designation faculty assigned first
    """
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    if 'file' not in request.FILES:
        return JsonResponse({'success': False, 'error': 'No file provided'}, status=400)
    
    csv_file = request.FILES['file']
    
    if not csv_file.name.endswith('.csv'):
        return JsonResponse({'success': False, 'error': 'File must be a CSV'}, status=400)
    
    try:
        from faculty.models import Faculty, FacultyAssignment
        from datetime import datetime
        
        # Parse CSV
        data_set = csv_file.read().decode('UTF-8-sig')
        io_string = io.StringIO(data_set)
        reader = csv.DictReader(io_string)
        
        faculty_list = []
        for row in reader:
            row_norm = {k.lower().replace('-', '_').replace(' ', '_').strip(): v for k, v in row.items()}
            
            faculty_id = row_norm.get('faculty_id', '').strip()
            name = row_norm.get('name', '').strip()
            department = row_norm.get('department', '').strip()
            designation = row_norm.get('designation', '').strip()
            duties_remaining = int(row_norm.get('duties_remaining', 5))
            exam_date_str = row_norm.get('exam_date', '').strip()
            session = row_norm.get('session', 'Morning').strip()
            hall_id = row_norm.get('hall_id', '').strip()
            
            if not faculty_id or not name:
                continue
            
            # Parse exam_date
            exam_date = None
            if exam_date_str:
                try:
                    exam_date = datetime.strptime(exam_date_str, '%Y-%m-%d').date()
                except ValueError:
                    try:
                        exam_date = datetime.strptime(exam_date_str, '%d/%m/%Y').date()
                    except ValueError:
                        exam_date = timezone.now().date()
            else:
                exam_date = timezone.now().date()
            
            # Create or update faculty
            faculty, created = Faculty.objects.update_or_create(
                faculty_id=faculty_id,
                defaults={
                    'name': name,
                    'email': f"{faculty_id}@kgkite.ac.in",
                    'department': department,
                    'designation': designation
                }
            )
            
            faculty_list.append({
                'faculty': faculty,
                'duties_remaining': duties_remaining,
                'exam_date': exam_date,
                'session': session,
                'hall_id': hall_id
            })
        
        # Apply assignment rules
        assignments_created = apply_faculty_assignment_rules(faculty_list)
        
        return JsonResponse({
            'success': True,
            'message': f'Successfully processed {len(faculty_list)} faculty records and created {assignments_created} assignments'
        })
        
    except Exception as e:
        import traceback
        return JsonResponse({
            'success': False,
            'error': f'Error processing faculty data: {str(e)}',
            'traceback': traceback.format_exc()
        }, status=500)


def apply_faculty_assignment_rules(faculty_list):
    """
    Apply the four assignment rules:
    1. Department Mismatch Rule
    2. Duty Count Priority Rule
    3. Designation Restriction Rule
    4. Bottom-to-Top Assignment Order
    """
    from faculty.models import Faculty, FacultyAssignment
    from django.db.models import Q
    
    # Get available halls with their departments
    halls = Room.objects.filter(is_available=True).order_by('room_number')
    
    if not halls.exists():
        return 0
    
    # Build hall-to-department mapping from exam records
    hall_departments = {}
    if faculty_list:
        sample_date = faculty_list[0]['exam_date']
        sample_session = faculty_list[0]['session']
        
        for hall in halls:
            # Get students in this hall for this exam
            students = ExamRecord.objects.filter(
                exam_date=sample_date,
                exam_session=sample_session,
                exam_hall_number=hall.room_number
            ).values_list('register_no', flat=True)
            
            # Extract department from register number (e.g., 711724UAM001 -> UAM)
            departments = set()
            for reg_no in students:
                # Try to extract dept code (usually 3 chars before digits at end)
                if len(reg_no) >= 6:
                    dept_code = ''.join([c for c in reg_no if c.isalpha()])[-3:]
                    if dept_code:
                        departments.add(dept_code.upper())
            
            hall_departments[hall.room_number] = list(departments)
    
    # Separate faculty by designation
    senior_faculty = []  # HOD, DEAN, PRINCIPAL
    regular_faculty = []
    
    for fac_data in faculty_list:
        designation_upper = fac_data['faculty'].designation.upper()
        if any(title in designation_upper for title in ['HOD', 'DEAN', 'PRINCIPAL']):
            senior_faculty.append(fac_data)
        else:
            regular_faculty.append(fac_data)
    
    # RULE 4: Sort regular faculty - Bottom-to-Top
    # RULE 2: Priority by highest duties remaining (descending)
    regular_faculty.sort(key=lambda x: x['duties_remaining'], reverse=True)
    
    assignments_created = 0
    assigned_halls = set()
    
    # Assign regular faculty to halls
    for fac_data in regular_faculty:
        if fac_data['duties_remaining'] <= 0:
            continue
        
        faculty = fac_data['faculty']
        faculty_dept = faculty.department.upper()
        
        # Find a suitable hall (RULE 1: Department Mismatch)
        assigned = False
        
        for hall in halls:
            if hall.room_number in assigned_halls:
                continue
            
            hall_depts = hall_departments.get(hall.room_number, [])
            
            # RULE 1: Faculty department must be different from hall departments
            if hall_depts:
                # Check if faculty department matches any student department
                if any(faculty_dept in dept or dept in faculty_dept for dept in hall_depts):
                    continue  # Skip this hall - department matches
            
            # This hall is suitable
            assignment = FacultyAssignment.objects.create(
                faculty=faculty,
                hall_number=hall.room_number,
                exam_date=fac_data['exam_date'],
                session=fac_data['session'],
                status='Confirmed',
                duty_type='Hall',
                duties_remaining=fac_data['duties_remaining'] - 1,
                is_available=True,
                is_substituted=False
            )
            
            assignments_created += 1
            assigned_halls.add(hall.room_number)
            assigned = True
            break
    
    # RULE 3: Assign senior faculty to squad duty (1 per 8 halls)
    squad_assignments_needed = max(1, len(halls) // 8)
    
    for i, fac_data in enumerate(senior_faculty[:squad_assignments_needed]):
        faculty = fac_data['faculty']
        
        # Assign to squad duty covering multiple halls
        hall_range_start = i * 8
        hall_range_end = min((i + 1) * 8, len(halls))
        hall_range = f"Squad {i+1} (Halls {hall_range_start+1}-{hall_range_end})"
        
        assignment = FacultyAssignment.objects.create(
            faculty=faculty,
            hall_number=hall_range,
            exam_date=fac_data['exam_date'],
            session=fac_data['session'],
            status='Confirmed',
            duty_type='Squad',
            duties_remaining=fac_data['duties_remaining'],
            is_available=True,
            is_substituted=False
        )
        
        assignments_created += 1
    
    return assignments_created


def faculty_assignments_view(request):
    """View to display all faculty assignments."""
    if not request.user.is_authenticated:
        return redirect('login')
    
    if request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized access'}, status=403)
    
    from faculty.models import FacultyAssignment
    
    assignments = FacultyAssignment.objects.select_related('faculty').order_by(
        '-exam_date', 'session', 'hall_number'
    )
    
    total_assignments = assignments.count()
    hall_count = assignments.filter(duty_type='Hall').count()
    squad_count = assignments.filter(duty_type='Squad').count()
    unique_faculty = assignments.values('faculty').distinct().count()
    
    context = {
        'assignments': assignments,
        'total_assignments': total_assignments,
        'hall_count': hall_count,
        'squad_count': squad_count,
        'unique_faculty': unique_faculty
    }
    
    return render(request, 'admin_faculty_assignments.html', context)


def department_faculty_count_page(request):
    """Admin page for Department & Count of Faculty feature."""
    if not request.user.is_authenticated:
        return redirect('login')
    
    if request.user.username != 'Kgkite':
        return JsonResponse({'error': 'Unauthorized access'}, status=403)
    
    return render(request, 'department_faculty_count.html')


@csrf_exempt
@require_http_methods(["POST"])
def fetch_department_faculty(request):
    """
    Fetch faculty from FACULTY_DATASET Excel file using bottom-to-top rotation.
    Reads from department-specific worksheets.
    """
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'message': 'Unauthorized'}, status=401)
    
    if request.user.username != 'Kgkite':
        return JsonResponse({'success': False, 'message': 'Unauthorized access'}, status=403)
    
    # Check if student seating is uploaded (NOT checking Active flag - that's only for visibility)
    dataset = Dataset.objects.filter(is_active=True).first()
    if not dataset:
        return JsonResponse({
            'success': False,
            'message': 'Please upload student hall seating first before assigning faculty.'
        }, status=400)
    
    # Check if there are student records
    record_count = ExamRecord.objects.filter(dataset=dataset).count()
    if record_count == 0:
        return JsonResponse({
            'success': False,
            'message': 'No student seating data found. Please upload student seating first.'
        }, status=400)
    
    try:
        import pandas as pd
        import os
        
        data = json.loads(request.body)
        
        # Support both single department and multiple departments
        departments_data = data.get('departments', [])
        
        # Backward compatibility: single department/count
        single_dept = data.get('department', '').strip()
        single_count = data.get('count', 0)
        
        # If single department provided, convert to list format
        if single_dept and not departments_data:
            departments_data = [{'department': single_dept, 'count': int(single_count)}]
        
        if not departments_data:
            return JsonResponse({'success': False, 'message': 'At least one department is required'}, status=400)
        
        # Validate all department requests
        for dept_req in departments_data:
            if not dept_req.get('department', '').strip():
                return JsonResponse({'success': False, 'message': 'Department name cannot be empty'}, status=400)
            if int(dept_req.get('count', 0)) <= 0:
                return JsonResponse({'success': False, 'message': 'Count must be greater than 0'}, status=400)
        
        # Path to the faculty dataset Excel file (absolute path)
        dataset_path = r'D:\integration\FACULTY_DATASET (1).xlsx'
        
        if not os.path.exists(dataset_path):
            return JsonResponse({
                'success': False,
                'message': 'Faculty dataset file not found. Please ensure FACULTY_DATASET (1).xlsx is in the project root.'
            }, status=404)
        
        # Read the Excel file once
        try:
            xl_file = pd.ExcelFile(dataset_path)
            available_sheets = xl_file.sheet_names
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Error reading Excel file: {str(e)}'
            }, status=500)
        
        from faculty.models import Faculty, FacultyAssignment, DepartmentRotationTracker
        
        # Get exam date and session from request or use the latest from uploaded data
        exam_date = data.get('exam_date', None)
        exam_session = data.get('exam_session', None)
        
        # If not provided, get from the most recent exam records
        if not exam_date or not exam_session:
            latest_record = ExamRecord.objects.exclude(
                exam_hall_number__in=['Pending', 'Unknown', '']
            ).order_by('-exam_date').first()
            
            if latest_record:
                exam_date = latest_record.exam_date
                exam_session = latest_record.exam_session
                print(f"DEBUG: Using exam_date={exam_date}, exam_session={exam_session} from seating plan")
            else:
                # Fallback to today
                exam_date = timezone.now().date()
                exam_session = 'FN'
                print(f"DEBUG: No seating plan found, using default date={exam_date}, session={exam_session}")
        else:
            # Convert string to date if needed
            if isinstance(exam_date, str):
                from datetime import datetime
                exam_date = datetime.strptime(exam_date, '%Y-%m-%d').date()
        
        # Get faculty IDs already assigned for this exam date/session
        assigned_today_ids = set(
            FacultyAssignment.objects.filter(
                exam_date=exam_date,
                session=exam_session
            ).values_list('faculty__faculty_id', flat=True)
        )
        
        # Process each department request
        all_selected_faculty = []
        total_requested = sum(int(dept_req['count']) for dept_req in departments_data)
        
        for dept_req in departments_data:
            department = dept_req['department'].strip()
            count = int(dept_req['count'])
            
            # Validate department exists in Excel
            if department not in available_sheets:
                return JsonResponse({
                    'success': False,
                    'message': f'Department "{department}" not found in dataset. Available: {", ".join(available_sheets)}'
                }, status=404)
            
            # Read the department worksheet
            try:
                df = pd.read_excel(dataset_path, sheet_name=department)
                
                if df.empty:
                    return JsonResponse({
                        'success': False,
                        'message': f'No faculty data found in {department} worksheet'
                    }, status=404)
            except Exception as e:
                return JsonResponse({
                    'success': False,
                    'message': f'Error reading {department} worksheet: {str(e)}'
                }, status=500)
            
            # Remove completely empty rows
            df = df.dropna(how='all')
            
            # Convert DataFrame to list of faculty dictionaries (bottom to top)
            all_faculty = []
            for idx, row in df.iterrows():
                # Skip rows where essential data is missing
                emp_code = row.get('EMP CODE', row.get('Employee Code', ''))
                name = row.get('NAME', row.get('Name', ''))
                
                # Convert to string and handle NaN/None values
                if pd.isna(emp_code) or pd.isna(name):
                    continue
                    
                emp_code_str = str(emp_code).strip()
                name_str = str(name).strip()
                
                # Skip if empty after stripping
                if not emp_code_str or not name_str or name_str.lower() == 'nan':
                    continue
                
                # Get email with multiple possible column names
                email = row.get('KITE MAIL ID', row.get('Email', row.get('E-mail', '')))
                email_str = str(email).strip() if pd.notna(email) else ''
                
                # Get mobile number
                mobile = row.get('MOBILE NUMBER', row.get('Mobile', row.get('Phone', '')))
                mobile_str = str(mobile).strip() if pd.notna(mobile) else ''
                
                # Get designation
                designation = row.get('DESIGNATION', row.get('Designation', 'Faculty'))
                designation_str = str(designation).strip() if pd.notna(designation) else 'Faculty'
                
                faculty_dict = {
                    'row_index': idx,
                    'faculty_id': emp_code_str,
                    'emp_code': emp_code_str,
                    'name': name_str,
                    'email': email_str,
                    'department': department,
                    'designation': designation_str,
                    'mobile': mobile_str
                }
                all_faculty.append(faculty_dict)
            
            if not all_faculty:
                return JsonResponse({
                    'success': False,
                    'message': f'No valid faculty records found in {department} worksheet'
                }, status=404)
            
            # Get or create rotation tracker for this department
            tracker, created = DepartmentRotationTracker.objects.get_or_create(
                department=department,
                defaults={'last_index': -1}  # -1 indicates "never used"
            )
            
            # Start selection using bottom-to-top rotation
            selected_faculty = []
            total_faculty = len(all_faculty)
            current_index = tracker.last_index
            attempts = 0
            max_attempts = total_faculty * 2  # Prevent infinite loop
            
            # If this is the first time (index is -1 or out of bounds), start from the ACTUAL BOTTOM
            if current_index == -1 or current_index >= total_faculty:
                current_index = total_faculty - 1  # Last valid index (bottom-most faculty)
                print(f"DEBUG: First use of {department} department - Starting from bottom at index {current_index}")
            
            while len(selected_faculty) < count and attempts < max_attempts:
                attempts += 1
                
                # Get faculty at current position
                faculty = all_faculty[current_index]
                
                # Check if not already assigned today and not already selected across ALL departments
                if (faculty['faculty_id'] not in assigned_today_ids and 
                    faculty['faculty_id'] not in [f['faculty_id'] for f in all_selected_faculty]):
                    selected_faculty.append(faculty)
                
                # Move to next position (going upward from bottom)
                current_index -= 1
                
                # Wrap around if we've gone past the top
                if current_index < 0:
                    current_index = total_faculty - 1
            
            # Update tracker with last used index
            tracker.last_index = current_index
            tracker.save()
            
            # Add selected faculty from this department to overall list
            all_selected_faculty.extend(selected_faculty)
        
        # AUTO-ASSIGN HALLS TO SELECTED FACULTY
        # Get available halls from seating plan for the specific exam_date and session
        from exams.models import ExamRecord, Room
        
        print(f"DEBUG: Fetching halls for exam_date={exam_date}, exam_session={exam_session}")
        
        available_halls = list(
            ExamRecord.objects
            .filter(exam_date=exam_date, exam_session=exam_session)
            .exclude(exam_hall_number__in=['Pending', 'Unknown', ''])
            .values_list('exam_hall_number', flat=True)
            .distinct()
            .order_by('exam_hall_number')
        )
        
        print(f"DEBUG: Found {len(available_halls)} halls from seating plan: {available_halls}")
        
        if not available_halls:
            print("DEBUG: WARNING - No halls found in seating plan for this date/session!")
            # Fallback: use Room objects if no exam records have halls yet
            available_halls = list(
                Room.objects.filter(is_available=True)
                .values_list('room_number', flat=True)
                .order_by('room_number')
            )
            print(f"DEBUG: Using fallback - {len(available_halls)} rooms from Room table: {available_halls}")
        
        # Get faculty IDs already assigned halls for this exam date/session (to avoid duplicates)
        already_assigned_halls = set(
            FacultyAssignment.objects.filter(exam_date=exam_date, session=exam_session)
            .values_list('hall_number', flat=True)
        )
        
        print(f"DEBUG: Already assigned halls: {already_assigned_halls}")
        
        # Filter out already assigned halls
        available_halls = [h for h in available_halls if h not in already_assigned_halls]
        
        # Create faculty assignments for selected faculty
        faculty_ids = [f['faculty_id'] for f in all_selected_faculty]
        db_faculty = Faculty.objects.filter(faculty_id__in=faculty_ids)
        faculty_id_map = {fac.faculty_id: fac for fac in db_faculty}
        
        print(f"DEBUG: Assigning halls to {len(all_selected_faculty)} faculty for exam_date={exam_date}, session={exam_session}")
        
        # Assign halls to faculty who don't have assignments for this exam
        hall_index = 0
        assignments_created = 0
        
        for faculty_data in all_selected_faculty:
            fac_id = faculty_data['faculty_id']
            
            # Check if faculty already has assignment for this exam date/session
            existing_assignment = FacultyAssignment.objects.filter(
                faculty__faculty_id=fac_id,
                exam_date=exam_date,
                session=exam_session
            ).exists()
            
            if not existing_assignment and fac_id in faculty_id_map and hall_index < len(available_halls):
                # Create new assignment
                hall_to_assign = available_halls[hall_index]
                
                try:
                    assignment = FacultyAssignment.objects.create(
                        faculty=faculty_id_map[fac_id],
                        hall_number=hall_to_assign,
                        exam_date=exam_date,
                        session=exam_session,
                        duty_type='Hall',
                        status='Confirmed'
                    )
                    print(f"DEBUG: ✓ Assigned {faculty_data['name']} (EMP: {fac_id}) → Hall: {hall_to_assign}, Date: {exam_date}, Session: {exam_session}")
                    hall_index += 1
                    assignments_created += 1
                except Exception as e:
                    print(f"DEBUG: ✗ Failed to assign {faculty_data['name']}: {str(e)}")
            elif existing_assignment:
                print(f"DEBUG: ⊘ Faculty {faculty_data['name']} already assigned for this exam")
        
        print(f"DEBUG: Created {assignments_created} new assignments")
        
        # Fetch hall assignments for ALL selected faculty from database (including newly created)
        # CRITICAL: Must use the SAME exam_date and exam_session as the seating plan
        today_assignments = {}
        if faculty_ids:
            db_faculty = Faculty.objects.filter(faculty_id__in=faculty_ids)
            faculty_id_map = {fac.faculty_id: fac for fac in db_faculty}
            
            # Get assignments for this specific exam date/session
            print(f"DEBUG: Fetching assignments for exam_date={exam_date}, session={exam_session}")
            assignments = FacultyAssignment.objects.filter(
                faculty__in=db_faculty,
                exam_date=exam_date,
                session=exam_session
            ).select_related('faculty')
            
            print(f"DEBUG: Found {assignments.count()} assignments")
            
            for assignment in assignments:
                fac_id = assignment.faculty.faculty_id
                if fac_id not in today_assignments:
                    today_assignments[fac_id] = []
                today_assignments[fac_id].append({
                    'hall': assignment.hall_number,
                    'session': assignment.session,
                    'duty_type': assignment.duty_type
                })
        
        # Prepare response data with hall assignment information
        faculty_list = []
        for f in all_selected_faculty:
            fac_id = f['faculty_id']
            
            # Get assigned hall(s) for this faculty
            assigned_halls = today_assignments.get(fac_id, [])
            
            if assigned_halls:
                # Faculty has assignment(s) for this exam
                hall_info = []
                for assignment in assigned_halls:
                    hall_str = f"{assignment['hall']} ({assignment['session']}"
                    if assignment['duty_type'] == 'Squad':
                        hall_str += " - Squad"
                    hall_str += ")"
                    hall_info.append(hall_str)
                assigned_hall = ", ".join(hall_info)
                print(f"DEBUG: Faculty {f['name']} → Assigned Hall: {assigned_hall}")
            else:
                # No assignment found
                assigned_hall = "Unassigned"
                print(f"DEBUG: Faculty {f['name']} → NO ASSIGNMENT FOUND (should have been created!)")
            
            faculty_list.append({
                'name': f['name'],
                'emp_code': f['faculty_id'],
                'faculty_id': f['faculty_id'],
                'department': f['department'],
                'hall': assigned_hall,
                'designation': f['designation'],
                'email': f['email']
            })
        
        print(f"DEBUG: Returning {len(faculty_list)} faculty in response with hall assignments")
        
        
        # Generate success message
        dept_count_str = ", ".join([f"{dept_req['department']}({dept_req['count']})" for dept_req in departments_data])
        if len(all_selected_faculty) < total_requested:
            message = f'⚠️ Selected {len(all_selected_faculty)} of {total_requested} requested faculty from {dept_count_str}. Some may already be assigned or fewer faculty available.'
        else:
            message = f'✅ Successfully selected {len(all_selected_faculty)} faculty members from {dept_count_str} using bottom-to-top rotation.'
        
        print(f"DEBUG: ========== FINAL RESPONSE ==========")
        print(f"DEBUG: Exam Date: {exam_date}, Session: {exam_session}")
        print(f"DEBUG: Faculty Count: {len(faculty_list)}")
        print(f"DEBUG: Assignments Created: {assignments_created}")
        print(f"DEBUG: ====================================")
        
        return JsonResponse({
            'success': True,
            'message': message,
            'faculty_list': faculty_list,
            'departments': departments_data,
            'total_requested': total_requested,
            'total_fetched': len(all_selected_faculty),
            'exam_date': str(exam_date),
            'exam_session': exam_session,
            'assignments_created': assignments_created
        })
        
    except ValueError as e:
        return JsonResponse({'success': False, 'message': f'Invalid input: {str(e)}'}, status=400)
    except Exception as e:
        import traceback
        return JsonResponse({'success': False, 'message': f'Error: {str(e)}\n{traceback.format_exc()}'}, status=500)


# ============= NEW ADMIN MODULE ENDPOINTS =============

@csrf_exempt
@require_POST
def upload_student_seating(request):
    """
    Hardened upload endpoint for student seating.
    CRITICAL: MUST ALWAYS RETURN JSON.
    """
    try:
        # 1. Authentication Check
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Authentication required"}, status=401)

        # 2. Permission Check
        if not request.user.is_staff and request.user.username != 'Kgkite':
            return JsonResponse({"error": "Admin access required"}, status=403)

        # 3. File Presence Check
        if "file" not in request.FILES:
            return JsonResponse({"error": "No file uploaded"}, status=400)

        file = request.FILES["file"]
        filename = file.name.lower()

        # 4. confirm connectivity (Implicit in success flow, but errors above handle failure)
        
        # 5. Safe Parsing
        import pandas as pd
        
        df = None
        try:
            if filename.endswith('.xls'):
                # Force xlrd for .xls as requested
                df = pd.read_excel(file, engine='xlrd')
            elif filename.endswith('.xlsx'):
                # Force openpyxl for .xlsx
                df = pd.read_excel(file, engine='openpyxl')
            else:
                return JsonResponse({"error": "Invalid file format. Use .xls or .xlsx"}, status=400)
                
        except Exception as parse_error:
            import traceback
            print(traceback.format_exc())
            return JsonResponse({
                "error": f"File parsing failed: {str(parse_error)}",
                "details": "Ensure file is not corrupted and is a valid Excel file."
            }, status=500)

        # 6. Normalize & Validate Columns
        if df is None or df.empty:
             return JsonResponse({"error": "Uploaded file is empty"}, status=400)

        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '')
        
        # Mapping logic
        column_mapping = {
            'registerno': ['registerno', 'register_no', 'regno'],
            'studentname': ['studentname', 'student_name', 'name'],
            'coursecode': ['coursecode', 'course_code'],
            'coursetitle': ['coursetitle', 'course_title', 'course'],
            'examdate': ['examdate', 'exam_date', 'date'],
            'examsession': ['examsession', 'exam_session', 'session'],
            'examhallnumber': ['examhallnumber', 'exam_hall_number', 'hallnumber', 'hall'],
            'examseatnumber': ['examseatnumber', 'exam_seat_number', 'seatnumber', 'seat']
        }
        
        mapped_columns = {}
        for key, possible_names in column_mapping.items():
            for col in df.columns:
                if col in possible_names:
                    mapped_columns[key] = col
                    break
                    
        required = ['registerno', 'studentname', 'examdate', 'examsession', 'examhallnumber', 'examseatnumber']
        missing = [col for col in required if col not in mapped_columns]
        
        if missing:
            return JsonResponse({
                "error": f"Missing required columns: {', '.join(missing)}"
            }, status=400)

        # 7. Data Processing
        # Create dataset
        dataset, _ = Dataset.objects.get_or_create(
            is_active=True,
            is_active_for_students=False,
            defaults={
                'name': f'Student Seating - {datetime.now().strftime("%Y-%m-%d %H:%M")}',
                'exam_type': 'end_semester'
            }
        )

        # Clear old data if re-uploading to active dataset
        ExamRecord.objects.filter(dataset=dataset).delete()

        created_count = 0
        rooms_created = set()
        
        for index, row in df.iterrows():
            try:
                # Safe Extraction
                def get_val(key):
                    if key not in mapped_columns: return ''
                    val = row[mapped_columns[key]]
                    return str(val).strip() if pd.notna(val) else ''

                register_no = get_val('registerno').upper()
                if not register_no or register_no == 'NAN': continue

                hall_number = get_val('examhallnumber')
                
                # Date Parsing
                exam_date_val = row[mapped_columns['examdate']]
                if isinstance(exam_date_val, str):
                    try:
                        exam_date = datetime.strptime(exam_date_val, '%Y-%m-%d').date()
                    except:
                        exam_date = timezone.now().date()
                else:
                     exam_date = pd.to_datetime(exam_date_val).date()

                ExamRecord.objects.create(
                    register_no=register_no,
                    dataset=dataset,
                    student_name=get_val('studentname'),
                    course_code=get_val('coursecode'),
                    course_title=get_val('coursetitle'),
                    exam_date=exam_date,
                    exam_session=get_val('examsession').upper(),
                    exam_hall_number=hall_number,
                    exam_seat_number=get_val('examseatnumber')
                )
                
                if hall_number:
                    room, created = Room.objects.get_or_create(room_number=hall_number, defaults={'capacity':30, 'is_available':True})
                    if created: rooms_created.add(hall_number)
                
                created_count += 1
            except:
                continue

        return JsonResponse({
            "message": f"Successfully uploaded {created_count} records. Created {len(rooms_created)} new rooms.",
            "success": True # Legacy support
        })

    except Exception as e:
        import traceback
        return JsonResponse({
            "error": f"Internal Server Error: {str(e)}",
            "traceback": traceback.format_exc()
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def activate_dataset(request):
    """Activate the dataset - makes it visible to students and faculty. Can only be done once."""
    # Always return JSON
    try:
        if not hasattr(request, 'user') or not request.user.is_authenticated:
            return JsonResponse({
                'status': 'error',
                'message': 'Admin authentication required'
            }, status=401)
        
        if request.user.username != 'Kgkite':
            return JsonResponse({
                'status': 'error',
                'message': 'Only admin can activate datasets'
            }, status=403)
    except Exception as auth_error:
        return JsonResponse({
            'status': 'error',
            'message': f'Authentication check failed: {str(auth_error)}'
        }, status=401)
    
    try:
        # Get the active but not yet visible dataset
        dataset = Dataset.objects.filter(is_active=True, is_active_for_students=False).first()
        
        if not dataset:
            return JsonResponse({
                'success': False,
                'error': 'No dataset to activate. Please upload student seating first.'
            }, status=400)
        
        # Check if there are records
        record_count = ExamRecord.objects.filter(dataset=dataset).count()
        if record_count == 0:
            return JsonResponse({
                'success': False,
                'error': 'Cannot activate empty dataset. Please upload student data first.'
            }, status=400)
        
        # Activate
        dataset.is_active_for_students = True
        dataset.activated_at = timezone.now()
        dataset.save()
        
        return JsonResponse({
            'success': True,
            'message': f'Dataset activated! {record_count} student records are now visible to students and faculty.'
        })
        
    except Exception as e:
        import traceback
        print(f"ERROR: {traceback.format_exc()}")
        return JsonResponse({
            'success': False,
            'error': f'Activation failed: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def refresh_allocation_new(request):
    """Refresh allocation - reset seating and faculty assignments, reset Active flag, but preserve datasets and faculty master data."""
    # Always return JSON
    try:
        if not hasattr(request, 'user') or not request.user.is_authenticated:
            return JsonResponse({
                'status': 'error',
                'message': 'Admin authentication required'
            }, status=401)
        
        if request.user.username != 'Kgkite':
            return JsonResponse({
                'status': 'error',
                'message': 'Only admin can refresh allocation'
            }, status=403)
    except Exception as auth_error:
        return JsonResponse({
            'status': 'error',
            'message': f'Authentication check failed: {str(auth_error)}'
        }, status=401)
    
    try:
        from faculty.models import FacultyAssignment, DepartmentRotationTracker
        
        # Step 1: Reset all student seating allocations to 'Pending'
        exam_records_count = ExamRecord.objects.all().count()
        ExamRecord.objects.all().update(
            exam_hall_number='Pending',
            exam_seat_number='Pending'
        )
        
        # Step 2: Delete all faculty assignments
        assignments_count = FacultyAssignment.objects.all().count()
        FacultyAssignment.objects.all().delete()
        
        # Step 3: Reset rotation trackers (so next assignment starts fresh)
        DepartmentRotationTracker.objects.all().delete()
        
        # Step 4: Reset Active flag on all datasets (make invisible to students/faculty)
        datasets_count = Dataset.objects.filter(is_active_for_students=True).count()
        Dataset.objects.all().update(
            is_active_for_students=False,
            activated_at=None
        )
        
        # NOTE: We do NOT delete:
        # - ExamRecord objects (student data preserved)
        # - Dataset objects (dataset structure preserved)
        # - Faculty objects (faculty master data preserved)
        
        return JsonResponse({
            'success': True,
            'message': f'Allocation refreshed successfully! Reset {exam_records_count} student seat assignments, deleted {assignments_count} faculty assignments, and deactivated {datasets_count} datasets. Ready for new allocation.'
        })
        
    except Exception as e:
        import traceback
        print(f"ERROR: {traceback.format_exc()}")
        return JsonResponse({
            'success': False,
            'error': f'Refresh failed: {str(e)}'
        }, status=500)



def view_faculty_assignments_page(request):
    """View all faculty assignments - only available after assignments are created."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return redirect('login')
    
    from faculty.models import FacultyAssignment
    
    assignments = FacultyAssignment.objects.select_related('faculty').all().order_by('exam_date', 'session', 'hall_number')
    
    return render(request, 'view_faculty_assignments.html', {
        'assignments': assignments
    })


def manage_faculty_data_page(request):
    """Manage faculty master data from Excel dataset."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return redirect('login')
    
    from faculty.models import Faculty
    
    # Get all faculty grouped by department
    departments = Faculty.objects.values_list('department', flat=True).distinct().order_by('department')
    
    faculty_by_dept = {}
    for dept in departments:
        faculty_by_dept[dept] = Faculty.objects.filter(department=dept).order_by('name')
    
    return render(request, 'manage_faculty_data.html', {
        'faculty_by_dept': faculty_by_dept,
        'departments': departments
    })


@csrf_exempt
@require_http_methods(["GET"])
def get_active_status(request):
    """Check dataset status for Active button logic."""
    if not request.user.is_authenticated or request.user.username != 'Kgkite':
        return JsonResponse({'is_active': False, 'has_data': False})
    
    dataset = Dataset.objects.filter(is_active=True).first()
    if not dataset:
         return JsonResponse({'is_active': False, 'has_data': False})

    # Check if there are records
    has_data = ExamRecord.objects.filter(dataset=dataset).exists()
    
    return JsonResponse({
        'is_active': dataset.is_active_for_students,
        'has_data': has_data
    })



@csrf_exempt
@require_POST
def fetch_faculty_by_department(request):
    try:
        from faculty.models import Faculty
        
        # DEBUG: Log total faculty count
        total_faculty = Faculty.objects.count()
        print(f"DEBUG: FACULTY COUNT IN DATABASE: {total_faculty}")
        
        data = json.loads(request.body)
        departments = data.get("departments")
        count = data.get("count")
        
        print(f"DEBUG: Requested departments: {departments}, count: {count}")

        if not departments or not count:
            return JsonResponse({
                "error": "INVALID_INPUT",
                "message": "Both 'departments' and 'count' are required"
            }, status=400)

        # 🚫 DO NOT CHECK ACTIVE STATUS HERE
        # Faculty assignment happens BEFORE activation
        
        # Query faculty by department (case-insensitive)
        faculty_qs = Faculty.objects.filter(
            department__in=departments
        ).order_by("id")
        
        found_count = faculty_qs.count()
        print(f"DEBUG: Found {found_count} faculty members in departments {departments}")

        if not faculty_qs.exists():
            # Get all available departments for debugging
            all_depts = Faculty.objects.values_list('department', flat=True).distinct()
            return JsonResponse({
                "faculty": [],
                "message": f"No faculty found for departments: {', '.join(departments)}",
                "available_departments": list(all_depts)
            })

        faculty_list = [
            {
                "employee_code": f.faculty_id,
                "name": f.name,
                "department": f.department
            }
            for f in faculty_qs[:count]
        ]
        
        print(f"DEBUG: Returning {len(faculty_list)} faculty members")

        return JsonResponse({
            "faculty": faculty_list
        })

    except json.JSONDecodeError as e:
        print(f"ERROR: JSON decode failed: {str(e)}")
        return JsonResponse({
            "error": "INVALID_JSON",
            "details": str(e)
        }, status=400)
    except Exception as e:
        print(f"ERROR: Faculty fetch failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return JsonResponse({
            "error": "FETCH_FAILED",
            "details": str(e)
        }, status=500)
