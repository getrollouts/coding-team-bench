# Read the current file
with open('club_admin.py', 'r') as f:
    content = f.read()

# Add more debug output
old_r45 = '''                # DEBUG
                import sys
                print(f"DEBUG R-45: bid={bl['booking_id']}, member_ids={member_ids_in_ref}, last_mid={last_mid}, remaining={remaining}", file=sys.stderr)'''

new_r45 = '''                # DEBUG
                import sys
                print(f"DEBUG R-45: bid={bl['booking_id']}, member_ids={member_ids_in_ref}, remaining={remaining}", file=sys.stderr)
                print(f"DEBUG R-45: oi_by_member keys: {list(oi_by_member.keys())[:10]}...", file=sys.stderr)
                for mid in member_ids_in_ref:
                    print(f"DEBUG R-45: checking {mid} in oi_by_member: {mid in oi_by_member}", file=sys.stderr)'''

content = content.replace(old_r45, new_r45)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Debug2 added successfully")
