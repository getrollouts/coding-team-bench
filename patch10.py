with open('club_admin.py', 'r') as f:
    content = f.read()

# Add debug inside process_bookkeeping
old = '''def process_bookkeeping(members, fees_data, open_items, all_allocations, unmatched, expenses_raw,
                        opening_balances_raw, config, year, today, event_income_val):
    journal_out = []
    entry_id = 0

    # 1. Opening balances from opening_balances.csv
    for row in opening_balances_raw:'''

new = '''def process_bookkeeping(members, fees_data, open_items, all_allocations, unmatched, expenses_raw,
                        opening_balances_raw, config, year, today, event_income_val):
    journal_out = []
    entry_id = 0

    # 1. Opening balances from opening_balances.csv
    import sys
    print(f"DEBUG inside process_bookkeeping: opening_balances_raw has {len(opening_balances_raw)} entries", file=sys.stderr)
    for row in opening_balances_raw:
        print(f"DEBUG inside: {row}", file=sys.stderr)'''

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 10 applied successfully")
