with open('club_admin.py', 'r') as f:
    content = f.read()

# Replace the fee computation section
old_section = '''    # Compute raw fees per member
    member_fees = []
    for m in members_data.values():
        mid = m['member_id']
        class_h1 = ''
        class_h2 = ''
        fee_h1 = 0.0
        fee_h2 = 0.0

        # Check H1
        if is_member_on_date(m, h1_start):
            first_h1 = max(h1_start, parse_date(m['joined']))
            class_h1 = get_fee_class(m, first_h1)
            fee_h1 = round2(fee_amounts[class_h1] / 2)

        # Check H2
        if is_member_on_date(m, h2_start):
            first_h2 = max(h2_start, parse_date(m['joined']))
            class_h2 = get_fee_class(m, first_h2)
            fee_h2 = round2(fee_amounts[class_h2] / 2)

        # Skip members who don't owe any half
        if class_h1 == '' and class_h2 == '':
            continue'''

new_section = '''    # Compute raw fees per member
    member_fees = []
    for m in members_data.values():
        mid = m['member_id']
        class_h1 = ''
        class_h2 = ''
        fee_h1 = 0.0
        fee_h2 = 0.0

        joined = parse_date(m['joined'])
        left_str = m.get('left', '')
        left = parse_date(left_str) if left_str else None

        # Check H1: member owes H1 if they are a member on at least one day of H1
        h1_owed = False
        if joined <= h1_end:  # joined before or on H1 end
            if left is None or joined <= left:  # not left before joining
                effective_end = min(h1_end, left) if left else h1_end
                if joined <= effective_end:
                    h1_owed = True
                    first_h1 = max(h1_start, joined)
                    class_h1 = get_fee_class(m, first_h1)
                    fee_h1 = round2(fee_amounts[class_h1] / 2)

        # Check H2: member owes H2 if they are a member on at least one day of H2
        h2_owed = False
        if joined <= h2_end:  # joined before or on H2 end
            if left is None or joined <= left:  # not left before joining
                effective_end = min(h2_end, left) if left else h2_end
                if joined <= effective_end:
                    h2_owed = True
                    first_h2 = max(h2_start, joined)
                    class_h2 = get_fee_class(m, first_h2)
                    fee_h2 = round2(fee_amounts[class_h2] / 2)

        # Skip members who don't owe any half
        if not h1_owed and not h2_owed:
            continue'''

content = content.replace(old_section, new_section)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fixed fee computation")
