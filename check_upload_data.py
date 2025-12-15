import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from exams.models import ExamRecord, Room, Dataset

# Check datasets
datasets = Dataset.objects.all()
print(f"Total Datasets: {datasets.count()}")
for d in datasets:
    print(f"  - ID: {d.id}, Name: {d.name}")
    
# Check exam records
records = ExamRecord.objects.all()
print(f"\nTotal Exam Records: {records.count()}")
if records.exists():
    print("\nFirst 5 records:")
    for rec in records[:5]:
        print(f"  - Reg: {rec.register_no}, Name: {rec.student_name}, Hall: {rec.exam_hall_number}, Seat: {rec.exam_seat_number}")
else:
    print("  No exam records found!")

# Check rooms
rooms = Room.objects.all()
print(f"\nTotal Rooms: {rooms.count()}")
if rooms.exists():
    print("\nRooms:")
    for room in rooms:
        print(f"  - {room.room_number}: Capacity={room.capacity}, Available={room.is_available}")
else:
    print("  No rooms found!")
