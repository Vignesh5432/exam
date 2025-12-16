from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import Dataset, ExamRecord, Room
from datetime import datetime
import pandas as pd
import traceback

@csrf_exempt
@require_POST
def upload_student_seating(request):
    try:
        # Auth checks
        if not request.user.is_authenticated:
            return JsonResponse({"error": "NOT_AUTHENTICATED"}, status=401)

        if not request.user.is_staff and request.user.username != 'Kgkite':
            return JsonResponse({"error": "NOT_ADMIN"}, status=403)

        if "file" not in request.FILES:
            return JsonResponse({"error": "NO_FILE_UPLOADED"}, status=400)

        file = request.FILES["file"]
        filename = file.name.lower()
        
        # explicit engine selection logic
        engine = None
        if filename.endswith(".xlsx"):
            engine = "openpyxl"
        elif filename.endswith(".xls"):
            engine = "xlrd"
        else:
             return JsonResponse(
                {"error": "INVALID_FILE_TYPE", "message": "Only .xlsx or .xls files are allowed"},
                status=400
            )

        # Read Excel safely
        try:
            df = pd.read_excel(file, engine=engine)
        except ImportError:
             return JsonResponse(
                {"error": "ENGINE_MISSING", "message": f"Required library for {engine} not found."},
                status=500
            )
        except Exception as e:
            return JsonResponse(
                {"error": "PARSE_ERROR", "message": f"Excel parse error: {str(e)}"},
                status=400
            )

        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '')

        if df.empty:
            return JsonResponse({"error": "EMPTY_FILE", "message": "File is empty"}, status=400)

        # Flexible column mapping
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

        required_keys = ['registerno', 'studentname', 'examdate', 'examsession', 'examhallnumber', 'examseatnumber']
        missing = [k for k in required_keys if k not in mapped_columns]
        
        if missing:
            return JsonResponse(
                {
                    "error": "MISSING_COLUMNS", 
                    "columns": missing,
                    "message": f"Missing columns: {', '.join(missing)}"
                },
                status=400
            )

        # DATA PROCESSING
        dataset, _ = Dataset.objects.get_or_create(
            is_active=True,
            is_active_for_students=False,
            defaults={
                'name': f'Student Seating - {datetime.now().strftime("%Y-%m-%d %H:%M")}',
                'exam_type': 'end_semester'
            }
        )
        
        # Clear old data
        ExamRecord.objects.filter(dataset=dataset).delete()
        
        created_count = 0
        rooms_created = set()
        
        for index, row in df.iterrows():
            try:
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
                    try:
                        exam_date = pd.to_datetime(exam_date_val).date()
                    except:
                        exam_date = timezone.now().date()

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
                
                if hall_number and hall_number.upper() != 'NAN':
                    room, created = Room.objects.get_or_create(room_number=hall_number, defaults={'capacity':30, 'is_available':True})
                    if created: rooms_created.add(hall_number)
                
                created_count += 1
            except Exception:
                continue

        return JsonResponse({
            "message": "Student hall seating uploaded successfully",
            "records": created_count,
            "rooms_created": len(rooms_created),
            "file_type": "xlsx" if filename.endswith(".xlsx") else "xls"
        })

    except Exception as e:
        return JsonResponse(
            {"error": "SERVER_ERROR", "details": str(e), "message": "Internal Server Error"},
            status=500
        )
