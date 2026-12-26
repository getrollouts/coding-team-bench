with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix: Don't reset credits to 0, keep remaining amount
old = '''        credits[mid] = 0

    # Build bank lines'''

new = '''        if remaining_credit > 0:
            credits[mid] = round2(remaining_credit)
        else:
            credits[mid] = 0

    # Build bank lines'''

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 6 applied successfully")
