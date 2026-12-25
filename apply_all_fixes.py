with open('main.py', 'r') as f:
    content = f.read()

# Fix 1: add_item with reg_id
old_add_item = '''    def add_item(member_id, item_year, kind, item_date, amount, event_id=''):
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
            }'''

new_add_item = '''    def add_item(member_id, item_year, kind, item_date, amount, event_id='', reg_id=''):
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
            }'''

content = content.replace(old_add_item, new_add_item)

# Fix 2: Fee item creation - use join date if later than 01-01
old_fee_item = '''    for f in fees_rows:
        mid = f['member_id']
        fee = float(f['fee'])
        if fee > 0:
            add_item(mid, year, 'fee', f"{year}-01-01", fee)'''

new_fee_item = '''    for f in fees_rows:
        mid = f['member_id']
        fee = float(f['fee'])
        if fee > 0:
            member_data = member_by_id.get(mid, {})
            joined = parse_date(member_data.get('joined', ''))
            if joined and joined > date(year, 1, 1):
                item_date = joined.isoformat()
            else:
                item_date = f"{year}-01-01"
            add_item(mid, year, 'fee', item_date, fee)'''

content = content.replace(old_fee_item, new_fee_item)

# Fix 3: Event item creation - include reg_id
old_event_item = '''                    if price > 0:
                        add_item(member_id, year, 'event', event['date'], price, event_id)'''

new_event_item = '''                    if price > 0:
                        add_item(member_id, year, 'event', event['date'], price, event_id, reg_id)'''

content = content.replace(old_event_item, new_event_item)

# Fix 4: R-41 - allow sender name disambiguation when there's a sender but no IBAN
# This is needed for ds244 but causes issues in ds266
# The key insight: in ds266, the families with matching last names have members
# that don't match the sender name exactly after normalization
# Let's keep the original logic but make sure it works correctly

old_r41 = '''        if matching_families_for_r41 and len(matching_families_for_r41) > 1:
            # Try IBAN first
            if sender_iban:
                iban_members = []
                for m2 in members_list:
                    if m2.get('iban', '') and m2['iban'].strip().upper() == sender_iban.strip().upper():
                        iban_members.append(m2)
                if len(iban_members) == 1 and iban_members[0].get('family_id') in matching_families_for_r41:
                    return (iban_members[0]['family_id'], 'R-41')
            # Fallback: try to match sender name to a specific family member
            # Only if exactly one family member matches
            if sender:
                sender_norm = normalize_text(sender)
                matching_fids = []
                for fid in matching_families_for_r41:
                    family_members = family_id_to_members.get(fid, [])
                    for fm in family_members:
                        fm_norm = normalize_text(fm.get('first_name', '')) + ' ' + normalize_text(fm.get('last_name', ''))
                        fm_norm = fm_norm.strip()
                        if fm_norm and fm_norm == sender_norm:
                            matching_fids.append(fid)
                            break
                if len(matching_fids) == 1:
                    return (matching_fids[0], 'R-41')
            return (None, 'no_match')'''

new_r41 = '''        if matching_families_for_r41 and len(matching_families_for_r41) > 1:
            # Try IBAN first
            if sender_iban:
                iban_members = []
                for m2 in members_list:
                    if m2.get('iban', '') and m2['iban'].strip().upper() == sender_iban.strip().upper():
                        iban_members.append(m2)
                if len(iban_members) == 1 and iban_members[0].get('family_id') in matching_families_for_r41:
                    return (iban_members[0]['family_id'], 'R-41')
                # If multiple members have that IBAN, use sender name to disambiguate
                if len(iban_members) > 1 and sender:
                    sender_norm = normalize_text(sender)
                    matching_fids = []
                    for ib in iban_members:
                        fid = ib.get('family_id')
                        if fid and fid in matching_families_for_r41:
                            fm_norm = normalize_text(ib.get('first_name', '')) + ' ' + normalize_text(ib.get('last_name', ''))
                            fm_norm = fm_norm.strip()
                            if fm_norm == sender_norm:
                                matching_fids.append(fid)
                    if len(matching_fids) == 1:
                        return (matching_fids[0], 'R-41')
            # If no IBAN or IBAN didn't disambiguate, try sender name
            if sender:
                sender_norm = normalize_text(sender)
                matching_fids = []
                for fid in matching_families_for_r41:
                    family_members = family_id_to_members.get(fid, [])
                    for fm in family_members:
                        fm_norm = normalize_text(fm.get('first_name', '')) + ' ' + normalize_text(fm.get('last_name', ''))
                        fm_norm = fm_norm.strip()
                        if fm_norm and fm_norm == sender_norm:
                            matching_fids.append(fid)
                            break
                if len(matching_fids) == 1:
                    return (matching_fids[0], 'R-41')
            return (None, 'no_match')'''

content = content.replace(old_r41, new_r41)

# Fix 5: Remove debug prints
old_journal = '''    try:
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
            je['entry_id'] = 0'''

new_journal = '''    try:
        journal_entries.sort(key=lambda x: (x['date'], x['table_num'], x['text']))
        for i, je in enumerate(journal_entries):
            je['entry_id'] = i + 1
    except Exception as e:
        print(f"DEBUG: Error sorting journal entries: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        for je in journal_entries:
            je['entry_id'] = 0'''

content = content.replace(old_journal, new_journal)

with open('main.py', 'w') as f:
    f.write(content)

print("All fixes applied")
