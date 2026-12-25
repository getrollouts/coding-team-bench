# Read the current file
with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix the Levenshtein check to also compare against reversed name
old_levenshtein_check = '''            else:
                # Levenshtein on original name order only
                for i in range(len(all_words) - len(name_parts) + 1):
                    seq = all_words[i:i+len(name_parts)]
                    if levenshtein(norm_name, ' '.join(seq)) <= 2:
                        matched = True
                        break'''

new_levenshtein_check = '''            else:
                # Levenshtein on original name order only
                for i in range(len(all_words) - len(name_parts) + 1):
                    seq = all_words[i:i+len(name_parts)]
                    seq_str = ' '.join(seq)
                    if levenshtein(norm_name, seq_str) <= 2:
                        matched = True
                        break
                    # Also check against reversed name for Levenshtein
                    if levenshtein(norm_name_rev, seq_str) <= 2:
                        matched = True
                        break'''

content = content.replace(old_levenshtein_check, new_levenshtein_check)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fix3 applied successfully")
