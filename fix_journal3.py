import re

with open('club_admin.py', 'r') as f:
    content = f.read()

# Find and replace the old pattern
old1 = "    journal_entries.sort(key=lambda x: (x[0], x[1], x[3]))\n"
old2 = "    journal_rows = []\n"
old3 = "    for i, (d, group_num, num, text, debit, credit, amount) in enumerate(journal_entries):\n"
old4 = "        if amount > 0:\n"
old5 = "            journal_rows.append({\n"
old6 = "                'entry_id': i + 1,\n"

new1 = "    journal_entries.sort(key=lambda x: (x[0], x[1], x[3]))\n"
new2 = "    journal_rows = []\n"
new3 = "    entry_id = 0\n"
new4 = "    for d, group_num, num, text, debit, credit, amount in journal_entries:\n"
new5 = "        if amount > 0:\n"
new6 = "            entry_id += 1\n"
new7 = "            journal_rows.append({\n"
new8 = "                'entry_id': entry_id,\n"

# Build old and new patterns
old_pattern = old1 + old2 + old3 + old4 + old5 + old6
new_pattern = new1 + new2 + new3 + new4 + new5 + new6 + new7 + new8

content = content.replace(old_pattern, new_pattern)

with open('club_admin.py', 'w') as f:
    f.write(content)

print('Done')
