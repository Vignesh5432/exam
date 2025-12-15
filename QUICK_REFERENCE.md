# 🚀 QUICK REFERENCE GUIDE

## Server & Access

**Server:** http://127.0.0.1:8000/

**Admin Credentials:**
- Username: `Kgkite`
- Password: `password123`

## 📍 Key URLs

### Admin:
- Dashboard: `/api/admin/dashboard/`
- Faculty Assignments: `/api/admin/faculty_assignments/`
- Upload Faculty: Click button in dashboard

### Faculty:
- Login: `/api/faculty/login/`
- Dashboard: `/api/faculty/dashboard/`
- Student Seating: `/api/faculty/student_hall_seating/`
- Substitution: `/api/faculty/substitute/`
- History: `/api/faculty/allocation_status/`

## 🎯 Quick Actions

### Upload Faculty Data:
1. Login as admin
2. Click "👨‍🏫 Upload Faculty Data"
3. Select CSV file
4. Wait for confirmation

### View Assignments:
1. Login as admin
2. Click "📋 View Faculty Assignments"
3. See all faculty → hall mappings

### Mark Unavailable (Faculty):
1. Login as faculty
2. Go to "Manage Substitution"
3. Enter reason
4. Click "Mark as Not Available"
5. Substitute assigned automatically

### View Student Seating (Faculty):
1. Login as faculty
2. Dashboard → "View Student Seating"
3. See all students in your hall

## 📊 Assignment Rules

1. **Department Mismatch** - Faculty ≠ Student department
2. **Duty Priority** - Highest duties_remaining first
3. **Senior Exclusion** - HOD/DEAN/PRINCIPAL → Squad only
4. **Squad Duty** - 1 senior per 8 halls
5. **Bottom-to-Top** - Regular faculty before senior

## 📝 CSV Format

```csv
faculty_id,name,department,designation,duties_remaining,exam_date,session
FAC001,Dr. John Smith,Computer Science,Assistant Professor,5,2025-12-15,Morning
FAC002,Prof. Mary,Mathematics,HOD,2,2025-12-15,Morning
```

## 🔧 Common Tasks

### Add New Faculty Assignment:
Upload CSV with new faculty data

### Check Today's Duty:
Login → Dashboard shows today's duty automatically

### Find Substitute:
System finds automatically when faculty marks unavailable

### View All History:
Faculty Dashboard → See "Hall Assignments & Student Distribution" table

## ⚠️ Important Notes

- HOD/DEAN/PRINCIPAL cannot access substitution page
- HOD only sees squad duties
- Regular faculty only sees hall duties
- Substitutes must be from same department
- Department extracted from student register numbers

## 🐛 Troubleshooting

**Upload fails:**
- Check CSV format
- Verify faculty_id and name present
- Ensure dates in YYYY-MM-DD format

**No assignments visible:**
- Upload faculty CSV first
- Check exam_date is correct
- Verify rooms exist in database

**Substitution not working:**
- Ensure reason is entered
- Check same department faculty available
- Verify faculty not HOD/DEAN/PRINCIPAL

## ✅ Feature Checklist

- ✅ Faculty upload with CSV
- ✅ Auto assignment with 5 rules
- ✅ Admin assignments view
- ✅ Faculty dashboard with today's duty
- ✅ HOD-specific dashboard
- ✅ Student hall seating page
- ✅ Duty history view
- ✅ Mark unavailable functionality
- ✅ Auto substitution logic
- ✅ Substitution management UI

## 📚 Documentation

- `COMPLETE_IMPLEMENTATION_SUMMARY.md` - Full details
- `FACULTY_ASSIGNMENT_GUIDE.md` - Assignment rules
- `faculty_upload_template.csv` - Sample data

---

**All features working!** 🎉
