import csv
from datetime import date

# Check M1251 from ds77
with open('acceptance/ds77/input/members.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['member_id'] == 'M1251':
            print(f"M1251: joined={row['joined']}, left={row['left']}, status={row['status']}, birth={row['birth_date']}")

# M1251 joined 2026-05-09, so they are a member from 2026-05-09 onwards
# H1 is 2026-01-01 to 2026-06-30
# M1251 is a member on 2026-05-09 to 2026-06-30, so they owe H1
# The fee for H1 should be based on the first day they're a member in H1: 2026-05-09
# On 2026-05-09, they are youth (born 2009-06-27, so 2009+18=2027-06-27, and 2026-05-09 < 2027-06-27)
# So class_h1 = youth, fee_h1 = 30.00

# The issue is my code checks is_member_on_date on h1_start (2026-01-01)
# M1251 joined 2026-05-09, so is_member_on_date(2026-01-01) = False
# But they ARE a member on some day of H1

print("\nM1251 is a member from 2026-05-09 onwards")
print("They are a member on at least one day of H1 (2026-05-09 to 2026-06-30)")
print("So they should owe H1")
