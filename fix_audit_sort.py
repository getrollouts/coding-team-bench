with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix the sort key to be (date, change_id) instead of (change_id, date)
old = """    def change_sort_key(c):
        cid = c['change_id']
        try:
            return (0, int(cid), c['date'])
        except ValueError:
            return (1, cid, c['date'])"""

new = """    def change_sort_key(c):
        cid = c['change_id']
        try:
            return (c['date'], 0, int(cid))
        except ValueError:
            return (c['date'], 1, cid)"""

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fixed audit sort order")
