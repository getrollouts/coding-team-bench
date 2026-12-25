# Read the current file
with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix: last_mid should be the last member in member_ids_in_ref, not just those in oi_by_member
old_r45 = '''            if remaining > 0:
                last_mid = None
                for mid in member_ids_in_ref:
                    if mid in oi_by_member:
                        last_mid = mid
                # DEBUG
                import sys
                print(f"DEBUG R-45: bid={bl['booking_id']}, member_ids={member_ids_in_ref}, remaining={remaining}", file=sys.stderr)
                print(f"DEBUG R-45: oi_by_member keys: {list(oi_by_member.keys())[:10]}...", file=sys.stderr)
                for mid in member_ids_in_ref:
                    print(f"DEBUG R-45: checking {mid} in oi_by_member: {mid in oi_by_member}", file=sys.stderr)
                if last_mid:
                    new_credits[last_mid] = round2(new_credits[last_mid] + remaining)
                    allocs.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'member_id': last_mid, 'rule': 'R-45',
                        'item_year': str(year), 'item_kind': 'credit',
                        'amount': remaining
                    })
                else:
                    unmatched.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'amount': remaining, 'sender': sender,
                        'reference': ref, 'reason': 'no_match'
                    })'''

new_r45 = '''            if remaining > 0:
                # Use the last member ID from the reference for credit
                # (not just those with open items)
                last_mid = None
                for mid in member_ids_in_ref:
                    last_mid = mid
                if last_mid:
                    new_credits[last_mid] = round2(new_credits[last_mid] + remaining)
                    allocs.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'member_id': last_mid, 'rule': 'R-45',
                        'item_year': str(year), 'item_kind': 'credit',
                        'amount': remaining
                    })
                else:
                    unmatched.append({
                        'booking_id': bl['booking_id'], 'date': bl['date'],
                        'amount': remaining, 'sender': sender,
                        'reference': ref, 'reason': 'no_match'
                    })'''

content = content.replace(old_r45, new_r45)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fix R-45 applied successfully")
