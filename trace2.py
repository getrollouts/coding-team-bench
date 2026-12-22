
import csv
from datetime import datetime, date

CURRENT_YEAR = 2026

members = []
with open('examples/members.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        members.append(row)

# Calculate fees
print("=== MEMBER FEES ===")
for m in members:
    birth = datetime.strptime(m['birth_date'], '%Y-%m-%d').date()
    joined = datetime.strptime(m['joined'], '%Y-%m-%d').date()
    
    if date(CURRENT_YEAR, birth.month, birth.day) > date(CURRENT_YEAR, 1, 1):
        age = CURRENT_YEAR - birth.year - 1
    else:
        age = CURRENT_YEAR - birth.year
    
    status = m['status'].strip()
    if status == 'honorary':
        fee = 0
    elif status == 'student':
        base = 80
    elif status == 'pensioner':
        base = 80
    elif age < 18:
        base = 60
    else:
        base = 120
    
    joined_after_june = joined.month > 6 or (joined.month == 6 and joined.day > 30)
    if joined_after_june:
        fee = base / 2
    else:
        fee = base
    
    print(f"{m['member_id']}: {m['name']}, age={age}, status={status}, joined={m['joined']}, fee={fee}, family={m['family_id']}")

# Check specific cases:
# M005 Marco Bianchi: regular, age 35, joined 2019-08-20 (after June) -> 60
# M007 Jonas Keller: student, age 22, joined 2022-09-01 (after June) -> 40
# M011 Beat Frei: regular, age 46, joined 2026-08-15 (after June) -> 60
# M017 Daniel Graf: regular, age 40, joined 2026-07-01 (after June) -> 60
# M019 Kevin Baumann: regular, age 15, joined 2026-06-30 (NOT after June, day 30 is not > 30) -> 60
# M024 Nadine Lehmann: regular, age 34, joined 2021-09-01 (after June) -> 60

print()
print("=== PAYMENT ASSIGNMENT ===")
print("M005: 120 from Marco Bianchi - Beitrag 2026 M005 -> member_id M005 found, paid 120, owed 60 -> overpaid by 60")
print("M007: 40 + 40 from Jonas Keller -> paid 80, owed 40 -> overpaid by 40")
print("M006: 80 from S. Meier -> pensioner, owed 80, paid 80 -> 0")
print("M009+M010 (F02 Steiner): 180 from P. Steiner -> family payment")
print("  F02: M009 (60) + M010 (120) = 180 owed, 180 paid -> 0")
print("M012: 120 from Claudia Mueller -> regular, owed 120, paid 120 -> 0")
print("M013: Stefan Mueller -> regular, owed 120, no payments -> 120")
print("M014: 60 from Fabienne Schmidt (M014) -> student, owed 80, paid 60 -> 20")
print("M015: 80 from Hr. Weber (Urs Weber) -> pensioner, owed 80, paid 80 -> 0")
print("M016: Mia Weber -> regular, age 17, owed 60, no payments -> 60")
print("M017: Daniel Graf -> regular, joined 2026-07-01, half fee = 60, no payments -> 60")
print("M018: 150 from Elena Rossi -> regular, owed 120, paid 150 -> overpaid")
print("M019: 60 from Baumann Kevin -> regular, joined 2026-06-30, NOT after June, owed 60, paid 60 -> 0")
print("M011: 60 from Beat Frei -> regular, joined 2026-08-15, half fee = 60, paid 60 -> 0")
print("M020+M021+M022 (F03 Zimmermann): 100 + 100 = 200 paid")
print("  F03: M020 (120) + M021 (120) + M022 (80) = 320, cap 260, paid 200 -> owe 60")
print("  Proportional: M020: 120/260*60 = 27.69, M021: 120/260*60 = 27.69, M022: 80/260*60 = 18.46")
print("M024: 120 from N. Lehmann -> regular, joined 2021-09-01, half fee = 60, paid 120 -> overpaid")

# F01 Huber: M001(120) + M002(120) + M003(60) + M004(60) = 360, cap 260, paid 260 -> 0
