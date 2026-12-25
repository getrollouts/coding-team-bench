import re

# Read the current file
with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix the Levenshtein check to also check reversed name
old_text = """            else:
                # Levenshtein on original name order only
                for i in range(len(all_words) - len(name_parts) + 1):
                    seq = all_words[i:i+len(name_parts)]
                    if levenshtein(norm_name, ' '.join(seq)) <= 2:
                        matched = True
                        break"""

new_text = """            else:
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
                            break"""

content = content.replace(old_text, new_text)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fix5 applied successfully")
