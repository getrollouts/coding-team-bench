# Read the current file
with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix the exact match to check if name is a substring of the reference
old_text = '''        else:
            # Multi-word name: check for exact match of name or reversed name
            if norm_name in all_words or norm_name_rev in all_words:
                matched = True'''

new_text = '''        else:
            # Multi-word name: check for exact match of name or reversed name
            # Check if the full name string appears in the reference text
            if norm_name in norm_ref or norm_name_rev in norm_ref:
                matched = True'''

content = content.replace(old_text, new_text)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fix6 applied successfully")
