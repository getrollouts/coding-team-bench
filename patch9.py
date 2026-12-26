with open('club_admin.py', 'r') as f:
    content = f.read()

# Add debug print before process_bookkeeping
old = '''    # Bookkeeping
    journal, trial_balance, closing, _ = process_bookkeeping('''

new = '''    # Bookkeeping
    print(f"DEBUG: opening_balances_raw has {len(opening_balances_raw)} entries", file=sys.stderr)
    for row in opening_balances_raw:
        print(f"DEBUG:   {row}", file=sys.stderr)
    journal, trial_balance, closing, _ = process_bookkeeping('''

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 9 applied successfully")
