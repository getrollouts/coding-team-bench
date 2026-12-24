with open('club.py', 'r') as f:
    lines = f.readlines()

new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    if 'if remaining > 0 and family_mids:' in line and i > 720 and i < 750:
        new_lines.append(line)
        i += 1
        if i < len(lines) and 'first_mid = min(family_mids' in lines[i]:
            new_lines.append(lines[i])
            i += 1
            if i < len(lines) and 'credits[first_mid]' in lines[i]:
                new_lines.append(lines[i])
                i += 1
                # Add allocation entry after credits line
                new_lines.append('                    allocations.append({\n')
                new_lines.append("                        'booking_id': bid, 'date': date_str,\n")
                new_lines.append("                        'member_id': first_mid, 'rule': 'R-41',\n")
                new_lines.append("                        'item_year': str(year), 'item_kind': 'credit',\n")
                new_lines.append("                        'amount': fmt(remaining)\n")
                new_lines.append('                    })\n')
    else:
        new_lines.append(line)
        i += 1

with open('club.py', 'w') as f:
    f.writelines(new_lines)

print('Fixed R-41 credit allocations!')
