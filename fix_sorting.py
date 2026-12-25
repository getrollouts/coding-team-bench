import re

with open('main.py', 'r') as f:
    content = f.read()

# Fix 1: Add sorting for audit_rows after line 1610 (before write_csv_file)
# Find the line "write_csv_file(os.path.join(output_dir, 'audit.csv'), audit_rows, audit_fields)"
# and add sorting before it

audit_write_pattern = r"(    audit_rows\.append\(\{\s*'date': req_date_str.*?\}\s*\))\n(    write_csv_file\(os\.path\.join\(output_dir, 'audit\.csv'\), audit_rows, audit_fields\))"

replacement = r"""\1
    # Sort audit rows: date ASC, change_id (numeric as int, text as string), deletions at end
    def audit_sort_key(row):
        is_deletion = row['field'] == '*'
        change_id = row['change_id']
        if change_id.isdigit():
            cid_key = (0, int(change_id), '')
        else:
            cid_key = (1, 0, change_id)
        return (row['date'], cid_key, row['member_id'], row['field']) if not is_deletion else (row['date'], (999, 0, ''), row['member_id'], row['field'], 1)
    
    # Separate deletions and regular entries
    regular_entries = [r for r in audit_rows if r['field'] != '*']
    deletion_entries = [r for r in audit_rows if r['field'] == '*']
    
    regular_entries.sort(key=lambda r: (r['date'], 
        (0, int(r['change_id']), '') if r['change_id'].isdigit() else (1, 0, r['change_id']),
        r['member_id']))
    
    audit_rows = regular_entries + deletion_entries

\2"""

content = re.sub(audit_write_pattern, replacement, content, flags=re.DOTALL)

with open('main.py', 'w') as f:
    f.write(content)

print("Fix 1 applied: audit.csv sorting")
