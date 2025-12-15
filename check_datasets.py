import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'exam_portal.settings')
django.setup()

from exams.models import Dataset

datasets = Dataset.objects.all()
print(f'Total Datasets: {datasets.count()}')
if datasets.exists():
    for d in datasets:
        print(f'  - ID: {d.id}, Name: {d.name}, Created: {d.created_at}')
else:
    print("No datasets found in database!")
    print("\nCreating a default dataset...")
    
    # Create a default dataset
    default_dataset = Dataset.objects.create(
        name="Default Dataset",
        description="Auto-created default dataset for student records"
    )
    print(f"✅ Created dataset: ID={default_dataset.id}, Name={default_dataset.name}")
