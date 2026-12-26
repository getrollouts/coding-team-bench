with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix credits tracking: don't reset credits to 0, and accumulate new credits
old_credits = '''        credits[mid] = 0

    # Build bank lines'''

new_credits = '''        credits[mid] = 0

    # Track new credits from overpayments
    credit_allocations = defaultdict(float)
    for alloc in all_allocations:
        if alloc['item_kind'] == 'credit':
            credit_allocations[alloc['member_id']] += float(alloc['amount'])

    # Add new credits to credits dict
    for mid, cred in credit_allocations.items():
        if mid not in credits:
            credits[mid] = 0.0
        credits[mid] += cred

    # Build bank lines'''

content = content.replace(old_credits, new_credits)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 3 applied successfully")
