from datetime import date

# M0282: joined=2000-11-11, left=2025-09-24
# For 2026: joined <= h1_end (2026-06-30)? Yes, 2000-11-11 <= 2026-06-30
# effective_end = min(h1_end, left) = min(2026-06-30, 2025-09-24) = 2025-09-24
# joined (2000-11-11) <= effective_end (2025-09-24)? Yes
# So my code says they owe H1, but they shouldn't!

# The issue is: left=2025-09-24 is BEFORE the year 2026
# A member who left before the year started should not owe any fees for 2026

print("M0282: joined=2000-11-11, left=2025-09-24")
print("left (2025-09-24) < h1_start (2026-01-01)? Yes")
print("So they are NOT a member in 2026 at all")
print("My code should check: joined <= h1_end AND left >= h1_start (if left is set)")
