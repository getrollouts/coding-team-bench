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

# Check B1006 matching - it should match F004 (Hans Brunner's family)
# B1006: 190.00, "Familie Brunner Beitrag 2026", sender "Hans Brunner"
line = {'booking_id': 'B1006', 'date': '2026-08-20', 'amount': 190.0, 'sender': 'Hans Brunner', 'sender_iban': 'CH7240692864947898742', 'reference': 'Familie Brunner Beitrag 2026'}

# Create some open items for testing
open_items = {}
for mid in ['M0038', 'M0216', 'M0579', 'M0637', 'M1409', 'M1455', 'M1657']:
    open_items[mid] = []

# Check what families match "Brunner"
family_keywords = ['familie', 'family', 'fam']
for kw in family_keywords:
    import re
    pattern = re.compile(r'\b' + kw + r'\s+(\w+)', re.IGNORECASE)
    for text in [line['reference'], line['sender']]:
        m = pattern.search(text)
        if m:
            last_name = m.group(1)
            last_norm = normalize_name(last_name)
            print(f"Found keyword '{kw}' with last_name '{last_name}', normalized: '{last_norm}'")
            from collections import defaultdict
            family_groups = defaultdict(list)
            for mid2, member in members.items():
                mlast = get_member_field_at(member, changes_by_member, 'last_name', parse_date('2026-08-20'))
                fid = member.get('family_id', '')
                if fid and mlast and normalize_name(mlast) == last_norm:
                    family_groups[fid].append(mid2)
            print(f"  Family groups: {dict(family_groups)}")
