# Sample Student Seating Excel File Structure

## File Format
- **Supported formats**: `.xlsx`, `.xls`
- **Required**: Single worksheet with all student data

---

## Required Columns

The system accepts flexible column naming. Any of these variations will work:

### 1. Register Number
- `Registerno` (preferred)
- `register_no`
- `Regno`

### 2. Student Name
- `StudentName` (preferred)
- `student_name`
- `Name`

### 3. Course Code
- `Coursecode` (preferred)
- `course_code`

### 4. Course Title
- `Coursetitle` (preferred)
- `course_title`
- `Course`

### 5. Exam Date
- `ExamDate` (preferred)
- `exam_date`
- `Date`
- **Format**: `YYYY-MM-DD` (e.g., 2025-12-20)

### 6. Exam Session
- `ExamSession` (preferred)
- `exam_session`
- `Session`
- **Values**: `FN` (Forenoon) or `AN` (Afternoon)

### 7. Exam Hall Number
- `ExamHallNumber` (preferred)
- `exam_hall_number`
- `HallNumber`
- `Hall`

### 8. Exam Seat Number
- `ExamSeatNumber` (preferred)
- `exam_seat_number`
- `SeatNumber`
- `Seat`

---

## Sample Excel Data

| Registerno | StudentName      | Coursecode | CourseTitle          | ExamDate   | ExamSession | ExamHallNumber | ExamSeatNumber |
|------------|------------------|------------|----------------------|------------|-------------|----------------|----------------|
| 21CS001    | John Doe         | CS101      | Data Structures      | 2025-12-20 | FN          | 31             | 1              |
| 21CS002    | Jane Smith       | CS101      | Data Structures      | 2025-12-20 | FN          | 31             | 2              |
| 21CS003    | Bob Johnson      | CS101      | Data Structures      | 2025-12-20 | FN          | 31             | 3              |
| 21CS004    | Alice Williams   | CS101      | Data Structures      | 2025-12-20 | FN          | 31             | 4              |
| 21CS005    | Charlie Brown    | CS102      | Algorithms           | 2025-12-20 | AN          | 32             | 1              |
| 21CS006    | Diana Prince     | CS102      | Algorithms           | 2025-12-20 | AN          | 32             | 2              |
| 21CS007    | Ethan Hunt       | CS102      | Algorithms           | 2025-12-20 | AN          | 32             | 3              |
| 21CS008    | Fiona Apple      | CS103      | Operating Systems    | 2025-12-21 | FN          | 33             | 1              |
| 21CS009    | George Martin    | CS103      | Operating Systems    | 2025-12-21 | FN          | 33             | 2              |
| 21CS010    | Helen Troy       | CS103      | Operating Systems    | 2025-12-21 | FN          | 33             | 3              |

---

## Important Notes

### 1. Date Format
- **Correct**: `2025-12-20`, `2025-01-15`
- **Incorrect**: `20/12/2025`, `12-20-2025`, `20-Dec-2025`

### 2. Session Values
- **Correct**: `FN`, `AN`
- **Incorrect**: `Forenoon`, `Afternoon`, `Morning`, `Evening`
- Case-insensitive: `fn`, `FN`, `Fn` all work

### 3. Hall Numbers
- Can be numeric: `31`, `32`, `33`
- Can be alphanumeric: `A101`, `B201`, `LAB1`
- System will auto-create Room objects for new halls

### 4. Seat Numbers
- Can be numeric: `1`, `2`, `3`
- Can be alphanumeric: `A1`, `B2`, `R1C1`

### 5. Empty Rows
- Empty rows are automatically skipped
- Rows with missing Register Number are skipped

---

## Data Validation Rules

### Automatically Handled:
- ✅ Extra spaces in column names
- ✅ Column name case variations
- ✅ Empty rows
- ✅ Trailing/leading spaces in values
- ✅ Numeric values treated as strings

### Must Be Correct:
- ❌ Date format must be YYYY-MM-DD
- ❌ Required columns must exist
- ❌ Register numbers should be unique

---

## Creating Your Excel File

### Option 1: Using Microsoft Excel
1. Open Excel
2. Create headers in first row (use preferred column names)
3. Enter student data in subsequent rows
4. Save as `.xlsx`

### Option 2: Using Google Sheets
1. Create spreadsheet with headers
2. Enter data
3. Download as `.xlsx` (File → Download → Microsoft Excel)

### Option 3: From CSV
1. Create CSV with required columns
2. Open in Excel
3. Save as `.xlsx`

---

## Example Files

### Minimal Example (5 students, 1 hall, 1 date)
```
Registerno | StudentName | Coursecode | CourseTitle | ExamDate   | ExamSession | ExamHallNumber | ExamSeatNumber
21CS001    | Student 1   | CS101      | Course 1    | 2025-12-20 | FN          | 31             | 1
21CS002    | Student 2   | CS101      | Course 1    | 2025-12-20 | FN          | 31             | 2
21CS003    | Student 3   | CS101      | Course 1    | 2025-12-20 | FN          | 31             | 3
21CS004    | Student 4   | CS101      | Course 1    | 2025-12-20 | FN          | 31             | 4
21CS005    | Student 5   | CS101      | Course 1    | 2025-12-20 | FN          | 31             | 5
```

### Complex Example (Multiple halls, sessions, dates)
```
Registerno | StudentName | Coursecode | CourseTitle | ExamDate   | ExamSession | ExamHallNumber | ExamSeatNumber
21CS001    | Student 1   | CS101      | Course 1    | 2025-12-20 | FN          | 31             | 1
21CS002    | Student 2   | CS101      | Course 1    | 2025-12-20 | FN          | 31             | 2
21CS003    | Student 3   | CS102      | Course 2    | 2025-12-20 | AN          | 32             | 1
21CS004    | Student 4   | CS102      | Course 2    | 2025-12-20 | AN          | 32             | 2
21CS005    | Student 5   | CS103      | Course 3    | 2025-12-21 | FN          | 33             | 1
21CS006    | Student 6   | CS103      | Course 3    | 2025-12-21 | FN          | 33             | 2
21CS007    | Student 7   | CS104      | Course 4    | 2025-12-21 | AN          | 34             | 1
21CS008    | Student 8   | CS104      | Course 4    | 2025-12-21 | AN          | 34             | 2
```

---

## Bulk Upload Best Practices

### For Large Files (1000+ students):
1. **Test First**: Upload a small sample (10-20 rows) to verify format
2. **Check Results**: Verify records and rooms created correctly
3. **Full Upload**: Upload complete file once format validated
4. **Monitor**: Watch upload progress message

### Performance Tips:
- Excel files load faster than CSV
- Remove unnecessary columns before upload
- Ensure no merged cells in data area
- Remove any formulas (convert to values)

---

## Common Issues and Fixes

### Issue: "Missing required columns"
**Fix**: Check column names match accepted variations
- Use simple column names without special characters
- Remove spaces from column names or use accepted variations
- Ensure all required columns exist

### Issue: "Upload failed: Invalid date format"
**Fix**: Convert dates to YYYY-MM-DD format
```
Excel formula: =TEXT(A2, "yyyy-mm-dd")
Where A2 contains original date
```

### Issue: Some rows skipped
**Possible reasons**:
- Empty Register Number
- Invalid date format in that row
- Special characters causing parsing error
**Fix**: Check upload message for count of skipped rows

### Issue: Duplicate halls created
**Not an issue**: System auto-creates unique halls
- Each unique hall number gets one Room object
- Duplicates are handled automatically

---

## After Upload Checklist

1. ✅ Check success message for record count
2. ✅ Verify room count matches expected halls
3. ✅ Note any rows skipped
4. ✅ Active button should be enabled
5. ✅ Data not yet visible to students (before clicking Active)

---

## Need Help?

### Generate Sample File:
Use this Python script to create a sample Excel file:

```python
import pandas as pd
from datetime import datetime, timedelta

# Create sample data
data = []
for i in range(1, 51):  # 50 students
    hall = 31 + (i-1) // 10  # 10 students per hall
    seat = ((i-1) % 10) + 1
    data.append({
        'Registerno': f'21CS{i:03d}',
        'StudentName': f'Student {i}',
        'Coursecode': 'CS101',
        'CourseTitle': 'Computer Science',
        'ExamDate': '2025-12-20',
        'ExamSession': 'FN' if i <= 25 else 'AN',
        'ExamHallNumber': str(hall),
        'ExamSeatNumber': str(seat)
    })

df = pd.DataFrame(data)
df.to_excel('sample_student_seating.xlsx', index=False)
print("Sample file created: sample_student_seating.xlsx")
```

---

**File Template**: Ready to use!
**System Status**: Accepting uploads at http://127.0.0.1:8000/api/admin/dashboard/
