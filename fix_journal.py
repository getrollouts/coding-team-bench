# Read the current file
with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix 1: Add guest event items to event_items
old_guest_code = '''                    else:
                        income_guests += price
            event_participants.append({'''

new_guest_code = '''                    else:
                        income_guests += price
                        # Guest event fee: add to event_items for journal entry
                        event_items.append({
                            'member_id': '', 'year': year, 'kind': 'event',
                            'date': event_date, 'amount': price,
                            'amount_open': price, 'event_id': eid,
                            'guest_name': guest_name, 'reg_id': rid
                        })
            event_participants.append({'''

content = content.replace(old_guest_code, new_guest_code)

# Fix 2: Add group 11 entries for guest event fees in process_bookkeeping
old_event_journal = '''    for item in event_items:
        if item['kind'] == 'event':
            add_entry(item['date'], 4, 'Event {} {}'.format(item.get('event_id', ''), item['member_id']),
                     '1100', '3200', item['amount'])'''

new_event_journal = '''    for item in event_items:
        if item['kind'] == 'event':
            if item.get('guest_name') and not item.get('member_id'):
                # Guest event fee: group 11
                add_entry(item['date'], 11, 'Event {} guest {}'.format(item.get('event_id', ''), item.get('reg_id', '')),
                         '1000', '3200', item['amount'])
            else:
                # Member event fee: group 4
                add_entry(item['date'], 4, 'Event {} {}'.format(item.get('event_id', ''), item['member_id']),
                         '1100', '3200', item['amount'])'''

content = content.replace(old_event_journal, new_event_journal)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fix_journal applied successfully")
