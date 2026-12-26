#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')
from club_admin import *

# Simulate the full flow
input_dir = 'acceptance/ds144/input'
config = read_json_file(os.path.join(input_dir, 'config.json'))
year = config['year']
today = parse_date(config['today'])

members_raw = read_csv_file(os.path.join(input_dir, 'members.csv'))
member_changes_raw = read_csv_file(os.path.join(input_dir, 'member_changes.csv'))
credits_prev_raw = read_csv_file(os.path.join(input_dir, 'credits_prev.csv'))
open_items_prev_raw = read_csv_file(os.path.join(input_dir, 'open_items_prev.csv'))
opening_balances_raw = read_csv_file(os.path.join(input_dir, 'opening_balances.csv'))
expenses_raw = read_csv_file(os.path.join(input_dir, 'expenses.csv'))
discounts_raw = read_csv_file(os.path.join(input_dir, 'discounts.csv')) if os.path.exists(os.path.join(input_dir, 'discounts.csv')) else []
bank_csv_files = sorted([f for f in os.listdir(input_dir) if f.startswith('bank_') and f.endswith('.csv')])
camt_files = sorted([f for f in os.listdir(input_dir) if f.endswith('.xml')])

print("opening_balances_raw:", opening_balances_raw)
print("opening_balances_raw length:", len(opening_balances_raw))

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
fees_data, individual_fees = compute_fees(members, config, year, discounts_raw, changes_by_member)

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

# Process payments
all_allocations, unmatched_list, credits, returned_members = process_payments(
    members, open_items, credits_prev_raw, config, input_dir, today, year,
    bank_csv_files, camt_files, changes_by_member
)

# Process events
events_raw = read_csv_file(os.path.join(input_dir, 'events.csv'))
registrations_raw = read_csv_file(os.path.join(input_dir, 'registrations.csv'))
event_participants, events_summary = process_events(members, events_raw, registrations_raw, config, year, today)

event_income_total = 0.0
for ep in event_participants:
    if ep['status'] not in ('place', 'cancelled_late'):
        continue
    if not ep.get('member_id') or ep['member_id'] not in members:
        if ep.get('guest_name'):
            event_income_total += float(ep['fee'])
        continue
    member = members[ep['member_id']]
    joined = parse_date(member.get('joined', ''))
    left = parse_date(member.get('left', ''))
    event_date = None
    for evt in events_raw:
        if evt['event_id'] == ep['event_id']:
            event_date = parse_date(evt['date'])
            break
    if event_date and joined and joined > event_date:
        continue
    if left and parse_date(left) and parse_date(left) < event_date:
        continue
    ep['fee'] = fmt(float(config['fees'].get('youth', 60) if get_age(parse_date(member.get('birth_date', '')), event_date) < 18 else config['fees'].get('adult', 120)))
    ep['fee'] = fmt(float(config['fees'].get('youth', 60) if get_age(parse_date(member.get('birth_date', '')), event_date) < 18 else config['fees'].get('adult', 120)))
    event_income_total += float(ep['fee'])

print("event_income_total:", event_income_total)

# Process bookkeeping
journal, trial_balance, closing, _ = process_bookkeeping(
    members, fees_data, open_items, all_allocations, unmatched_list,
    expenses_raw, opening_balances_raw, config, year, today,
    event_income_total
)

print("Journal entries 1-5:")
for j in journal[:5]:
    print(f"  {j}")

print("Journal entries with 'Opening':")
for j in journal:
    if 'Opening' in j.get('text', ''):
        print(f"  {j}")
