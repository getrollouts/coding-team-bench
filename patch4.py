with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix R-41 amount matching: include all open items, not just current year
old_amount = '''                    # Try to match by amount
                    candidates = []
                    for fid, mids in family_groups.items():
                        total = 0.0
                        for mid in mids:
                            if mid in open_items:
                                for item in open_items[mid]:
                                    if float(item['amount_open']) > 0 and int(item['year']) == year:
                                        total += float(item['amount_original'])
                        candidates.append((fid, mids, total))'''

new_amount = '''                    # Try to match by amount (include all open items, not just current year)
                    candidates = []
                    for fid, mids in family_groups.items():
                        total = 0.0
                        for mid in mids:
                            if mid in open_items:
                                for item in open_items[mid]:
                                    if float(item['amount_open']) > 0:
                                        total += float(item['amount_original'])
                        candidates.append((fid, mids, total))'''

content = content.replace(old_amount, new_amount)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Patch 4 applied successfully")
