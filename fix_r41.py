import re

# Read the current main.py
with open("main.py", "r") as f:
    content = f.read()

old_block = """        if matching_families_for_r41 and len(matching_families_for_r41) > 1:
            # When multiple families have the same last name, try disambiguation
            # 1. IBAN disambiguation
            if sender_iban:
                iban_members = []
                for m2 in members_list:
                    if m2.get('iban', '') and m2['iban'].strip().upper() == sender_iban.strip().upper():
                        iban_members.append(m2)
                if len(iban_members) == 1 and iban_members[0].get('family_id') in matching_families_for_r41:
                    return (iban_members[0]['family_id'], 'R-41')
            # 2. Sender name disambiguation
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
            return (None, 'no_match')"""

new_block = """        if matching_families_for_r41 and len(matching_families_for_r41) > 1:
            # When multiple families have the same last name, try disambiguation
            # 1. IBAN disambiguation
            if sender_iban:
                iban_members = []
                for m2 in members_list:
                    if m2.get('iban', '') and m2['iban'].strip().upper() == sender_iban.strip().upper():
                        iban_members.append(m2)
                if len(iban_members) == 1 and iban_members[0].get('family_id') in matching_families_for_r41:
                    return (iban_members[0]['family_id'], 'R-41')
            # 2. R-43 applied to the sender only
            if sender:
                sender_norm = normalize_text(sender)
                sender_words = sender_norm.split()
                r43_matches = []
                for m2 in members_list:
                    fname = normalize_text(m2.get('first_name', ''))
                    lname = normalize_text(m2.get('last_name', ''))
                    if fname and lname:
                        n1 = f"{fname} {lname}".strip()
                        n2 = f"{lname} {fname}".strip()
                        for name_str in [n1, n2]:
                            name_words = name_str.split()
                            if len(name_words) == 0 or len(name_words) > len(sender_words):
                                continue
                            for i in range(len(sender_words) - len(name_words) + 1):
                                seq = ' '.join(sender_words[i:i+len(name_words)])
                                if levenshtein(name_str, seq) <= 2:
                                    if m2['member_id'] not in [x[0] for x in r43_matches]:
                                        r43_matches.append((m2['member_id'], name_str))
                                    break
                # Check if exactly one member is found and belongs to one of the matching families
                if len(r43_matches) == 1:
                    found_mid = r43_matches[0][0]
                    found_member = member_by_id.get(found_mid)
                    if found_member and found_member.get('family_id') in matching_families_for_r41:
                        return (found_member['family_id'], 'R-41')
            return (None, 'no_match')"""

if old_block in content:
    content = content.replace(old_block, new_block)
    with open("main.py", "w") as f:
        f.write(content)
    print("Successfully replaced the disambiguation block")
else:
    print("ERROR: Could not find the old block to replace")
