import re

# Read the original file
with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix 1: Replace find_name_match to only use reference
old_find_name_match = '''def find_name_match(norm_ref, norm_sender, members, oi_by_member):
    """R-43 Name matching.
    The normalised reference or normalised sender contains:
    - A word that equals the normalised 'first_name last_name' of a member
      (or last_name first_name) - exact match
    - Two words that are Levenshtein distance <= 2 from the normalised
      'first_name last_name' - only on original name order
    If several member ids are found, return None (R-45 is used).
    """
    norm_ref_words = norm_ref.split() if norm_ref else []
    norm_sender_words = norm_sender.split() if norm_sender else []
    all_words = norm_ref_words + norm_sender_words'''

new_find_name_match = '''def find_name_match(norm_ref, norm_sender, members, oi_by_member, original_members=None):
    """R-43 Name matching.
    Only use the reference for matching, not the sender.
    The normalised reference contains:
    - A word that equals the normalised 'first_name last_name' of a member
      (or last_name first_name) - exact match
    - Two words that are Levenshtein distance <= 2 from the normalised
      'first_name last_name' - only on original name order
    If several member ids are found, return None (R-45 is used).
    """
    norm_ref_words = norm_ref.split() if norm_ref else []
    # Only use reference words, not sender
    all_words = norm_ref_words'''

content = content.replace(old_find_name_match, new_find_name_match)

# Fix 2: Replace the process_matching function's find_name_match call for R-43
# The R-43 call currently passes norm_ref, norm_sender. We need it to only use norm_ref.
# Also need to add check that sender is not the member's own name

old_r43_call = '''        name_match = find_name_match(norm_ref, norm_sender, members, oi_by_member)
        if name_match:
            mid = name_match
            remaining = bl['amount']
            for item in oi_by_member[mid]:
                if remaining <= 0:
                    break
                if item['amount_open'] <= 0:
                    continue
                pay = min(item['amount_open'], remaining)
                allocs.append({
                    'booking_id': bl['booking_id'], 'date': bl['date'],
                    'member_id': mid, 'rule': 'R-43',
                    'item_year': str(item['year']), 'item_kind': item['kind'],
                    'amount': pay
                })
                item['amount_open'] = round2(item['amount_open'] - pay)
                remaining = round2(remaining - pay)
            if remaining > 0:
                new_credits[mid] = round2(new_credits[mid] + remaining)
                allocs.append({
                    'booking_id': bl['booking_id'], 'date': bl['date'],
                    'member_id': mid, 'rule': 'R-43',
                    'item_year': str(year), 'item_kind': 'credit',
                    'amount': remaining
                })
            continue'''

new_r43_call = '''        name_match = find_name_match(norm_ref, norm_sender, members, oi_by_member)
        if name_match:
            # R-43: Verify sender is not the member's own name (self-payment without reference)
            mid_match = name_match
            m_match = members.get(mid_match, {})
            norm_sender_check = norm_sender
            norm_member_name = normalize_text(m_match.get('first_name', '') + ' ' + m_match.get('last_name', ''))
            # If sender equals member's name exactly and reference is empty or just the name,
            # it's a self-payment and should not match via R-43
            if norm_sender_check == norm_member_name and norm_ref == '':
                pass  # fall through to unmatched
            else:
                mid = name_match
                remaining = bl['amount']
                for item in oi_by_member[mid]:
                    if remaining <= 0:
                        break
                    if item['amount_open'] <= 0:
                        continue
                    pay = min(item['amount_open'], remaining)
                    allocs.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'member_id': mid, 'rule': 'R-43',
                        'item_year': str(item['year']), 'item_kind': item['kind'],
                        'amount': pay
                    })
                    item['amount_open'] = round2(item['amount_open'] - pay)
                    remaining = round2(remaining - pay)
                if remaining > 0:
                    new_credits[mid] = round2(new_credits[mid] + remaining)
                    allocs.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'member_id': mid, 'rule': 'R-43',
                        'item_year': str(year), 'item_kind': 'credit',
                        'amount': remaining
                    })
                continue'''

content = content.replace(old_r43_call, new_r43_call)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fix applied successfully")
