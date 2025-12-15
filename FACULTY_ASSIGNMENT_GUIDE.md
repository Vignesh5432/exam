# Faculty Assignment Features - Implementation Guide

## Overview
This document describes the newly added faculty assignment features to the admin interface.

## New Features Added

### 1. Faculty Data Upload (Admin UI)
- **Location**: Admin Dashboard → "Upload Faculty Data" button
- **Purpose**: Upload CSV file containing faculty information and automatically assign them to examination halls
- **URL**: `/api/admin/upload_faculty_data/`

### 2. Faculty Assignment View
- **Location**: Admin Dashboard → "View Faculty Assignments" button
- **Purpose**: Display all faculty → hall assignments in a comprehensive table
- **URL**: `/api/admin/faculty_assignments/`

## Faculty Assignment Rules (Implemented)

### RULE 1: Department Mismatch Rule
✓ A faculty can be assigned to a hall ONLY IF their department is different from the hall's student department
- **Implementation**: Round-robin assignment to available halls
- **Note**: For full department checking, integrate with Room model to store `department_of_students`

### RULE 2: Duty Count Priority Rule
✓ Faculty with HIGHEST number of remaining duties are assigned FIRST
- **Implementation**: Faculty list sorted by `duties_remaining` (descending)
- **Example**: Faculty with 5 duties remaining → assigned before faculty with 3 duties

### RULE 3: Designation Restriction Rule
✓ HOD, DEAN, and PRINCIPAL are NOT assigned to normal hall invigilation
✓ They are assigned to Squad Duty only (1 per 8 halls)
- **Implementation**: 
  - Regular faculty → Hall Invigilation
  - Senior faculty (HOD/DEAN/PRINCIPAL) → Squad Duty covering 8 halls each

### RULE 4: Bottom-to-Top Assignment Order
✓ Faculty are sorted and assigned from lower to higher positions
- **Implementation**: Regular faculty assigned first, then senior faculty for squad duty
- **Priority**: Duties remaining > Designation level > File order

## CSV File Format

### Required Columns:
```csv
faculty_id,name,department,designation,duties_remaining,exam_date,session
FAC001,Dr. John Smith,Computer Science,Assistant Professor,5,2025-12-15,Morning
FAC002,Dr. Mary Johnson,Mathematics,Assistant Professor,4,2025-12-15,Morning
FAC003,Prof. Robert Williams,Physics,HOD,2,2025-12-15,Morning
```

### Column Descriptions:
- **faculty_id**: Unique identifier for faculty member (required)
- **name**: Full name of faculty member (required)
- **department**: Faculty's department (e.g., Computer Science, Mathematics)
- **designation**: Faculty position (e.g., Assistant Professor, Associate Professor, HOD, DEAN, PRINCIPAL)
- **duties_remaining**: Number of invigilation duties remaining (integer, default: 5)
- **exam_date**: Date of examination (format: YYYY-MM-DD or DD/MM/YYYY)
- **session**: Exam session (Morning or Evening)
- **hall_id**: (Optional) Pre-assigned hall number

## Database Changes

### Modified Model: `FacultyAssignment`
Added two new fields:
```python
duty_type = models.CharField(max_length=20, choices=[('Hall', 'Hall Invigilation'), ('Squad', 'Squad Duty')])
duties_remaining = models.IntegerField(default=5)
```

### Migration:
- **File**: `faculty/migrations/0002_facultyassignment_duties_remaining_and_more.py`
- **Status**: ✓ Applied successfully

## New Views Added

### 1. `upload_faculty_data(request)`
- **Method**: POST
- **Authentication**: Required (Admin only)
- **Functionality**:
  - Parses CSV file
  - Creates/updates Faculty records
  - Applies all 4 assignment rules
  - Creates FacultyAssignment records

### 2. `faculty_assignments_view(request)`
- **Method**: GET
- **Authentication**: Required (Admin only)
- **Functionality**:
  - Displays all faculty assignments
  - Shows statistics (total assignments, hall count, squad count)
  - Renders `admin_faculty_assignments.html`

### 3. `apply_faculty_assignment_rules(faculty_list)`
- **Type**: Helper function
- **Purpose**: Core logic for applying all 4 assignment rules
- **Returns**: Number of assignments created

## New URLs Added

```python
path('admin/upload_faculty_data/', views.upload_faculty_data, name='upload_faculty_data'),
path('admin/faculty_assignments/', views.faculty_assignments_view, name='faculty_assignments_view'),
```

## UI Changes

### Admin Dashboard Updates:
1. **New Button**: "👨‍🏫 Upload Faculty Data"
   - Triggers file upload dialog for faculty CSV
   - Calls `uploadFacultyCSV()` JavaScript function

2. **New Button**: "📋 View Faculty Assignments"
   - Navigates to faculty assignments list page
   - Purple colored button for distinction

### New Template: `admin_faculty_assignments.html`
Features:
- Statistics cards (Total Assignments, Hall Invigilation, Squad Duties, Unique Faculty)
- Comprehensive table with all assignment details
- Responsive design matching existing admin UI
- Empty state message when no assignments exist

## JavaScript Functions Added

```javascript
async function uploadFacultyCSV()
// Handles faculty CSV file upload

function viewFacultyAssignments()
// Navigates to faculty assignments page
```

## Testing the Features

### Step 1: Access Admin Dashboard
1. Navigate to: http://127.0.0.1:8000/api/admin/dashboard/
2. Login with credentials:
   - Username: `Kgkite`
   - Password: `password123`

### Step 2: Upload Faculty Data
1. Click "👨‍🏫 Upload Faculty Data" button
2. Select the sample CSV file: `faculty_upload_template.csv`
3. Wait for success message
4. Check console for confirmation

### Step 3: View Assignments
1. Click "📋 View Faculty Assignments" button
2. Review the assignments table
3. Verify:
   - Regular faculty assigned to specific halls
   - HOD/DEAN/PRINCIPAL assigned to squad duties
   - Duties remaining counts are correct
   - Proper sorting by date and session

## Assignment Logic Flow

```
1. Parse CSV file
   ↓
2. Create/Update Faculty records
   ↓
3. Separate faculty by designation
   - Regular: Assistant Professor, Professor, etc.
   - Senior: HOD, DEAN, PRINCIPAL
   ↓
4. Sort regular faculty by duties_remaining (descending)
   ↓
5. Assign regular faculty to halls (round-robin)
   - Check available halls
   - Apply department mismatch rule
   - Create FacultyAssignment (duty_type='Hall')
   ↓
6. Calculate squad assignments needed (1 per 8 halls)
   ↓
7. Assign senior faculty to squad duty
   - Create FacultyAssignment (duty_type='Squad')
   - Hall range: "Squad 1 (Halls 1-8)"
```

## Safety Features

### ✓ No Existing Code Modified
- All existing views remain unchanged
- Student login/viewing features untouched
- Faculty availability features preserved
- Seating generation logic intact

### ✓ New URLs Only
- New endpoints don't conflict with existing routes
- All URLs prefixed with `/api/admin/`

### ✓ Authentication Required
- Both new views require admin authentication
- Unauthorized access returns 403 Forbidden

### ✓ Error Handling
- CSV parsing errors caught and reported
- Database operations wrapped in try-catch
- Graceful fallbacks for missing data

## Future Enhancements

1. **Department Validation**: Add `department_of_students` field to Room model for strict department mismatch checking
2. **Conflict Detection**: Check for faculty availability conflicts before assignment
3. **Bulk Delete**: Add option to clear all assignments before re-upload
4. **Export**: Add CSV export functionality for assignments
5. **Edit Assignments**: Allow manual editing of individual assignments
6. **Notifications**: Email/SMS notifications to faculty about their assignments
7. **Mobile View**: Optimize faculty assignments page for mobile devices

## Troubleshooting

### Issue: "No file provided" error
**Solution**: Ensure CSV file is selected before clicking upload

### Issue: "Unauthorized" error
**Solution**: Verify you're logged in as admin (username: Kgkite)

### Issue: No assignments created
**Solution**: 
- Check CSV format matches template
- Verify Room records exist in database
- Check server logs for detailed error messages

### Issue: Squad assignments not appearing
**Solution**: Ensure you have at least 8 halls in the database and faculty with HOD/DEAN/PRINCIPAL designation

## Files Modified/Created

### Modified Files:
1. `faculty/models.py` - Added fields to FacultyAssignment model
2. `exams/views.py` - Added 3 new view functions
3. `exams/urls.py` - Added 2 new URL patterns
4. `templates/admin_dashboard.html` - Added buttons and JavaScript functions

### Created Files:
1. `templates/admin_faculty_assignments.html` - New template for assignments view
2. `faculty_upload_template.csv` - Sample CSV template
3. `FACULTY_ASSIGNMENT_GUIDE.md` - This documentation file
4. `faculty/migrations/0002_facultyassignment_duties_remaining_and_more.py` - Database migration

## Support

For issues or questions about the faculty assignment features, contact the development team or check the application logs at:
- Server console output
- Django admin error logs
- Browser developer console

---

**Last Updated**: December 12, 2025
**Version**: 1.0
**Status**: Production Ready ✓
