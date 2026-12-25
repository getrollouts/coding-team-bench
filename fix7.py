# Read the current file
with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix: if reference exactly contains reversed name, it's a self-payment, don't match
old_text = '''        else:
            # Multi-word name: check for exact match of name or reversed name
            # Check if the full name string appears in the reference text
            if norm_name in norm_ref or norm_name_rev in norm_ref:
                matched = True
            else:
                # Levenshtein: check against original name order first
                for i in range(len(all_words) - len(name_parts) + 1):
                    seq = all_words[i:i+len(name_parts)]
                    seq_str = ' '.join(seq)
                    if levenshtein(norm_name, seq_str) <= 2:
                        matched = True
                        break
                if not matched:
                    # Also check reversed: reverse the reference sequence and compare against original name
                    for i in range(len(all_words) - len(name_parts) + 1):
                        seq = all_words[i:i+len(name_parts)]
                        reversed_seq = list(reversed(seq))
                        reversed_seq_str = ' '.join(reversed_seq)
                        if levenshtein(reversed_seq_str, norm_name) <= 2:
                            matched = True
                            break'''

new_text = '''        else:
            # Multi-word name: check for exact match of name or reversed name
            # But if reference exactly contains reversed name, it's likely a self-payment
            # and should not match via R-43 (unless there's also a member id or other context)
            if norm_name in norm_ref:
                matched = True
            elif norm_name_rev in norm_ref:
                # Check if this is a self-payment: sender is the member's name
                # If sender matches the member's name exactly, it's a self-payment
                norm_sender_words = norm_sender.split() if norm_sender else []
                if norm_name not in norm_sender_words and norm_name_rev not in norm_sender_words:
                    matched = True
            else:
                # Levenshtein: check against original name order first
                for i in range(len(all_words) - len(name_parts) + 1):
                    seq = all_words[i:i+len(name_parts)]
                    seq_str = ' '.join(seq)
                    if levenshtein(norm_name, seq_str) <= 2:
                        matched = True
                        break
                if not matched:
                    # Also check reversed: reverse the reference sequence and compare against original name
                    for i in range(len(all_words) - len(name_parts) + 1):
                        seq = all_words[i:i+len(name_parts)]
                        reversed_seq = list(reversed(seq))
                        reversed_seq_str = ' '.join(reversed_seq)
                        if levenshtein(reversed_seq_str, norm_name) <= 2:
                            matched = True
                            break'''

content = content.replace(old_text, new_text)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fix7 applied successfully")
