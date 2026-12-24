with open('club.py', 'r') as f:
    lines = f.readlines()

new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    if 'if remaining > 0:' in line and i > 750 and i < 770:
        new_lines.append(line)
        i += 1
        # Next line should be credits[matched_member] = ...
        if i < len(lines) and 'credits[matched_member]' in lines[i]:
            new_lines.append(lines[i])
            i += 1
            # Add allocation entry after credits line
            new_lines.append('                allocations.append({\n')
            new_lines.append("                    'booking_id': bid, 'date': date_str,\n")
            new_lines.append("                    'member_id': matched_member, 'rule': rule,\n")
            new_lines.append("                    'item_year': str(year), 'item_kind': 'credit',\n")
            new_lines.append("                    'amount': fmt(remaining)\n")
            new_lines.append('                })\n')
        else:
            # No credits line, just add allocation entry
            new_lines.append('                allocations.append({\n')
            new_lines.append("                    'booking_id': bid, 'date': date_str,\n")
            new_lines.append("                    'member_id': matched_member, 'rule': rule,\n")
            new_lines.append("                    'item_year': str(year), 'item_kind': 'credit',\n")
            new_lines.append("                    'amount': fmt(remaining)\n")
            new_lines.append('                })\n')
    else:
        new_lines.append(line)
        i += 1

with open('club.py', 'w') as f:
    f.writelines(new_lines)

print('Fixed!')
