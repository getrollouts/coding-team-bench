with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix family allocation: add credit for remaining amount
old_family = '''            if isinstance(mid_or_list, list):
                for mid in sorted(mid_or_list):
                    amount = alloc_payment_to_items(amount, line, mid, rule_label, open_items, all_allocations)
                    if amount <= 0:
                        break
            else:
                alloc_payment_to_items(amount, line, mid_or_list, rule_label, open_items, all_allocations)'''

new_family = '''            if isinstance(mid_or_list, list):
                for mid in sorted(mid_or_list):
                    amount = alloc_payment_to_items(amount, line, mid, rule_label, open_items, all_allocations)
                    if amount <= 0:
                        break
                # If remaining amount after family payment, create credit for lowest member
                if amount > 0:
                    lowest_mid = sorted(mid_or_list)[0]
                    all_allocations.append({
                        'booking_id': line['booking_id'], 'date': line['date'],
                        'member_id': lowest_mid, 'rule': rule_label,
                        'item_year': str(year), 'item_kind': 'credit',
                        'amount': fmt(amount)
                    })
            else:
                amount = alloc_payment_to_items(amount, line, mid_or_list, rule_label, open_items, all_allocations)
                # If remaining amount after single-member payment, create credit
                if amount > 0:
                    all_allocations.append({
                        'booking_id': line['booking_id'], 'date': line['date'],
                        'member_id': mid_or_list, 'rule': rule_label,
                        'item_year': str(year), 'item_kind': 'credit',
                        'amount': fmt(amount)
                    })'''

content = content.replace(old_family, new_family)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 2 applied successfully")
