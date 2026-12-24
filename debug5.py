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

member_status_changes = defaultdict(list)
for c in all_changes:
    if c['field'] == 'status':
        member_status_changes[c['member_id']].append(c)

print(f"M7092 status changes: {member_status_changes['M7092']}")

# M7092: initial_status = pensioner, change on 2026-07-19
# H2 first day = 2026-07-01
# 2026-07-19 > 2026-07-01, so change should NOT apply for H2

h2_start = date(2026, 7, 1)
result = get_status_on_date('pensioner', member_status_changes['M7092'], h2_start, '2026-11-29')
print(f"M7092 H2 status: {result} (expected: pensioner)")

# Now let me check what happens with the actual member data
# The initial status from members.csv for M7092
with open('acceptance/ds77/input/members.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M7092':
            print(f"M7092 original status: {row['status']}")
            break

# After applying changes, M7092's status in member_map is student
# But the initial_status for fee calculation should be the original status
print(f"\nUsing initial_status=pensioner, result={get_status_on_date('pensioner', member_status_changes['M7092'], h2_start, '2026-11-29')}")
print(f"Using initial_status=student, result={get_status_on_date('student', member_status_changes['M7092'], h2_start, '2026-11-29')}")
