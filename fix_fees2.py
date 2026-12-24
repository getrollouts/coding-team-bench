with open('club_admin.py', 'r') as f:
    content = f.read()

# Replace the H1/H2 check logic
old = '''        # Check H1: member owes H1 if they are a member on at least one day of H1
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
                    fee_h2 = round2(fee_amounts[class_h2] / 2)'''

new = '''        # Check H1: member owes H1 if they are a member on at least one day of H1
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
                    fee_h2 = round2(fee_amounts[class_h2] / 2)'''

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fixed")
