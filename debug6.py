import csv
from datetime import date, datetime
from collections import defaultdict

def parse_date(d):
    if not d:
        return None
    return datetime.strptime(d, '%Y-%m-%d').date()

# Read members
members = []
with open('acceptance/ds77/input/members.csv') as f:
    for row in csv.DictReader(f):
        members.append(row)

member_map = {m['member_id']: dict(m) for m in members}

# Read changes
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

# Apply changes
for change in all_changes:
    mid = change['member_id']
    field = change['field']
    new_value = change.get('new_value', '')
    if change['date'] <= '2026-11-29' and mid in member_map and field in member_map[mid]:
        member_map[mid][field] = new_value

# Now check initial_status
print(f"M7092 in member_map after changes: status={member_map['M7092']['status']}")

# But we need the ORIGINAL status for fee calculation
# Let me check what the original was
with open('acceptance/ds77/input/members.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M7092':
            print(f"M7092 ORIGINAL status from members.csv: {row['status']}")
            break

# The issue: in run.py, I use member_list = list(member_map.values())
# which has the UPDATED status, not the original
# I need to use the original status from members.csv

print(f"\nIn run.py, member_list comes from member_map which has updated status")
print(f"But for fee calculation, we need the original status before changes")
