import csv
from datetime import date

# Check M0210 from ds77
with open('acceptance/ds77/input/members.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['member_id'] == 'M0210':
            print(f"M0210: family_id={row['family_id']}, birth={row['birth_date']}, joined={row['joined']}, left={row['left']}, status={row['status']}")

# Check all members in family F001
with open('acceptance/ds77/input/members.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['family_id'] == 'F001':
            print(f"  {row['member_id']}: birth={row['birth_date']}, joined={row['joined']}, left={row['left']}, status={row['status']}")

print("\nExpected: M0210 should have family_reduction=0.00")
print("But M0210 has family_reduction=10.00 in my output")
print("This means the family cap is being exceeded and M0210 is being reduced")
print("But the expected output shows M0210 with no family_reduction")
