#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')
from club_admin import *

# Read all inputs
config = read_json_file('acceptance/ds144/input/config.json')
year = config['year']
today = parse_date(config['today'])

members_raw = read_csv_file('acceptance/ds144/input/members.csv')
credits_prev_raw = read_csv_file('acceptance/ds144/input/credits_prev.csv')
open_items_prev_raw = read_csv_file('acceptance/ds144/input/open_items_prev.csv')
member_changes_raw = read_csv_file('acceptance/ds144/input/member_changes.csv')
fees_raw = read_csv_file('acceptance/ds144/input/fees.csv') if os.path.exists('acceptance/ds144/input/fees.csv') else []
bank_csv_files = sorted([f for f in os.listdir('acceptance/ds144/input') if f.startswith('bank_') and f.endswith('.csv')])
camt_files = sorted([f for f in os.listdir('acceptance/ds144/input') if f.endswith('.xml')])

# Process members
members, audit_entries, rejected_changes = process_members_changes(members_raw, member_changes_raw, today)

# Build changes_by_member
changes_by_member = defaultdict(list)
for change in member_changes_raw:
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

# Compute fees
fees_data, individual_fees = compute_fees(members, config, year, [], changes_by_member)

# Create open items
open_items = defaultdict(list)
for row in open_items_prev_raw:
    mid = row['member_id']
    item_year = int(row['year'])
    open_items[mid].append({
        'member_id': mid, 'year': item_year, 'kind': row['kind'],
        'date': f"{item_year}-01-01",
        'amount_original': float(row['amount']),
        'amount_open': float(row['amount'])
    })

for row in fees_data:
    mid = row['member_id']
    fee_val = float(row['fee'])
    if fee_val > 0:
        member = members.get(mid, {})
        joined = parse_date(member.get('joined', ''))
        fee_date = f"{year}-01-01"
        if joined and joined > datetime(year, 1, 1).date():
            fee_date = joined.strftime('%Y-%m-%d')
        open_items[mid].append({
            'member_id': mid, 'year': year, 'kind': 'fee',
            'date': fee_date,
            'amount_original': fee_val,
            'amount_open': fee_val
        })

# Check if M2199 is in open_items
print("M2199 in open_items:", 'M2199' in open_items)
print("open_items keys:", list(open_items.keys())[:10])

# Process payments
all_allocations, unmatched_list, credits, returned_members = process_payments(
    members, open_items, credits_prev_raw, config, 'acceptance/ds144/input', today, year,
    bank_csv_files, camt_files, changes_by_member
)

print("Final credits:", dict(credits))
print("M2199 credit:", credits.get('M2199', 'NOT FOUND'))
