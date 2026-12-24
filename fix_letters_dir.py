with open('club.py', 'r') as f:
    lines = f.readlines()

# Find line 942 (0-indexed 941) and insert before it
insert_line = 941
new_lines = lines[:insert_line] + [
    '    letters_dir = os.path.join(output_dir, "letters")\n',
    '    os.makedirs(letters_dir, exist_ok=True)\n',
] + lines[insert_line:]

with open('club.py', 'w') as f:
    f.writelines(new_lines)

print('Fixed letters_dir!')
