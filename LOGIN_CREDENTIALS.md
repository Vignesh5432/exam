# 🔐 FACULTY AUTOMATION SYSTEM - LOGIN CREDENTIALS

## 📍 Access URLs

- **Main Portal:** http://127.0.0.1:8000/
- **Faculty Login:** http://127.0.0.1:8000/api/faculty/login/
- **Admin Dashboard:** http://127.0.0.1:8000/api/admin/dashboard/

---

## 👨‍💼 ADMIN CREDENTIALS

### Admin User
- **Username:** `Kgkite`
- **Password:** `password123`
- **Access Level:** Full admin access
- **Can Access:**
  - Admin dashboard
  - Faculty assignments view
  - Upload faculty data
  - Upload student CSV
  - Generate seating plans
  - View all data

---

## 👨‍🏫 FACULTY CREDENTIALS

### Faculty Login Options:
You can login using either:
- **Email address** (e.g., anitha.m@kgkite.ac.in)
- **Username** (e.g., anitha.m)

**Universal Faculty Password:** `faculty123`

---

### Faculty 1: Regular Faculty (Computer Science)
- **Email:** `anitha.m@kgkite.ac.in`
- **Username:** `anitha.m`
- **Password:** `faculty123`
- **Name:** Dr. Anitha M
- **Department:** Computer Science
- **Designation:** Assistant Professor
- **Can Access:**
  - Faculty dashboard with today's duty
  - Student hall seating
  - Substitution management
  - Allocation status/history

---

### Faculty 2: Regular Faculty (Mathematics)
- **Email:** `rajesh.k@kgkite.ac.in`
- **Username:** `rajesh.k`
- **Password:** `faculty123`
- **Name:** Dr. Rajesh Kumar
- **Department:** Mathematics
- **Designation:** Assistant Professor
- **Can Access:**
  - Faculty dashboard with today's duty
  - Student hall seating
  - Substitution management
  - Allocation status/history

---

### Faculty 3: HOD (Physics) - Senior Faculty
- **Email:** `priya.s@kgkite.ac.in`
- **Username:** `priya.s`
- **Password:** `faculty123`
- **Name:** Prof. Priya Sharma
- **Department:** Physics
- **Designation:** HOD
- **Special Access:**
  - Faculty dashboard (squad duty only)
  - Allocation status (squad duties only)
- **CANNOT Access:**
  - Student hall seating
  - Substitution management (403 Forbidden)

---

### Faculty 4: Regular Faculty (Chemistry)
- **Email:** `mohammed.a@kgkite.ac.in`
- **Username:** `mohammed.a`
- **Password:** `faculty123`
- **Name:** Dr. Mohammed Ali
- **Department:** Chemistry
- **Designation:** Associate Professor
- **Can Access:**
  - Faculty dashboard with today's duty
  - Student hall seating
  - Substitution management
  - Allocation status/history

---

## 🧪 Testing Instructions

### Test Regular Faculty Login:
1. Go to http://127.0.0.1:8000/api/faculty/login/
2. Enter email: `anitha.m@kgkite.ac.in`
3. Enter password: `faculty123`
4. Click Login
5. You'll see the faculty dashboard

### Test HOD Login:
1. Go to http://127.0.0.1:8000/api/faculty/login/
2. Enter email: `priya.s@kgkite.ac.in`
3. Enter password: `faculty123`
4. Click Login
5. You'll see HOD-specific dashboard (squad duty only)

### Test Admin Login:
1. Go to http://127.0.0.1:8000/api/admin/dashboard/
2. Or click admin login from main page
3. Enter username: `Kgkite`
4. Enter password: `password123`
5. You'll see admin dashboard with all controls

---

## 🎯 Quick Test Scenarios

### Scenario 1: Upload Faculty Data (Admin)
1. Login as admin (Kgkite/password123)
2. Click "👨‍🏫 Upload Faculty Data"
3. Upload `faculty_upload_template.csv`
4. Verify success message
5. Click "📋 View Faculty Assignments"
6. See all assignments created

### Scenario 2: View Today's Duty (Regular Faculty)
1. Login as faculty (anitha.m@kgkite.ac.in/faculty123)
2. Dashboard shows today's duty automatically
3. Click "👥 View Student Seating"
4. See students in your hall

### Scenario 3: Mark Unavailable (Regular Faculty)
1. Login as faculty (rajesh.k@kgkite.ac.in/faculty123)
2. Click "🔄 Manage Substitution"
3. Enter reason for unavailability
4. Click "Mark as Not Available"
5. System finds substitute automatically
6. Dashboard updates with substitute info

### Scenario 4: HOD Dashboard (Senior Faculty)
1. Login as HOD (priya.s@kgkite.ac.in/faculty123)
2. See squad duty information only
3. Try to access substitution page → 403 Error (expected)
4. Can only view allocation status with squad duties

---

## 🔑 Password Management

### To Change Faculty Password:
Run this in terminal:
```bash
D:/integration/.venv/Scripts/python.exe manage.py shell
```

Then:
```python
from django.contrib.auth.models import User
user = User.objects.get(username='anitha.m')
user.set_password('new_password_here')
user.save()
```

### To Reset All Faculty Passwords:
Edit and run `create_faculty_users.py` again with new DEFAULT_PASSWORD value.

---

## 📝 Notes

- All faculty users are already created in the database
- Passwords are hashed for security
- Faculty can login with email OR username
- Case-insensitive email matching
- HOD designation is automatically detected (HOD, DEAN, PRINCIPAL keywords)
- Regular faculty and HOD have different dashboard views

---

## ⚠️ Important Security Notes

- These are TEST credentials for development
- Change passwords before production deployment
- Admin password should be changed immediately
- Consider implementing password complexity requirements
- Enable SSL/HTTPS in production
- Implement rate limiting for login attempts

---

## 📞 Troubleshooting

### "Invalid credentials" error:
- Verify email/username spelling
- Check password is exactly `faculty123`
- Ensure caps lock is off
- Try using email instead of username or vice versa

### Cannot access certain pages:
- Check if you're logged in as HOD (restricted access)
- Verify you have the correct role for that feature
- Check if you have any assignments for today

### Faculty not in database:
- Run `create_faculty_users.py` script again
- Check Django admin for user/faculty records
- Verify database migrations are applied

---

**Last Updated:** December 12, 2025
**All users verified and ready to use!** ✅
