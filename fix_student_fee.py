import re

# Read main.py
with open('main.py', 'r') as f:
    content = f.read()

# Find the student fee calculation and change it
# Current:
#     if status == 'student':
#         if age < 18:
#             base_fee = 60
#         else:
#             base_fee = 80

# We want:
#     if status == 'student':
#         base_fee = 60

old_code = """    if status == 'student':
        if age < 18:
            base_fee = 60
        else:
            base_fee = 80"""

new_code = """    if status == 'student':
        base_fee = 60"""

if old_code in content:
    content = content.replace(old_code, new_code)
    print("Changed student fee calculation")
else:
    print("Could not find old code pattern")
    print("Looking for student fee...")
    # Try to find the relevant lines
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if 'student' in line.lower():
            print(f"Line {i}: {line}")

# Write back
with open('main.py', 'w') as f:
    f.write(content)

print("Done")
