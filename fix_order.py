with open('club.py', 'r') as f:
    content = f.read()

# Find the section from F-22 to F-24 and move it after reminders
lines = content.split('\n')

# Find the start of F-22 and the end of F-24
f22_start = None
f24_end = None
for i, line in enumerate(lines):
    if '# F-22: credits.csv' in line:
        f22_start = i
    if f22_start is not None and i > f22_start and '# Step 8: Reminders' in line:
        f24_end = i - 1
        break

print(f'F-22 starts at line {f22_start+1}, F-24 ends at line {f24_end+1}')

# Extract the F-22 to F-24 section
f22_to_f24 = lines[f22_start:f24_end+1]

# Remove it from its current position
new_lines = lines[:f22_start] + lines[f24_end+1:]

# Find where to insert it (after reminders.csv writing, before letters)
letters_start = None
for i, line in enumerate(new_lines):
    if '# F-41: letters' in line:
        letters_start = i
        break

print(f'Letters start at line {letters_start+1}')

# Insert F-22 to F-24 before letters
final_lines = new_lines[:letters_start] + f22_to_f24 + new_lines[letters_start:]

with open('club.py', 'w') as f:
    f.write('\n'.join(final_lines))

print('Fixed order!')
