import re

with open('club_admin.py', 'r') as f:
    lines = f.readlines()

new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    # Fix 1: Store original values for all fields
    if "m['_orig_status'] = m.get('status', 'regular')" in line:
        indent = '        '
        new_lines.append(indent + "for col in row:\n")
        new_lines.append(indent + "    m['_orig_' + col] = row[col]\n")
        i += 1
        continue
    # Fix 2: Modify get_member_field_at
    if "val = member.get(field, '')" in line and "get_member_field_at" in ''.join(lines[max(0,i-5):i]):
        new_lines.append("    val = member.get('_orig_' + field, member.get(field, ''))\n")
        i += 1
        continue
    new_lines.append(line)
    i += 1

with open('club_admin.py', 'w') as f:
    f.writelines(new_lines)

print("Patch applied successfully")
