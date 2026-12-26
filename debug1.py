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

# Check B1001 matching
line = {'booking_id': 'B1001', 'date': '2026-02-28', 'amount': 210.0, 'sender': 'Hans Moser', 'sender_iban': '', 'reference': 'Familie Brunner Beitrag 2026'}
result = match_payment(line, members, {}, changes_by_member, parse_date('2026-02-28'), 2026, 210.0)
print('B1001 match result:', result)
