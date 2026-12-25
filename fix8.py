# Read the current file
with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix: check if sender equals member name (self-payment)
old_text = '''            elif norm_name_rev in norm_ref:
                # Check if this is a self-payment: sender is the member's name
                # If sender matches the member's name exactly, it's a self-payment
                norm_sender_words = norm_sender.split() if norm_sender else []
                if norm_name not in norm_sender_words and norm_name_rev not in norm_sender_words:
                    matched = True'''

new_text = '''            elif norm_name_rev in norm_ref:
                # Check if this is a self-payment: sender is the member's name
                # If sender equals the member's full name, it's a self-payment and should not match
                if norm_sender != norm_name:
                    matched = True'''

content = content.replace(old_text, new_text)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fix8 applied successfully")
