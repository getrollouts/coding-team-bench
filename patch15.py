with open('club_admin.py', 'r') as f:
    content = f.read()

# Remove debug prints
content = content.replace('    import sys
    print(f"DEBUG inside process_bookkeeping: opening_balances_raw has {len(opening_balances_raw)} entries", file=sys.stderr)
    for row in opening_balances_raw:
        print(f"DEBUG inside: {row}", file=sys.stderr)
', '')
content = content.replace('        print(f"DEBUG: Adding opening balance entry_id={entry_id}, account={account}, amount={amount}", file=sys.stderr)
', '')
content = content.replace('    print(f"DEBUG: After opening balances, entry_id={entry_id}, journal_out has {len(journal_out)} entries", file=sys.stderr)
', '')
content = content.replace('    print(f"DEBUG: opening_balances_raw has {len(opening_balances_raw)} entries", file=sys.stderr)
    for row in opening_balances_raw:
        print(f"DEBUG:   {row}", file=sys.stderr)
', '')

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 15 applied successfully")
