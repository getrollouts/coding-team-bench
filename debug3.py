import csv
from datetime import date, datetime

def parse_date(d):
    if not d:
        return None
    return datetime.strptime(d, '%Y-%m-%d').date()

# M7092 changes
with open('acceptance/ds77/input/member_changes.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M7092':
            print(f"Change: {row}")
            cdate = parse_date(row['date'])
            print(f"  cdate = {cdate}")
            h2_start = date(2026, 7, 1)
            print(f"  h2_start = {h2_start}")
            print(f"  cdate <= h2_start: {cdate <= h2_start}")
            print(f"  Change date string: {row['date']}")
            print(f"  today_str: 2026-11-29")
            print(f"  cdate <= 2026-11-29: {cdate <= datetime.strptime('2026-11-29', '%Y-%m-%d').date()}")

# What about M8679?
print("\n--- M8679 ---")
with open('acceptance/ds77/input/member_changes.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M8679':
            print(f"Change: {row}")
            cdate = parse_date(row['date'])
            print(f"  cdate = {cdate}")
            h2_start = date(2026, 7, 1)
            print(f"  h2_start = {h2_start}")
            print(f"  cdate <= h2_start: {cdate <= h2_start}")
