
import csv
import os
import tempfile
import shutil
import sys
sys.path.insert(0, '.')
from club_fees import calculate_fee, load_members

# Test boundary cases for "joined after June"
members_data = [
    ["member_id","name","birth_date","address","email","joined","family_id","status"],
    ["M001","Test1","1990-01-01","123 Main St","","2026-06-30","","regular"],  # June 30 - NOT after June
    ["M002","Test2","1990-01-01","123 Main St","","2026-07-01","","regular"],  # July 1 - after June
    ["M003","Test3","1990-01-01","123 Main St","","2026-06-30","","student"],  # June 30 student
    ["M004","Test4","1990-01-01","123 Main St","","2026-07-01","","student"],  # July 1 student
]

tmpdir = tempfile.mkdtemp()
members_file = os.path.join(tmpdir, 'members.csv')
with open(members_file, 'w', newline='') as f:
    writer = csv.writer(f)
    for row in members_data:
        writer.writerow(row)

members = load_members(members_file)

print("Boundary tests for 'joined after June':")
for m in members:
    fee = calculate_fee(m)
    print(f"  {m['member_id']}: joined={m['joined']}, status={m['status']}, fee={fee}")

# Expected:
# M001: regular, June 30 -> full 120
# M002: regular, July 1 -> half 60
# M003: student, June 30 -> full 80
# M004: student, July 1 -> half 40

expected = {
    "M001": 120,
    "M002": 60,
    "M003": 80,
    "M004": 40,
}

all_ok = True
for m in members:
    actual = calculate_fee(m)
    exp = expected[m['member_id']]
    if actual != exp:
        print(f"  FAIL: {m['member_id']} expected {exp}, got {actual}")
        all_ok = False

if all_ok:
    print("All boundary tests passed!")

shutil.rmtree(tmpdir)
