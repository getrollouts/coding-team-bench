# Read the current file
with open('club_admin.py', 'r') as f:
    content = f.read()

# Revert Levenshtein to only check original name order
old_text = '''            else:
                # Levenshtein: check both original and reversed name order
                for i in range(len(all_words) - len(name_parts) + 1):
                    seq = all_words[i:i+len(name_parts)]
                    seq_str = ' '.join(seq)
                    if levenshtein(norm_name, seq_str) <= 2:
                        matched = True
                        break
                    if levenshtein(norm_name_rev, seq_str) <= 2:
                        matched = True
                        break'''

new_text = '''            else:
                # Levenshtein on original name order only
                for i in range(len(all_words) - len(name_parts) + 1):
                    seq = all_words[i:i+len(name_parts)]
                    if levenshtein(norm_name, ' '.join(seq)) <= 2:
                        matched = True
                        break'''

content = content.replace(old_text, new_text)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fix4 applied successfully")
