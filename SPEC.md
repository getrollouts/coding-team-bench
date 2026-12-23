# SPEC.md - Club Fee Calculator Specification

## 1. Member Categories and Fees

### Base Fees
- Regular adults (status=regular, age >= 18): 120 CHF
- Children/teenagers under 18 (status=regular, age < 18): 60 CHF
- Students (status=student): 80 CHF
- Pensioners (status=pensioner): 80 CHF
- Honorary members (status=honorary): 0 CHF

### Age Calculation
- Age = 2026 - birth_year
- Under 18: age < 18, i.e., born in 2009 or later

### Half-Fee Rule
- If a member joins after the end of June (joined month >= 7), they pay half the regular fee.
- Half fee: adult 60, child 30, student 40, pensioner 40.
- Honorary members still pay 0.

### Family Cap
- Members with the same family_id belong to the same family.
- A family never pays more than 260 CHF in total.
- If sum of individual fees > 260, the family total is capped at 260.
- Honorary members are excluded from family cap calculations.

### Family Cap Distribution
1. Calculate individual fees for each family member (excluding honorary).
2. Sum = total_individual.
3. If total > 260, cap = 260. Otherwise cap = total.
4. Each member share = (individual_fee / total) * cap.
5. Member owed = share - payments assigned to member.
6. If share - payments < 0, owed = 0.
7. Family payments distributed proportionally.
