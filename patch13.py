with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix fee entry date to use join date if member joined after year start
old = '''    # 2. Fee items for current year only
    for row in fees_data:
        mid = row['member_id']
        fee_val = float(row['fee'])
        if fee_val > 0:
            entry_id += 1
            journal_out.append({'entry_id': str(entry_id), 'date': f"{year}-01-01",
                                'debit': '1100', 'credit': '3000',
                                'amount': fmt(fee_val),
                                'text': f'Fee {year} {mid}'})'''

new = '''    # 2. Fee items for current year only
    for row in fees_data:
        mid = row['member_id']
        fee_val = float(row['fee'])
        if fee_val > 0:
            entry_id += 1
            # Use join date if member joined after year start
            fee_date = f"{year}-01-01"
            if mid in members:
                joined = members[mid].get('joined', '')
                if joined:
                    joined_date = parse_date(joined)
                    if joined_date and joined_date > datetime(year, 1, 1).date():
                        fee_date = joined.strftime('%Y-%m-%d')
            journal_out.append({'entry_id': str(entry_id), 'date': fee_date,
                                'debit': '1100', 'credit': '3000',
                                'amount': fmt(fee_val),
                                'text': f'Fee {year} {mid}'})'''

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 13 applied successfully")
