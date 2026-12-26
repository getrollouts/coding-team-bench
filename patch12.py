with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix journal_sort_key to use integer comparison for entry_id
old = '''    def journal_sort_key(j):
        d = parse_date(j['date']) or datetime.min.date()
        return (d, j['entry_id'])'''

new = '''    def journal_sort_key(j):
        d = parse_date(j['date']) or datetime.min.date()
        return (d, int(j['entry_id']))'''

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 12 applied successfully")
