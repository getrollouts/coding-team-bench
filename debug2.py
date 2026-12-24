import csv
from datetime import date

# Check M7092
with open('acceptance/ds77/input/members.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['member_id'] == 'M7092':
            print(f"M7092: status={row['status']}, birth={row['birth_date']}")

with open('acceptance/ds77/input/member_changes.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['member_id'] == 'M7092':
            print(f"Change: date={row['date']}, field={row['field']}, new_value={row['new_value']}")

# M7092: status=pensioner, birth=1962-01-24
# Change: 2026-07-19 status=student
# On 2026-07-01 (first day of H2), status should be pensioner (change happens on 2026-07-19)
# So class_h2 should be pensioner (pensioner status on 2026-07-01)
# On 2026-01-01 (first day of H1), status is pensioner -> class_h1 = pensioner

# Check M8679
with open('acceptance/ds77/input/members.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['member_id'] == 'M8679':
            print(f"M8679: status={row['status']}, birth={row['birth_date']}")

with open('acceptance/ds77/input/member_changes.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['member_id'] == 'M8679':
            print(f"Change: date={row['date']}, field={row['field']}, new_value={row['new_value']}")

# M8679: status=regular, birth=1958-02-18
# Change: 2026-10-07 status=student
# On 2026-01-01: status=regular, age=67 -> pensioner (age >= 65)
# On 2026-07-01: status=regular, age=68 -> pensioner
# So class_h1=pensioner, class_h2=pensioner
