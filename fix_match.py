with open('club.py', 'r') as f:
    lines = f.readlines()

# Find the section to replace - it starts with '# If we have a matched member from R-40'
start_idx = None
end_idx = None
for i, line in enumerate(lines):
    if '# If we have a matched member from R-40, use it' in line:
        start_idx = i
    if start_idx is not None and 'payment_members[bid] = [matched_member]' in line:
        end_idx = i
        break

print(f'Replacing lines {start_idx+1} to {end_idx+1}')

new_section = [
    '        # If we have a matched member from R-40, use it\n',
    "        if matched_member:\n",
        "            rule = 'R-40'\n",
    '        else:\n',
    '            # R-42: Sender IBAN (before R-43)\n',
    '            matched_member = find_by_sender_iban(sender_iban_val)\n',
    '            if matched_member:\n',
        "                rule = 'R-42'\n",
    '            else:\n',
    '                # R-43: Name matching on reference first, then sender\n',
    '                matched_member = find_by_reference_name(reference, members)\n',
    '                if matched_member is None:\n',
    '                    matched_member = find_by_sender_name(sender)\n',
    '                if matched_member:\n',
        "                    rule = 'R-43'\n",
    '                else:\n',
    '                    # R-44: Unmatched\n',
    '                    unmatched_list.append({\n',
        "                        'booking_id': bid, 'date': date_str,\n",
        "                        'amount': fmt(amount), 'sender': sender,\n",
        "                        'reference': reference, 'reason': 'no_match'\n",
    '                    })\n',
    '                    continue\n',
    '\n',
    '        if matched_member and rule:\n',
    '            remaining = allocate_to_items(bid, date_str, matched_member, amount, rule)\n',
    '            if remaining > 0:\n',
    '                credits[matched_member] = round2(credits.get(matched_member, 0) + remaining)\n',
    '            payment_members[bid] = [matched_member]\n',
]

# Also need to add the missing line for payment_members
# Check if the original code had 'payment_members[bid] = [matched_member]' at the end

# Replace the section
new_lines = lines[:start_idx] + new_section + lines[end_idx+1:]

with open('club.py', 'w') as f:
    f.writelines(new_lines)

print('Fixed!')
