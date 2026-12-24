with open('club.py', 'r') as f:
    lines = f.readlines()

new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    if 'if remaining > 0 and multiple_ids:' in line and i > 690 and i < 710:
        new_lines.append(line)
        i += 1
        if i < len(lines) and 'last_mid = multiple_ids[-1]' in lines[i]:
            new_lines.append(lines[i])
            i += 1
            if i < len(lines) and 'if last_mid in members:' in lines[i]:
                new_lines.append(lines[i])
                i += 1
                if i < len(lines) and 'credits[last_mid]' in lines[i]:
                    new_lines.append(lines[i])
                    i += 1
                    # Add allocation entry after credits line
                    new_lines.append('                        allocations.append({\n')
                    new_lines.append("                            'booking_id': bid, 'date': date_str,\n")
                    new_lines.append("                            'member_id': last_mid, 'rule': 'R-45',\n")
                    new_lines.append("                            'item_year': str(year), 'item_kind': 'credit',\n")
                    new_lines.append("                            'amount': fmt(remaining)\n")
                    new_lines.append('                        })\n')
            # Skip the 'if last_mid not in allocated_mids' block
            if i < len(lines) and 'if last_mid not in allocated_mids:' in lines[i]:
                i += 1
                if i < len(lines) and 'allocated_mids.append' in lines[i]:
                    i += 1
    else:
        new_lines.append(line)
        i += 1

with open('club.py', 'w') as f:
    f.writelines(new_lines)

print('Fixed R-45 credit allocations!')
