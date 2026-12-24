with open('club_admin.py', 'r') as f:
    content = f.read()

# Add h1_end and h2_end definitions
old = """    h1_start = date(year, 1, 1)
    h2_start = date(year, 7, 1)"""

new = """    h1_start = date(year, 1, 1)
    h1_end = date(year, 6, 30)
    h2_start = date(year, 7, 1)
    h2_end = date(year, 12, 31)"""

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fixed")
