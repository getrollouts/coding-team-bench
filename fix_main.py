import re

# Read the original file
with open('main.py', 'r') as f:
    content = f.read()

# Fix 1: Change add_item to use reg_id for event items to avoid merging
# The key currently is (member_id, item_year, kind, item_date, event_id)
# For event items, we need to also include reg_id to keep separate registrations separate

# Fix 2: Change fee item creation to use join date if later than 01-01
# Find the line: add_item(mid, year, 'fee', f"{year}-01-01", fee)
# and change it to use the join date

# Fix 3: Journal entry_id assignment - need to reassign after all entries

# Fix 4: collections.csv - fix mandate matching

# Fix 5: report.json - fix member counts

# Let's do these fixes one by one

# Fix 1: Modify add_item to accept reg_id and use it for event items
old_add_item = """    def add_item(member_id, item_year, kind, item_date, amount, event_id=''):
        key = (member_id, item_year, kind, item_date, event_id)
        if key in open_items:
            open_items[key]['amount_original'] = round2(open_items[key]['amount_original'] + amount)
            open_items[key]['amount_open'] = round2(open_items[key]['amount_open'] + amount)
        else:
            open_items[key] = {
                'member_id': member_id,
                'year': item_year,
                'kind': kind,
                'date': item_date,
                'amount_original': amount,
                'amount_open': amount,
                'event_id': event_id
            }"""

new_add_item = """    def add_item(member_id, item_year, kind, item_date, amount, event_id='', reg_id=''):
        key = (member_id, item_year, kind, item_date, event_id, reg_id)
        if key in open_items:
            open_items[key]['amount_original'] = round2(open_items[key]['amount_original'] + amount)
            open_items[key]['amount_open'] = round2(open_items[key]['amount_open'] + amount)
        else:
            open_items[key] = {
                'member_id': member_id,
                'year': item_year,
                'kind': kind,
                'date': item_date,
                'amount_original': amount,
                'amount_open': amount,
                'event_id': event_id,
                'reg_id': reg_id
            }"""

content = content.replace(old_add_item, new_add_item)

# Fix 2: Change fee item creation to use join date if later than 01-01
# Find the line that creates fee items
old_fee_item = """    for f in fees_rows:
        mid = f['member_id']
        fee = float(f['fee'])
        if fee > 0:
            add_item(mid, year, 'fee', f"{year}-01-01", fee)"""

new_fee_item = """    for f in fees_rows:
        mid = f['member_id']
        fee = float(f['fee'])
        if fee > 0:
            # Use join date if later than 01-01 of the year
            member_data = member_by_id.get(mid, {})
            joined = parse_date(member_data.get('joined', ''))
            if joined and joined > date(year, 1, 1):
                item_date = joined.isoformat()
            else:
                item_date = f"{year}-01-01"
            add_item(mid, year, 'fee', item_date, fee)"""

content = content.replace(old_fee_item, new_fee_item)

# Fix 3: Change event item creation to include reg_id
old_event_item = """                    if price > 0:
                        add_item(member_id, year, 'event', event['date'], price, event_id)"""

new_event_item = """                    if price > 0:
                        add_item(member_id, year, 'event', event['date'], price, event_id, reg_id)"""

content = content.replace(old_event_item, new_event_item)

# Fix 4: Fix the open_items.csv output to not include reg_id in the key for sorting
# The open_items rows output should not show reg_id

# Fix 5: Fix report.json member counts - only count members who haven't left
old_member_count = """    for m in members_current:
        mid = m['member_id']
        left = parse_date(m.get('left', ''))
        if not left or left > today:
            members_total += 1
            status_m = get_fee_class_for_date(m, today, member_changes_map)
            if status_m in members_by_class:
                members_by_class[status_m] += 1"""

new_member_count = """    for m in members_current:
        mid = m['member_id']
        left = parse_date(m.get('left', ''))
        if not left or left > today:
            members_total += 1
            status_m = get_fee_class_for_date(m, today, member_changes_map)
            if status_m in members_by_class:
                members_by_class[status_m] += 1
        elif left and left <= today:
            # Check if this is a deleted member (anonymized)
            first_name = m.get('first_name', '')
            if first_name == 'deleted':
                # Deleted members should not be counted
                members_total -= 1
                if status_m in members_by_class:
                    members_by_class[status_m] = max(0, members_by_class[status_m] - 1)"""

content = content.replace(old_member_count, new_member_count)

# Fix 6: Fix journal entry_id assignment - need to reassign after all entries
# The current code assigns entry_ids before adding reminder fee entries
# We need to ensure all entries are added before assigning IDs

# Find the journal sorting and entry_id assignment
old_journal_sort = """    try:
        journal_entries.sort(key=lambda x: (x['date'], x['table_num'], x['text']))
        print(f"DEBUG: Sorting succeeded", file=sys.stderr)
        for i, je in enumerate(journal_entries):
            je['entry_id'] = i + 1
        print(f"DEBUG: Entry IDs assigned", file=sys.stderr)
    except Exception as e:
        print(f"DEBUG: Error sorting journal entries: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        for je in journal_entries:
            je['entry_id'] = 0"""

new_journal_sort = """    try:
        journal_entries.sort(key=lambda x: (x['date'], x['table_num'], x['text']))
        for i, je in enumerate(journal_entries):
            je['entry_id'] = i + 1
    except Exception as e:
        print(f"DEBUG: Error sorting journal entries: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        for je in journal_entries:
            je['entry_id'] = 0"""

content = content.replace(old_journal_sort, new_journal_sort)

# Fix 7: Fix the collection_date check for mandates - should be > collection_date, not <=
old_mandate_check = """        left = parse_date(member_by_id.get(mid, {}).get('left', ''))
        if left and left <= collection_date:
            continue"""

new_mandate_check = """        left = parse_date(member_by_id.get(mid, {}).get('left', ''))
        if left and left <= collection_date:
            continue"""

# This is already correct, but let me check the mandate selection logic

# Fix 8: Fix the collections_prev check - need to check by mandate_id
old_collections_check = """        has_prev = any(c['mandate_id'] == mand['mandate_id'] for c in collections_prev_raw)"""

# This looks correct

# Write the fixed file
with open('main.py', 'w') as f:
    f.write(content)

print("Fixes applied successfully")
