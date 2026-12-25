# Read the current file
with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix: exclude reminder_fee from items list since it's added separately
old_code = '''        items = [i for i in open_items if i['member_id'] == mid and i['amount_open'] > 0]
        items.sort(key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
        lines = [
            '{} {}'.format(first_name, last_name),
            street,
            '{} {}'.format(zip_code, city),
            '',
            'Reminder {} for the membership fee {}'.format(level, year),
            '',
            'Dear {} {},'.format(first_name, last_name),
            '',
            'according to our records the following amounts are still open:'
        ]
        for item in items:
            lines.append('  {} {} {}'.format(item['year'], item['kind'], fmt(item['amount_open'])))
        if fee > 0:
            lines.append('  {} reminder_fee {}'.format(year, fmt(fee)))'''

new_code = '''        # Filter out reminder_fee items since they're added separately
        items = [i for i in open_items if i['member_id'] == mid and i['amount_open'] > 0 and i['kind'] != 'reminder_fee']
        items.sort(key=lambda x: (x['year'], item_kind_order(x['kind']), x['date']))
        lines = [
            '{} {}'.format(first_name, last_name),
            street,
            '{} {}'.format(zip_code, city),
            '',
            'Reminder {} for the membership fee {}'.format(level, year),
            '',
            'Dear {} {},'.format(first_name, last_name),
            '',
            'according to our records the following amounts are still open:'
        ]
        for item in items:
            lines.append('  {} {} {}'.format(item['year'], item['kind'], fmt(item['amount_open'])))
        if fee > 0:
            lines.append('  {} reminder_fee {}'.format(year, fmt(fee)))'''

content = content.replace(old_code, new_code)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fix_letter applied successfully")
