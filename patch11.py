with open('club_admin.py', 'r') as f:
    content = f.read()

# Add debug inside opening balances loop
old = '''    # 1. Opening balances from opening_balances.csv
    import sys
    print(f"DEBUG inside process_bookkeeping: opening_balances_raw has {len(opening_balances_raw)} entries", file=sys.stderr)
    for row in opening_balances_raw:
        print(f"DEBUG inside: {row}", file=sys.stderr)
        account = row['account']
        amount = float(row['balance'])
        if amount > 0:
            entry_id += 1
            journal_out.append({'entry_id': str(entry_id), 'date': f"{year}-01-01",
                                'debit': account, 'credit': '9100',
                                'amount': fmt(amount), 'text': 'Opening balance'})
        elif amount < 0:
            entry_id += 1
            journal_out.append({'entry_id': str(entry_id), 'date': f"{year}-01-01",
                                'debit': '9100', 'credit': account,
                                'amount': fmt(abs(amount)), 'text': 'Opening balance'})'''

new = '''    # 1. Opening balances from opening_balances.csv
    import sys
    print(f"DEBUG inside process_bookkeeping: opening_balances_raw has {len(opening_balances_raw)} entries", file=sys.stderr)
    for row in opening_balances_raw:
        print(f"DEBUG inside: {row}", file=sys.stderr)
        account = row['account']
        amount = float(row['balance'])
        if amount > 0:
            entry_id += 1
            print(f"DEBUG: Adding opening balance entry_id={entry_id}, account={account}, amount={amount}", file=sys.stderr)
            journal_out.append({'entry_id': str(entry_id), 'date': f"{year}-01-01",
                                'debit': account, 'credit': '9100',
                                'amount': fmt(amount), 'text': 'Opening balance'})
        elif amount < 0:
            entry_id += 1
            print(f"DEBUG: Adding opening balance entry_id={entry_id}, account={account}, amount={amount}", file=sys.stderr)
            journal_out.append({'entry_id': str(entry_id), 'date': f"{year}-01-01",
                                'debit': '9100', 'credit': account,
                                'amount': fmt(abs(amount)), 'text': 'Opening balance'})
    print(f"DEBUG: After opening balances, entry_id={entry_id}, journal_out has {len(journal_out)} entries", file=sys.stderr)'''

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 11 applied successfully")
