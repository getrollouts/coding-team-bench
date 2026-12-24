import csv, json
from datetime import date, datetime

with open('acceptance/ds77/input/config.json') as f:
    config = json.load(f)

print(f"year={config['year']}, today={config['today']}")

# Check M7092
with open('acceptance/ds77/input/members.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M7092':
            print(f"M7092 original: {row}")

with open('acceptance/ds77/input/member_changes.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M7092':
            print(f"M7092 change: {row}")

with open('acceptance/ds77/expected/members_current.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M7092':
            print(f"M7092 expected current: {row}")

with open('acceptance/ds77/expected/fees.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M7092':
            print(f"M7092 expected fee: {row}")

with open('acceptance/ds77/expected/audit.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M7092':
            print(f"M7092 expected audit: {row}")

# Check M8679
print("\n--- M8679 ---")
with open('acceptance/ds77/input/members.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M8679':
            print(f"M8679 original: {row}")

with open('acceptance/ds77/input/member_changes.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M8679':
            print(f"M8679 change: {row}")

with open('acceptance/ds77/expected/members_current.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M8679':
            print(f"M8679 expected current: {row}")

with open('acceptance/ds77/expected/fees.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M8679':
            print(f"M8679 expected fee: {row}")
