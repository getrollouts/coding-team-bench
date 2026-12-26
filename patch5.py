with open('club_admin.py', 'r') as f:
    content = f.read()

# Remove the misplaced credit tracking code
old_code = '''        credits[mid] = 0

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

new_code = '''        credits[mid] = 0

    # Build bank lines'''

content = content.replace(old_code, new_code)

# Add credit tracking after the bank lines processing loop
# Find the end of the bank lines loop and add credit tracking there
old_end = '''        else:
            unmatched_list.append({
                'booking_id': line['booking_id'], 'date': line['date'],
                'amount': fmt(amount), 'sender': line['sender'],
                'reference': line['reference'], 'reason': 'no_match'
            })

    return all_allocations, unmatched_list, credits, returned_members'''

new_end = '''        else:
            unmatched_list.append({
                'booking_id': line['booking_id'], 'date': line['date'],
                'amount': fmt(amount), 'sender': line['sender'],
                'reference': line['reference'], 'reason': 'no_match'
            })

    # Track new credits from overpayments (after all bank lines processed)
    credit_allocations = defaultdict(float)
    for alloc in all_allocations:
        if alloc['item_kind'] == 'credit':
            credit_allocations[alloc['member_id']] += float(alloc['amount'])

    # Add new credits to credits dict
    for mid, cred in credit_allocations.items():
        if mid not in credits:
            credits[mid] = 0.0
        credits[mid] += cred

    return all_allocations, unmatched_list, credits, returned_members'''

content = content.replace(old_end, new_end)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 5 applied successfully")
