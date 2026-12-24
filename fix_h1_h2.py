with open('club_admin.py', 'r') as f:
    content = f.read()

# Fix the H1/H2 logic to properly check if member is a member during the half
old = """        # Check if member owes H1
        if joined <= h1_end:
            effective_end = min(h1_end, left) if left else h1_end
            if joined <= effective_end:
                first_h1 = max(h1_start, joined)
                class_h1 = get_fee_class(mid, first_h1)
                fee_h1 = round2(fee_amounts[class_h1] / 2)

        # Check if member owes H2
        if joined <= h2_end:
            if left is None or left >= h2_start:
                effective_end = min(h2_end, left) if left else h2_end
                if joined <= effective_end:
                    first_h2 = max(h2_start, joined)
                    class_h2 = get_fee_class(mid, first_h2)
                    fee_h2 = round2(fee_amounts[class_h2] / 2)"""

new = """        # Check if member owes H1: must be a member on at least one day of H1
        if joined <= h1_end:
            if left is None or left >= h1_start:
                first_h1 = max(h1_start, joined)
                class_h1 = get_fee_class(mid, first_h1)
                fee_h1 = round2(fee_amounts[class_h1] / 2)

        # Check if member owes H2: must be a member on at least one day of H2
        if joined <= h2_end:
            if left is None or left >= h2_start:
                first_h2 = max(h2_start, joined)
                class_h2 = get_fee_class(mid, first_h2)
                fee_h2 = round2(fee_amounts[class_h2] / 2)"""

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fixed H1/H2 logic")
