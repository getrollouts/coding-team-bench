import csv
from datetime import date

# Check ds77 expected fees for F001
with open('acceptance/ds77/expected/fees.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['member_id'] in ['M0012', 'M0040', 'M0135', 'M0210', 'M0282']:
            print(f"{row['member_id']}: class_h1={row['class_h1']}, class_h2={row['class_h2']}, fee_h1={row['fee_h1']}, fee_h2={row['fee_h2']}, disc={row['discount']}, fam_red={row['family_reduction']}, fee={row['fee']}")

# M0012: pensioner, H1 only (left 2026-04-22) -> 40.00
# M0040: pensioner, both halves -> 80.00  
# M0135: pensioner, both halves -> 60.00 (youth, 2019-07-07, 2026-07-07 turns 7)
# Wait, M0135: born 2019-07-07, on 2026-01-01 is age 6, youth. On 2026-07-01 is still youth (18 not reached)
# M0210: youth, both halves -> 60.00 (born 2020-12-02, 18 in 2038)
# M0282: student, H1 only (left 2025-09-24, before 2026) -> 0.00 (not a member in 2026)

# Total raw fees for F001:
# M0012: 40.00 (pensioner H1)
# M0040: 80.00 (pensioner both)
# M0135: 60.00 (youth both)  
# M0210: 60.00 (youth both)
# M0282: 0.00 (left before 2026)
# Total = 240.00, cap = 260.00
# Since 240 < 260, no family cap reduction needed!

# But my code shows M0210 with family_reduction=10.00
# Let me check what M0282 shows in my output

# Expected: M0282 should NOT appear in fees (left before 2026)
# My output shows M0282 with fee_h1=30.00 (wrong - they left in 2025)
