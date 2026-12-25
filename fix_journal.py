import re

with open('club_admin.py', 'r') as f:
    lines = f.readlines()

# Find the lines to modify
for i, line in enumerate(lines):
    if "'entry_id': i + 1" in line:
        print(f"Found entry_id at line {i+1}: {line.rstrip()}")
        # Go back to find the for loop
        for j in range(i-1, max(0, i-10), -1):
            if "for i," in lines[j] and "enumerate" in lines[j]:
                print(f"Found for loop at line {j+1}: {lines[j].rstrip()}")
                # Replace the for loop line - add entry_id = 0 before it
                old_line = lines[j]
                lines[j] = "    entry_id = 0\n    " + old_line.lstrip()
                # Fix the entry_id line
                lines[i] = lines[i].replace("'entry_id': i + 1", "'entry_id': entry_id")
                # Add entry_id += 1 before journal_rows.append
                for k in range(i+1, min(i+5, len(lines))):
                    if "journal_rows.append({" in lines[k]:
                        lines[k] = "            entry_id += 1\n" + lines[k]
                        break
                break
        break

with open('club_admin.py', 'w') as f:
    f.writelines(lines)

print("Done")
