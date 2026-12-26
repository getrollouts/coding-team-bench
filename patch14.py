with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix: properly parse joined date
old = '''            # Use join date if member joined after year start
            fee_date = f"{year}-01-01"
            if mid in members:
                joined = members[mid].get('joined', '')
                if joined:
                    joined_date = parse_date(joined)
                    if joined_date and joined_date > datetime(year, 1, 1).date():
                        fee_date = joined.strftime('%Y-%m-%d')'''

new = '''            # Use join date if member joined after year start
            fee_date = f"{year}-01-01"
            if mid in members:
                joined_str = members[mid].get('joined', '')
                if joined_str:
                    joined_date = parse_date(joined_str)
                    if joined_date and joined_date > datetime(year, 1, 1).date():
                        fee_date = joined_date.strftime('%Y-%m-%d')'''

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 14 applied successfully")
