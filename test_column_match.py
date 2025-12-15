#!/usr/bin/env python
"""Test column name matching logic"""

# Simulated column names from user's file
columns = ['record', 'registerno', 'studentname', 'coursecode', 'coursetitle', 'examdate', 'examsession', 'examhallnumber', 'examseatnumber']

# Expected column name variations for each field
register_variations = ['register-no', 'register no', 'reg no', 'regno', 'roll no', 'rollno', 'register number', 'registration number', 'registerno', 'regd no', 'regd.no']
name_variations = ['student name', 'name', 'studentname', 'student', 'student_name']
hall_variations = ['hall / room', 'hall/room', 'exam hall number', 'examhallnumber', 'hall number', 'hall no', 'exam hall', 'hall', 'room number', 'room', 'hall_number', 'room_number', 'hallno', 'roomno']
seat_variations = ['seat number', 'exam seat number', 'examseatnumber', 'seat no', 'exam seat', 'seat', 'seat_number', 'seatno']

def check_match(column_name, variations):
    """Check if column matches any variation"""
    col_lower = column_name.lower()
    for var in variations:
        if var.lower() == col_lower:
            return True, var
    return False, None

print("Column Matching Test:")
print("=" * 60)

for col in columns:
    print(f"\nColumn: '{col}'")
    
    # Test register number
    match, var = check_match(col, register_variations)
    if match:
        print(f"  ✓ MATCHES Register Number (via '{var}')")
    
    # Test student name
    match, var = check_match(col, name_variations)
    if match:
        print(f"  ✓ MATCHES Student Name (via '{var}')")
    
    # Test hall
    match, var = check_match(col, hall_variations)
    if match:
        print(f"  ✓ MATCHES Hall Number (via '{var}')")
    
    # Test seat
    match, var = check_match(col, seat_variations)
    if match:
        print(f"  ✓ MATCHES Seat Number (via '{var}')")

print("\n" + "=" * 60)
print("Summary:")
print("  - registerno → Should match Register Number ✓")
print("  - studentname → Should match Student Name ✓")
print("  - examhallnumber → Should match Hall Number ✓")
print("  - examseatnumber → Should match Seat Number ✓")
