# Read the current file
with open('club_admin.py', 'r') as f:
    content = f.read()

# Add debug output for R-45
old_r45 = '''            if remaining > 0:
                last_mid = None
                for mid in member_ids_in_ref:
                    if mid in oi_by_member:
                        last_mid = mid
                if last_mid:
                    new_credits[last_mid] = round2(new_credits[last_mid] + remaining)'''

new_r45 = '''            if remaining > 0:
                last_mid = None
                for mid in member_ids_in_ref:
                    if mid in oi_by_member:
                        last_mid = mid
                # DEBUG
                import sys
                print(f"DEBUG R-45: bid={bl['booking_id']}, member_ids={member_ids_in_ref}, last_mid={last_mid}, remaining={remaining}", file=sys.stderr)
                if last_mid:
                    new_credits[last_mid] = round2(new_credits[last_mid] + remaining)'''

content = content.replace(old_r45, new_r45)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Debug added successfully")
