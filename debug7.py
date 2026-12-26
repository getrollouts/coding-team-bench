#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')
from club_admin import *

input_dir = 'acceptance/ds144/input'
config = read_json_file(os.path.join(input_dir, 'config.json'))
year = config['year']
today = parse_date(config['today'])

opening_balances_raw = read_csv_file(os.path.join(input_dir, 'opening_balances.csv'))
print("opening_balances_raw:", opening_balances_raw)

# Create dummy fees_data
fees_data = [{'member_id': 'M0038', 'fee': '80.00'}, {'member_id': 'M0728', 'fee': '120.00'}]

# Create dummy open_items
open_items = defaultdict(list)

# Create dummy allocations
all_allocations = []

# Create dummy unmatched
unmatched = []

# Create dummy expenses
expenses_raw = []

# Process bookkeeping
journal, trial_balance, closing, _ = process_bookkeeping(
    {}, fees_data, open_items, all_allocations, unmatched,
    expenses_raw, opening_balances_raw, config, year, today, 0.0
)

print("Journal entries:")
for j in journal:
    print(f"  entry_id={j['entry_id']}, debit={j['debit']}, credit={j['credit']}, amount={j['amount']}, text={j['text']}")
