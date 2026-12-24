with open('club.py', 'r') as f:
    content = f.read()

# Find the section where we add reminder_fee item and generate letter
# We need to generate the letter before adding the reminder_fee item

# The current structure is:
# 1. reminders loop (adds reminder_fee items to open_items)
# 2. write reminders.csv
# 3. write credits.csv, owed.csv, open_items.csv
# 4. generate letters (iterates over open_items which includes reminder_fee items)

# The fix: generate letters inside the reminders loop, before adding reminder_fee items

# Let me find the letter generation code and move it

lines = content.split('\n')

# Find the letter generation section (starts with '# F-41: letters')
letter_start = None
letter_end = None
for i, line in enumerate(lines):
    if '# F-41: letters' in line:
        letter_start = i
    if letter_start is not None and i > letter_start and 'if __name__' in line:
        letter_end = i
        break

print(f'Letter section: {letter_start+1} to {letter_end+1}')

# Extract the letter generation code
letter_code = '\n'.join(lines[letter_start:letter_end])

# Remove the letter section from the end
new_lines = lines[:letter_start]

# Find where to insert the letter code (inside the reminders loop, before adding reminder_fee)
# The reminders loop adds reminder_fee at 'if fee > 0:' followed by open_items.append
# We need to insert the letter generation before this

# Find the 'if fee > 0:' line inside the reminders loop
fee_zero_line = None
in_reminders = False
for i, line in enumerate(new_lines):
    if 'reminders_list.append' in line:
        in_reminders = True
    if in_reminders and 'if fee > 0:' in line:
        fee_zero_line = i
        break

print(f'Fee > 0 line at: {fee_zero_line+1}')

# Insert the letter generation code before 'if fee > 0:'
# But we need to adapt the letter code to work inside the loop

# Actually, let me just insert the letter generation code at the fee_zero_line position
# and then add the reminder_fee item after the letter is generated

# First, let me extract just the letter writing part (not the setup)
letter_write_lines = []
in_letter_loop = False
for line in letter_code.split('\n'):
    if 'for rem in reminders_list:' in line:
        in_letter_loop = True
    if in_letter_loop:
        letter_write_lines.append(line)

# Now insert these lines at fee_zero_line
final_lines = new_lines[:fee_zero_line] + letter_write_lines + new_lines[fee_zero_line:]

with open('club.py', 'w') as f:
    f.write('\n'.join(final_lines))

print('Fixed letter generation order!')
