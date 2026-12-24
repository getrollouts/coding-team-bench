import csv
from datetime import date

# Check M7092 from ds77
with open('acceptance/ds77/input/members.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['member_id'] == 'M7092':
            print(f"M7092: joined={row['joined']}, left={row['left']}, status={row['status']}, birth={row['birth_date']}")

# Check changes for M7092
with open('acceptance/ds77/input/member_changes.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['member_id'] == 'M7092':
            print(f"Change: date={row['date']}, field={row['field']}, new_value={row['new_value']}")

# Expected: M7092 should have class_h1=pensioner, class_h2=pensioner
# H1: status=pensioner on 2026-01-01 (before change on 2026-07-19)
# H2: status=pensioner on 2026-07-01 (before change on 2026-07-19)
# The change on 2026-07-19 changes status to student, but that's after H2 start
