with open('club.py', 'r') as f:
    lines = f.readlines()

alloc_line = None
for i, line in enumerate(lines):
    if 'allocations = []' in line:
        alloc_line = i
        break

apply_line = None
for i, line in enumerate(lines):
    if '# Apply credits to open items' in line:
        apply_line = i
        break

lines.insert(apply_line, '    allocations = []\n')

for i, line in enumerate(lines):
    if i > apply_line and 'allocations = []' in line:
        lines.pop(i)
        break

with open('club.py', 'w') as f:
    f.writelines(lines)

print('Fixed!')
