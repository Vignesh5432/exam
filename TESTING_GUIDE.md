# TESTING GUIDE - Admin Module Restructure

## Prerequisites
- Server running at: http://127.0.0.1:8000/
- Admin credentials: `Kgkite / password123`
- Sample Excel file ready with required columns

---

## Test Scenario 1: Upload and Activation Flow

### Step 1: Initial State (Before Upload)
1. Login as admin at: http://127.0.0.1:8000/api/admin/login/
2. Navigate to: http://127.0.0.1:8000/api/admin/dashboard/
3. **Verify**: Active button is disabled (grayed out)
4. **Verify**: Only 6 options visible:
   - Upload Student Seating
   - Active (disabled)
   - Department & Count of Faculty
   - View Faculty Assignments
   - Refresh Allocation
   - Faculty Data

### Step 2: Upload Student Seating
1. Click "Upload Student Seating"
2. Select an Excel file (.xlsx or .xls) with these columns:
   - Registerno
   - StudentName
   - Coursecode
   - CourseTitle
   - ExamDate (format: YYYY-MM-DD)
   - ExamSession (FN or AN)
   - ExamHallNumber
   - ExamSeatNumber
3. **Expected Result**: 
   - Success message: "Successfully uploaded X student records. Created Y new rooms: [room numbers]. Click 'Active' to make this data visible."
   - Active button becomes enabled (green background)

### Step 3: Verify Students Cannot Access (Before Activation)
1. Open a new incognito/private window
2. Navigate to: http://127.0.0.1:8000/ (student login)
3. Try to login with any Register No and DOB
4. **Expected Result**: "No data available. Please check back later."

### Step 4: Activate Dataset
1. Back in admin dashboard
2. Click "Active" button
3. **Confirmation Dialog**: "Once activated, students and faculty will be able to view the data. This action can only be done once per upload. Continue?"
4. Click OK
5. **Expected Result**:
   - Success message: "Dataset activated! X student records are now visible to students and faculty."
   - Active button becomes disabled and gray
6. **Try clicking Active again**: Should not work (button disabled)

### Step 5: Verify Students CAN Access (After Activation)
1. In the incognito window
2. Try student login again with correct Register No and DOB
3. **Expected Result**: Should see student dashboard with:
   - Register Number
   - Student Name
   - Course Code and Title
   - Exam Date
   - Exam Session
   - Exam Hall Number
   - Exam Seat Number

---

## Test Scenario 2: Faculty Assignment

### Step 1: Try Before Activation (Should Fail)
1. **SKIP THIS** - We already activated in previous test
2. If testing fresh: Click "Department & Count of Faculty" before uploading/activating
3. **Expected Result**: Error message: "Please upload student seating and click 'Active' before assigning faculty."

### Step 2: Assign Faculty (After Activation)
1. Click "Department & Count of Faculty"
2. Select a department (e.g., ECE)
3. Enter count (e.g., 3)
4. Click "Fetch Faculty"
5. **Expected Result**:
   - List of 3 faculty members shown
   - Each has: Employee Code, Name, Department, Assigned Hall
   - Assigned Hall column should show actual hall numbers from student seating (e.g., "31 (FN)", "32 (FN)")

### Step 3: View Faculty Assignments
1. Back to admin dashboard
2. Click "View Faculty Assignments"
3. **Expected Result**:
   - Table showing all assigned faculty
   - Columns: Employee Code, Faculty Name, Department, Assigned Hall, Exam Date, Session, Duty Type, Status
   - Summary cards showing: Total Assignments, Unique Faculty, Halls Assigned

### Step 4: Verify Faculty Can Access Dashboard
1. If you have faculty login credentials, login as faculty
2. Navigate to faculty dashboard
3. **Expected Result**: Should see their assigned hall and related information
4. **Before activation**: Would have shown "No active exam data available"

---

## Test Scenario 3: Faculty Data Management

### Step 1: Open Faculty Data Page
1. In admin dashboard
2. Click "Faculty Data"
3. **Expected Result**:
   - Information box showing dataset location: `D:\integration\FACULTY_DATASET (1).xlsx`
   - Instructions for managing faculty data
   - List of 9 department worksheets
   - Required columns listed
   - Current faculty list grouped by department

### Step 2: View Different Departments
1. Click different department tabs (AIML, CYS, AIDS, CSE, MECH, ECE, CSBS, MBA, S&H)
2. **Expected Result**: Faculty list updates to show that department's faculty

### Step 3: Understand Management Process
1. **Note**: Actual editing is done in Excel file, not in the web interface
2. The page is informational and shows current state
3. To add/edit/delete faculty:
   - Open the Excel file
   - Make changes in the appropriate department worksheet
   - Save the file
   - Changes will be reflected in next faculty assignment operation

---

## Test Scenario 4: Refresh Allocation

### Step 1: View Current Data
1. Note the number of:
   - Student records uploaded
   - Faculty assignments created
   - Rooms created

### Step 2: Refresh
1. Click "Refresh Allocation"
2. **Warning Dialog**: "⚠️ WARNING: This will delete all student seating and faculty assignments for a fresh start. Faculty master data will NOT be deleted. Continue?"
3. Click OK
4. **Expected Result**: 
   - Success message: "Allocation refreshed successfully! Deleted X student records and Y faculty assignments. Ready for next exam."

### Step 3: Verify Deletion
1. Click "View Faculty Assignments"
   - **Expected Result**: "No faculty assignments found."
2. Try student login
   - **Expected Result**: "No data available. Please check back later."
3. Active button should be disabled again (ready for fresh upload)

### Step 4: Verify Faculty Data Preserved
1. Click "Faculty Data"
2. **Expected Result**: All faculty still visible (NOT deleted)
3. Faculty master dataset intact

---

## Test Scenario 5: Complete Cycle

### End-to-End Test
1. Upload student seating → Success
2. Active button enabled → ✓
3. Students cannot access → ✓
4. Click Active → Success
5. Active button disabled → ✓
6. Students CAN access → ✓
7. Assign faculty → Success
8. View assignments → Data visible
9. Faculty can access dashboard → ✓
10. Refresh allocation → Everything cleared
11. Faculty data still exists → ✓
12. Ready for next exam → ✓

---

## Expected Column Format in Excel

### Sample Excel Structure:
```
| Registerno | StudentName | Coursecode | CourseTitle | ExamDate   | ExamSession | ExamHallNumber | ExamSeatNumber |
|------------|-------------|------------|-------------|------------|-------------|----------------|----------------|
| 21CS001    | John Doe    | CS101      | Data Struct | 2025-12-20 | FN          | 31             | 1              |
| 21CS002    | Jane Smith  | CS101      | Data Struct | 2025-12-20 | FN          | 31             | 2              |
| 21CS003    | Bob Johnson | CS101      | Data Struct | 2025-12-20 | FN          | 32             | 1              |
```

### Important Notes:
- ExamDate must be in YYYY-MM-DD format
- ExamSession must be "FN" (Forenoon) or "AN" (Afternoon)
- All fields are required
- Column names are flexible (registerno, register_no, regno all work)

---

## Troubleshooting

### Issue: Upload fails with "Missing required columns"
- **Solution**: Check column names match the expected format
- Alternative names accepted: registerno/register_no, studentname/student_name, etc.

### Issue: Active button stays disabled after upload
- **Solution**: Check browser console for errors
- Ensure upload was successful (check success message)

### Issue: Students see "No data available" after activation
- **Solution**: 
  - Verify activation was successful
  - Check that is_active_for_students = True in database
  - Ensure student Register No and DOB match uploaded data

### Issue: Faculty assignment shows "Unassigned" in hall column
- **Solution**: 
  - Ensure student seating was uploaded first
  - Verify Active was clicked before assigning faculty
  - Check that exam_date and exam_session match in upload

### Issue: Refresh doesn't clear data
- **Solution**: Check server logs for errors
- Verify database connection is active

---

## Database Verification (Optional)

### Check Dataset Activation Status:
```python
# In Django shell
from exams.models import Dataset
dataset = Dataset.objects.first()
print(f"Active: {dataset.is_active}")
print(f"Active for Students: {dataset.is_active_for_students}")
print(f"Activated at: {dataset.activated_at}")
```

### Check Student Records:
```python
from exams.models import ExamRecord
count = ExamRecord.objects.count()
print(f"Total records: {count}")
```

### Check Faculty Assignments:
```python
from faculty.models import FacultyAssignment
assignments = FacultyAssignment.objects.all()
for a in assignments:
    print(f"{a.faculty.name} -> Hall {a.hall_number} on {a.exam_date} ({a.session})")
```

---

## Success Criteria

All tests pass if:
- [x] Upload works with Excel files
- [x] Active button behavior correct (disabled → enabled → disabled)
- [x] Students blocked before activation
- [x] Students can access after activation
- [x] Faculty blocked before activation
- [x] Faculty assignment works after activation
- [x] Faculty assignments visible in table
- [x] Faculty data page shows correct information
- [x] Refresh clears student and assignment data
- [x] Refresh preserves faculty master data
- [x] System ready for next cycle after refresh

---

**Happy Testing! 🎉**

For any issues, check:
1. Server logs in terminal
2. Browser console for JavaScript errors
3. Django admin panel for database state
4. This guide's troubleshooting section
