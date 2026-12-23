# DESIGN.md - Club Fee Calculation Program

## 1. Overview

The program reads member data (members.csv) and bank payments (bank.csv),
calculates what each member owes, matches payments, and writes owed.csv plus
optional reminder letters and a yearly summary to an output directory.

## 2. Module Responsibilities

### Module hierarchy (call order)

    run.sh (shell wrapper)
      +-- kasse/cli.py (main entry point)
           +-- kasse/storage.py    : read members.csv / bank.csv
           +-- kasse/models.py     : shared data classes
           +-- kasse/fees.py       : calculate each member's fee
           +-- kasse/matching.py   : assign bank payments to members/families
           +-- kasse/report.py     : yearly summary (income, open, unmatched)
           +-- kasse/reminders.py  : generate reminder letters

### 2.1 kasse/models.py - Shared data classes

All data structures live here so every module imports from the same source.

    from dataclasses import dataclass
    from datetime import date
    from typing import Optional

    CURRENT_YEAR = 2026

    @dataclass
    class Member:
        member_id: str
        name: str
        birth_date: date
        address: str
        email: str
        joined: date
        family_id: Optional[str]
        status: str

        def last_name(self) -> str: ...
        def first_name(self) -> str: ...

    @dataclass
    class Payment:
        date: date
        amount: float
        sender: str
        reference: str

    @dataclass
    class FeeInfo:
        member_id: str
        base_fee: float
        family_id: Optional[str]
        effective_fee: float
        owed: float

    @dataclass
    class MatchedPayment:
        payment: Payment
        member_id: Optional[str]
        family_id: Optional[str]

    @dataclass
    class UnmatchedPayment:
        payment: Payment
        reason: str

### 2.2 kasse/storage.py - Reading CSV files

Owner: dev-a

Functions:
- read_members(path: str) -> list[Member]
- read_payments(path: str) -> list[Payment]
- write_owed(path: str, fee_infos: list[FeeInfo]) -> None
- write_reminders(output_dir: str, fee_infos: list[FeeInfo],
                  payments_by_member: dict[str, list[Payment]]) -> list[str]
- write_summary(output_dir: str, fee_infos: list[FeeInfo],
                matched: list[MatchedPayment],
                unmatched: list[UnmatchedPayment]) -> None

### 2.3 kasse/fees.py - Fee calculation

Owner: dev-b

Functions:
- calculate_fee(member: Member) -> float
  Rules:
  - Honorary: 0
  - Under 18 on Jan 1 of CURRENT_YEAR: 60
  - Student or pensioner: 80
  - Adult (18+): 120
  - If joined after June 30 of CURRENT_YEAR: halve the fee

- apply_family_cap(fee_infos: list[FeeInfo]) -> list[FeeInfo]
  For each family, if sum of base fees exceeds 260, reduce proportionally.
  Honorary members (fee 0) excluded from family calculation.

- apply_payments(fee_infos: list[FeeInfo],
                 matched_payments: list[MatchedPayment]) -> list[FeeInfo]
  Family payments distributed proportionally. Individual payments applied directly.
  Overpayments capped at 0.

### 2.4 kasse/matching.py - Payment matching

Owner: dev-c

Functions:
- match_payments(payments: list[Payment], members: list[Member]) -> list[MatchedPayment]
  Priority:
  1. Family payments: reference contains "Familie" or "Fam."
  2. Member ID in reference: pattern M followed by digits
  3. Sender name matching: fuzzy match
  4. Unassignable: nothing matched

- normalize_name(name: str) -> str
  Lowercase, remove umlauts (ae/oe/ue/ss), remove periods.

- fuzzy_match(sender: str, candidates: list[str],
              threshold: float = 0.85) -> Optional[str]

### 2.5 kasse/reminders.py - Reminder letters

Owner: dev-c

Functions:
- generate_reminders(fee_infos: list[FeeInfo],
                     payments_by_member: dict[str, list[Payment]],
                     output_dir: str) -> list[str]

### 2.6 kasse/report.py - Yearly summary

Owner: dev-c

Functions:
- generate_summary(fee_infos: list[FeeInfo],
                   matched_payments: list[MatchedPayment],
                   unmatched_payments: list[UnmatchedPayment],
                   output_dir: str) -> None

### 2.7 kasse/cli.py - Command-line entry point

Owner: dev-a

Functions:
- main() -> None
  Steps:
  1. Read members and payments from CSV files
  2. Calculate base fees
  3. Apply family cap
  4. Match bank payments
  5. Apply payments to reduce owed amounts
  6. Write owed.csv
  7. Generate reminder letters
  8. Generate yearly summary

## 3. Fee Calculation Algorithm

### 3.1 Base fee
1. If status == "honorary" -> fee = 0
2. Age as of Jan 1, 2026:
   - If birth_month > 1 or (birth_month == 1 and birth_day <= 1):
     age = 2026 - birth_year
   - Else: age = 2026 - birth_year - 1
3. If age < 18 -> fee = 60
4. If status in ("student", "pensioner") -> fee = 80
5. Otherwise -> fee = 120

### 3.2 Half-fee
If joined.year == CURRENT_YEAR and joined.month >= 7:
  fee = fee / 2

### 3.3 Family cap
1. Group by family_id
2. Sum base fees of non-honorary members
3. If sum > 260, reduce each effective_fee proportionally

### 3.4 Payment application
- Family payments: proportional distribution among family members
- Individual payments: direct application, cap at 0

## 4. Payment Matching Algorithm

### 4.1 Family detection
Reference contains "Familie" or "Fam." + name. Match against
last name of first member in each family (normalized).

### 4.2 Member ID detection
Pattern M\d+ in reference. Match against member_id.

### 4.3 Name matching
1. Normalize sender and member names
2. Try exact match (both name orders)
3. Try initials match
4. Try fuzzy match (85% threshold on last name)

### 4.4 Unmatched
Donations, sponsorships, etc. not assigned to anyone.

## 5. Output Format

### 5.1 owed.csv
Header: member_id,amount
Only members with amount > 0.004. Sorted by member_id.

### 5.2 Reminder letters
Files: {member_id}_reminder_N.txt

### 5.3 Summary
File: summary.txt
- Total income by category
- Total still open
- Unmatched payments list

## 6. Module Dependencies

| Module      | Imports                           |
|-------------|-----------------------------------|
| cli.py      | storage, models, fees, matching, report, reminders |
| storage.py  | models, csv, os, datetime         |
| fees.py     | models, datetime                  |
| matching.py | models, re, difflib               |
| report.py   | models, datetime                  |
| reminders.py| models, datetime, os              |
| models.py   | dataclasses, datetime, typing     |

No circular dependencies.
