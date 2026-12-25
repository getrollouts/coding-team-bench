with open('main.py', 'r') as f:
    content = f.read()

old_r41 = '''        if matching_families_for_r41 and len(matching_families_for_r41) > 1:
            # Try IBAN first
            if sender_iban:
                iban_members = []
                for m2 in members_list:
                    if m2.get('iban', '') and m2['iban'].strip().upper() == sender_iban.strip().upper():
                        iban_members.append(m2)
                if len(iban_members) == 1 and iban_members[0].get('family_id') in matching_families_for_r41:
                    return (iban_members[0]['family_id'], 'R-41')
            # Try sender name disambiguation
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
            # R-41: If several families have that last name:
            # - Payment belongs to family whose member has same IBAN as sender
            # - If several members have that IBAN, use sender name to disambiguate
            # - If several families still match, or no sender/IBAN, unmatched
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
            return (None, 'no_match')'''

content = content.replace(old_r41, new_r41)

with open('main.py', 'w') as f:
    f.write(content)

print("R-41 fix v2 applied")
