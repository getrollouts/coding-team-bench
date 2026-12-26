with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix: Keep original credit if member has no open items
old = '''    for mid in sorted(prev_credits.keys()):
        credit_amount = prev_credits[mid]
        if credit_amount > 0 and mid in open_items:
            items_sorted = sort_items_by_r30(open_items[mid])
            remaining_credit = credit_amount
            for item in items_sorted:
                if remaining_credit <= 0:
                    break
                if item['amount_open'] <= 0:
                    continue
                pay = min(remaining_credit, item['amount_open'])
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining_credit = round2(remaining_credit - pay)
                all_allocations.append({
                    'booking_id': '', 'date': f'{year}-01-01',
                    'member_id': mid, 'rule': 'R-47',
                    'item_year': str(item['year']), 'item_kind': item['kind'],
                    'amount': fmt(pay)
                })

        if remaining_credit > 0:
            credits[mid] = round2(remaining_credit)
        else:
            credits[mid] = 0'''

new = '''    for mid in sorted(prev_credits.keys()):
        credit_amount = prev_credits[mid]
        if credit_amount > 0 and mid in open_items:
            items_sorted = sort_items_by_r30(open_items[mid])
            remaining_credit = credit_amount
            for item in items_sorted:
                if remaining_credit <= 0:
                    break
                if item['amount_open'] <= 0:
                    continue
                pay = min(remaining_credit, item['amount_open'])
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining_credit = round2(remaining_credit - pay)
                all_allocations.append({
                    'booking_id': '', 'date': f'{year}-01-01',
                    'member_id': mid, 'rule': 'R-47',
                    'item_year': str(item['year']), 'item_kind': item['kind'],
                    'amount': fmt(pay)
                })
            credits[mid] = round2(remaining_credit)
        # If no open items or credit_amount <= 0, keep original value (already set above)'''

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 7 applied successfully")
