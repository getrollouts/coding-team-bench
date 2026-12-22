
import csv
import os
import tempfile
import shutil
import sys
sys.path.insert(0, '.')
from club_fees import load_members, load_bank, assign_payments, calculate_outstanding

# Complex test: family with split payments and overpayment
members_data = [
    ["member_id","name","birth_date","address","email","joined","family_id","status"],
    ["M001","Parent One","1980-01-01","123 Main St","","2020-01-01","F01","regular"],
    ["M002","Child One","2010-01-01","123 Main St","","2020-01-01","F01","regular"],
]

payments_data = [
    ["date","amount","sender","reference"],
    ["2026-01-15","100","Parent One","Beitrag Teil 1"],
    ["2026-02-15","100","Parent One","Beitrag Teil 2"],
    ["2026-03-15","100","Parent One","Beitrag Teil 3"],
]

tmpdir = tempfile.mkdtemp()
members_file = os.path.join(tmpdir, 'members.csv')
bank_file = os.path.join(tmpdir, 'bank.csv')

with open(members_file, 'w', newline='') as f:
    writer = csv.writer(f)
    for row in members_data:
        writer.writerow(row)

with open(bank_file, 'w', newline='') as f:
    writer = csv.writer(f)
    for row in payments_data:
        writer.writerow(row)

members = load_members(members_file)
payments = load_bank(bank_file)

member_payments, family_payments, unmatched = assign_payments(members, payments)
outstanding = calculate_outstanding(members, member_payments, family_payments)

print("Complex test: Family with split payments and overpayment")
print(f"  Family F01: M001 (120) + M002 (60) = 180 owed, cap 260")
print(f"  Paid: 100 + 100 + 100 = 300")
print(f"  Since 300 > 180, outstanding should be 0 for both")
print(f"  M001 outstanding: {outstanding['M001']}")
print(f"  M002 outstanding: {outstanding['M002']}")

# Check unmatched
print(f"  Unmatched payments: {len(unmatched)}")
for p in unmatched:
    print(f"    {p}")

# Expected: both 0, 0 unmatched (since "Parent One" should match M001)
if outstanding['M001'] == 0 and outstanding['M002'] == 0:
    print("  PASS")
else:
    print("  FAIL")

shutil.rmtree(tmpdir)
