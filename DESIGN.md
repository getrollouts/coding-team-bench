# DESIGN.md - Club Fee Management System

## 1. Module Overview

```
kasse/
  __init__.py          # Package init, re-exports public symbols
  models.py            # Shared data classes (Member, Family, Payment, etc.)
  cli.py               # CLI entry point, wires all modules (dev-a)
  storage.py           # CSV reading/writing (dev-a)
  fees.py              # Fee calculation per member/family (dev-b)
  matching.py          # Bank payment matching (dev-c)
  reminders.py         # Reminder letter generation (dev-c)
  report.py            # Yearly summary report (dev-c)
```

## 2. Shared Data Classes (kasse/models.py)

### 2.1 Member
```python
from dataclasses import dataclass
from datetime import date
from typing import List, Optional, Dict

@dataclass
class Member:
    member_id: str           # e.g. M001
    name: str                # Full name, e.g. Anna Huber
    birth_date: date         # Date of birth
    address: str             # Mailing address
    email: str               # Email address (may be empty)
    joined: date             # Membership start date
    family_id: str           # Family ID, empty string if no family
    status: str              # regular, student, pensioner, honorary
```

### 2.2 BankPayment
```python
@dataclass
class BankPayment:
    date: date               # Payment date
    amount: float            # Payment amount
    sender: str              # Sender name
    reference: str           # Payment reference text
```

### 2.3 MemberFee
```python
@dataclass
class MemberFee:
    member_id: str
    name: str
    base_fee: float          # Fee before half-year and family cap
    half_year: bool          # Whether half-year rule applies
    effective_fee: float     # Final fee after half-year and family cap
    category: str            # adult, child, student, pensioner, honorary
```

### 2.4 PaymentMatch
```python
@dataclass
class PaymentMatch:
    payment: BankPayment
    matched_member_ids: List[str]   # One or more member IDs (family payment)
    matched_family_id: Optional[str]  # Family ID if family match, else None
    match_type: str                # member_id, family_name, name_exact, name_fuzzy, initial_surname, unmatched
    confidence: float              # 0.0 to 1.0
```

### 2.5 ReminderLetter
```python
@dataclass
class ReminderLetter:
    member_id: str
    name: str
    amount_owed: float
    letter_type: str       # first or second
    content: str           # Full letter text
```

### 2.6 YearlySummary
```python
@dataclass
class YearlySummary:
    income_by_category: Dict[str, float]
    total_expected: float
    total_received: float
    total_outstanding: float
    unmatched_payments: List[BankPayment]
    family_summaries: List[Dict]
```

## 3. Module Interfaces

### 3.1 kasse/storage.py (dev-a)

```python
def read_members(path: str) -> List[Member]:
    """Read members CSV and return list of Member objects."""

def read_bank_payments(path: str) -> List[BankPayment]:
    """Read bank CSV and return list of BankPayment objects."""

def write_owed_csv(path: str, owed: Dict[str, float]) -> None:
    """Write owed.csv with columns member_id, amount. Sorted by member_id.
    Only includes members with amount > 0."""

def write_reminder_letter(path: str, letter: ReminderLetter) -> None:
    """Write a reminder letter as a text file."""

def write_summary(path: str, summary: YearlySummary) -> None:
    """Write the yearly summary as a text file."""
```

### 3.2 kasse/fees.py (dev-b)

```python
def compute_member_fee(member: Member, reference_year: int) -> MemberFee:
    """Compute the fee for a single member.

    Rules:
    - Honorary: fee = 0
    - Student/pensioner: 80
    - Under 18 (as of Jan 1 of reference_year): 60
    - Regular adult: 120
    - If joined on or after July 1 of reference_year: halve the fee

    Returns MemberFee with base_fee, half_year flag, effective_fee, and category.
    """

def apply_family_cap(fees: List[MemberFee]) -> List[MemberFee]:
    """Apply the family cap of 260.

    Groups members by family_id. For each family:
    1. Sum individual effective fees
    2. If sum > 260, reduce proportionally
    3. Honorary members (fee=0) are excluded from the family total

    Returns a new list of MemberFee with updated effective_fee.
    Members without a family_id are not affected.
    """
```

### 3.3 kasse/matching.py (dev-c)

```python
def match_payments(
    payments: List[BankPayment],
    members: List[Member],
    fees: List[MemberFee]
) -> List[PaymentMatch]:
    """Match bank payments to members or families.

    Matching priority (highest to lowest):
    1. Member ID in reference text -> direct match
    2. Family name in reference ("Familie X", "family X") -> match all family members
    3. Sender name exact match to member name
    4. Sender name fuzzy match (handle misspellings, unicode, name order)
    5. Initial + surname match (e.g. "S. Meier" -> "Sandra Meier")
    6. Title handling ("Hr.", "Fr.", etc.)

    Returns a list of PaymentMatch objects. Unmatched payments have
    match_type="unmatched" and empty matched_member_ids.

    Process payments in chronological order. Each payment is matched
    to the best possible target.
    """

def apply_matched_payments(
    matches: List[PaymentMatch],
    member_fees: List[MemberFee]
) -> Dict[str, float]:
    """Apply matched payments to member balances.

    For each match:
    - If matched to a single member, reduce that member balance.
    - If matched to a family, distribute the payment proportionally
      among family members based on their effective fees.
    - Overpayments are truncated (balance = 0, excess is lost).

    Returns a dict mapping member_id to remaining balance (>= 0).
    """
```

### 3.4 kasse/reminders.py (dev-c)

```python
def generate_reminders(
    owed: Dict[str, float],
    members: List[Member],
    first_reminder_date: date = date(2026, 3, 1),
    current_date: Optional[date] = None
) -> List[ReminderLetter]:
    """Generate reminder letters for members who owe money.

    Rules:
    - Members with amount > 0 get a first reminder.
    - If current_date is more than 30 days after first_reminder_date
      and the member still has not paid, generate a second reminder
      with an additional fee of 10.
    - If current_date is None, use first_reminder_date + 31 days
      as the default (triggering second reminders for all).
    - Friendly, polite tone.

    Returns a list of ReminderLetter objects.
    """
```

### 3.5 kasse/report.py (dev-c)

```python
def generate_yearly_summary(
    members: List[Member],
    fees: List[MemberFee],
    matched_payments: List[PaymentMatch],
    owed: Dict[str, float]
) -> YearlySummary:
    """Generate a yearly summary report.

    Computes:
    - income_by_category: total payments received per category
    - total_expected: sum of all effective fees
    - total_received: sum of matched payment amounts
    - total_outstanding: total_expected - total_received
    - unmatched_payments: list of unmatched BankPayment objects
    - family_summaries: per-family breakdown

    Returns a YearlySummary object.
    """
```

## 4. Module Call Order (kasse/cli.py)

The CLI entry point (cli.py) calls modules in this exact order:

1. **Parse CLI arguments**: members_csv_path, bank_csv_path, output_dir from sys.argv[1:].
2. **storage.read_members()**: Read and parse the members CSV -> List[Member].
3. **storage.read_bank_payments()**: Read and parse the bank CSV -> List[BankPayment].
4. **Determine reference_year**: Extract year from bank payment dates (or default to 2026).
5. **fees.compute_member_fee()**: For each member, compute individual fee -> List[MemberFee].
6. **fees.apply_family_cap()**: Apply family cap to all family members -> List[MemberFee] (updated).
7. **matching.match_payments()**: Match bank payments to members/families -> List[PaymentMatch].
8. **matching.apply_matched_payments()**: Apply matched payments to balances -> Dict[str, float] (member_id -> remaining balance).
9. **reminders.generate_reminders()**: Generate reminder letters for unpaid members -> List[ReminderLetter].
10. **report.generate_yearly_summary()**: Generate yearly summary -> YearlySummary.
11. **storage.write_owed_csv()**: Write owed.csv in output_dir.
12. **storage.write_reminder_letter()**: For each reminder letter, write a text file.
13. **storage.write_summary()**: Write the yearly summary file.

## 5. Error Handling

- All I/O errors should propagate with clear messages.
- If a payment amount is negative, skip it with a warning.
- If a CSV row has missing fields, use default empty values.
- The program writes all outputs only after successful processing (data safety).

## 6. File Structure

```
.
  DESIGN.md
  BRIEF.md
  SPEC.md
  run.sh
  kasse/
    __init__.py
    models.py
    cli.py
    storage.py
    fees.py
    matching.py
    reminders.py
    report.py
  tests/
    test_interfaces.py
  examples/
    members.csv
    bank.csv
```
