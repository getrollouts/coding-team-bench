with open('club_admin.py', 'r') as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    if 'members_in_family.sort' in line and 'birth_date' in line:
        new_lines.append('            members_in_family.sort(key=lambda x: (x["_member"].get("birth_date", "9999-99-99") or "9999-99-99", x["member_id"]), reverse=True)\n')
    else:
        new_lines.append(line)

with open('club_admin.py', 'w') as f:
    f.writelines(new_lines)

print("Fixed")
