#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')
from club_admin import *

members_raw = read_csv_file('acceptance/ds144/input/members.csv')
changes_raw = read_csv_file('acceptance/ds144/input/member_changes.csv')
today = parse_date('2026-11-17')

members, audit_entries, rejected_changes = process_members_changes(members_raw, changes_raw, today)

# Build changes_by_member
changes_by_member = defaultdict(list)
for change in changes_raw:
    mid = change.get('member_id', '')
    if mid and mid in members:
        cdate = parse_date(change.get('date', '')) or datetime.min.date()
        cid = change.get('change_id', '')
        if cid.isdigit():
            changes_by_member[mid].append((cdate, int(cid), cid, change))
        else:
            changes_by_member[mid].append((cdate, 0, cid, change))
for mid in changes_by_member:
    changes_by_member[mid].sort(key=lambda x: (x[0], x[1], x[2]))
    changes_by_member[mid] = [c[3] for c in changes_by_member[mid]]

# Check M0637's last_name at payment date 2026-02-28
payment_date = parse_date('2026-02-28')
m0637 = members.get('M0637', {})
print("M0637 member data:", m0637)
print("M0637 family_id:", m0637.get('family_id', ''))
print("M0637 last_name:", m0637.get('last_name', ''))
print("M0637 last_name at payment_date:", get_member_field_at(m0637, changes_by_member, 'last_name', payment_date))

# Check all F001 members
print("\nAll F001 members:")
for mid, member in members.items():
    fid = member.get('family_id', '')
    if fid == 'F001':
        lname = get_member_field_at(member, changes_by_member, 'last_name', payment_date)
        print(f"  {mid}: family_id={fid}, last_name={lname}")
