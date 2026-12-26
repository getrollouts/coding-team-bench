with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix: Define remaining_credit at the start of each iteration
old = '''    for mid in sorted(prev_credits.keys()):
        credit_amount = prev_credits[mid]
        if credit_amount > 0 and mid in open_items:
            items_sorted = sort_items_by_r30(open_items[mid])
            remaining_credit = credit_amount
            for item in items_sorted:'''

new = '''    for mid in sorted(prev_credits.keys()):
        credit_amount = prev_credits[mid]
        remaining_credit = credit_amount
        if credit_amount > 0 and mid in open_items:
            items_sorted = sort_items_by_r30(open_items[mid])
            for item in items_sorted:'''

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 8 applied successfully")
