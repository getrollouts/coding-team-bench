import csv
from datetime import date, datetime
from collections import defaultdict

def parse_date(d):
    if not d:
        return None
    return datetime.strptime(d, '%Y-%m-%d').date()

def get_status_on_date(initial_status, member_changes, target_date, today_str):
    status = initial_status
    for c in member_changes:
        cdate = parse_date(c['date'])
        if cdate is None:
            continue
        if c['date'] > today_str:
            continue
        if cdate <= target_date:
            status = c['new_value']
            print(f"    Applied change: date={c['date']} target={target_date} new_status={status}")
    return status

# Read all changes
all_changes = []
with open('acceptance/ds77/input/member_changes.csv') as f:
    for row in csv.DictReader(f):
        all_changes.append(row)

def change_sort_key(c):
    d = c.get('date', '')
    cid = c.get('change_id', '')
    try:
        cid_num = int(cid)
    except (ValueError, TypeError):
        cid_num = cid
    return (d, cid_num if isinstance(cid_num, int) else (0, cid))

all_changes.sort(key=change_sort_key)

member_changes = defaultdict(list)
for c in all_changes:
    member_changes[c['member_id']].append(c)

print(f"M7092 changes: {member_changes['M7092']}")
print(f"M8679 changes: {member_changes['M8679']}")

print("\nM7092 H2 status calculation:")
status = get_status_on_date('pensioner', member_changes['M7092'], date(2026, 7, 1), '2026-11-29')
print(f"Result: {status}")

print("\nM8679 H2 status calculation:")
status = get_status_on_date('regular', member_changes['M8679'], date(2026, 7, 1), '2026-11-29')
print(f"Result: {status}")
