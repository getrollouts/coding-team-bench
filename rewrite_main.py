with open('club_admin.py', 'r') as f:
    content = f.read()

# Replace the fee computation section entirely
old_start = """    # --- SECTION 4: Fees ---
    def get_fee_class(member, d):
        """"""Determine fee class for a member on a given date.""""""
        status = member.get('status', 'regular')
        birth_date_str = member.get('birth_date', '')

        # Honorary
        if status == 'honorary':
            return 'honorary'

        # Youth: younger than 18 on that day
        if birth_date_str:
            birth = parse_date(birth_date_str)
            if d < date(birth.year + 18, birth.month, birth.day):
                return 'youth'

        # Student
        if status == 'student':
            return 'student'

        # Pensioner: status is pensioner or age >= 65
        if status == 'pensioner':
            return 'pensioner'
        if birth_date_str:
            birth = parse_date(birth_date_str)
            if d >= date(birth.year + 65, birth.month, birth.day):
                return 'pensioner'

        return 'adult'

    def is_member_on_date(member, d):
        """"""Check if member is a member on a given date.""""""
        joined_str = member.get('joined', '')
        left_str = member.get('left', '')
        if not joined_str:
            return False
        joined = parse_date(joined_str)
        if d < joined:
            return False
        if left_str:
            left = parse_date(left_str)
            if d > left:
                return False
        return True

    h1_start = date(year, 1, 1)
    h1_end = date(year, 6, 30)
    h2_start = date(year, 7, 1)
    h2_end = date(year, 12, 31)

    fee_amounts = {
        'adult': fees_config['adult'],
        'youth': fees_config['youth'],
        'student': fees_config['student'],
        'pensioner': fees_config['pensioner'],
        'honorary': fees_config['honorary'],
    }

    # Compute raw fees per member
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
            effective_end = min(h1_end, left) if left else h1_end
            if joined <= effective_end:
                h1_owed = True
                first_h1 = max(h1_start, joined)
                class_h1 = get_fee_class(m, first_h1)
                fee_h1 = round2(fee_amounts[class_h1] / 2)

        # Check H2: member owes H2 if they are a member on at least one day of H2
        h2_owed = False
        if joined <= h2_end:  # joined before or on H2 end
            if left is None or left >= h2_start:  # not left before H2 starts
                effective_end = min(h2_end, left) if left else h2_end
                if joined <= effective_end:
                    h2_owed = True
                    first_h2 = max(h2_start, joined)
                    class_h2 = get_fee_class(m, first_h2)
                    fee_h2 = round2(fee_amounts[class_h2] / 2)

        # Skip members who don't owe any half
        if not h1_owed and not h2_owed:
            continue"""

new_start = """    # --- SECTION 4: Fees ---
    # Build a list of status changes per member for date lookup
    status_changes = {}  # member_id -> list of (date, new_status)
    for change in changes:
        cid = change['change_id']
        cdate = change['date']
        mid = change['member_id']
        field = change['field']
        new_value = change.get('new_value', '')
        if field == 'status' and parse_date(cdate) <= today:
            if mid not in status_changes:
                status_changes[mid] = []
            status_changes[mid].append((parse_date(cdate), new_value))
    for mid in status_changes:
        status_changes[mid].sort()

    def get_status_at_date(member_id, d):
        """Get the status of a member at a specific date."""
        base_status = members_data[member_id].get('status', 'regular')
        if member_id in status_changes:
            for change_date, new_status in reversed(status_changes[member_id]):
                if change_date <= d:
                    return new_status
        return base_status

    def get_fee_class(member_id, d):
        """Determine fee class for a member on a given date."""
        status = get_status_at_date(member_id, d)
        birth_date_str = members_data[member_id].get('birth_date', '')

        # Honorary
        if status == 'honorary':
            return 'honorary'

        # Youth: younger than 18 on that day
        if birth_date_str:
            birth = parse_date(birth_date_str)
            if d < date(birth.year + 18, birth.month, birth.day):
                return 'youth'

        # Student
        if status == 'student':
            return 'student'

        # Pensioner: status is pensioner or age >= 65
        if status == 'pensioner':
            return 'pensioner'
        if birth_date_str:
            birth = parse_date(birth_date_str)
            if d >= date(birth.year + 65, birth.month, birth.day):
                return 'pensioner'

        return 'adult'

    h1_start = date(year, 1, 1)
    h1_end = date(year, 6, 30)
    h2_start = date(year, 7, 1)
    h2_end = date(year, 12, 31)

    fee_amounts = {
        'adult': fees_config['adult'],
        'youth': fees_config['youth'],
        'student': fees_config['student'],
        'pensioner': fees_config['pensioner'],
        'honorary': fees_config['honorary'],
    }

    # Compute raw fees per member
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
            effective_end = min(h1_end, left) if left else h1_end
            if joined <= effective_end:
                h1_owed = True
                first_h1 = max(h1_start, joined)
                class_h1 = get_fee_class(mid, first_h1)
                fee_h1 = round2(fee_amounts[class_h1] / 2)

        # Check H2: member owes H2 if they are a member on at least one day of H2
        h2_owed = False
        if joined <= h2_end:  # joined before or on H2 end
            if left is None or left >= h2_start:  # not left before H2 starts
                effective_end = min(h2_end, left) if left else h2_end
                if joined <= effective_end:
                    h2_owed = True
                    first_h2 = max(h2_start, joined)
                    class_h2 = get_fee_class(mid, first_h2)
                    fee_h2 = round2(fee_amounts[class_h2] / 2)

        # Skip members who don't owe any half
        if not h1_owed and not h2_owed:
            continue"""

content = content.replace(old_start, new_start)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fixed status-based fee class")
