# Read the current file
with open('club_admin.py', 'r') as f:
    content = f.read()

# The issue is that guest event items are being added to open_items in batch_run.
# Guest event fees are paid in cash at the event, so they should NOT create open items.
# Let's filter them out before adding to open_items.

old_oi_add = '''    for ei in event_items:
        open_items.append(ei)'''

new_oi_add = '''    for ei in event_items:
        # Only add member event items to open_items (guest fees are paid in cash)
        if ei.get('member_id'):
            open_items.append(ei)'''

content = content.replace(old_oi_add, new_oi_add)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fix_guest_oi applied successfully")
