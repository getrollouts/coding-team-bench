# DESIGN.md — Club Fee Calculator

## 1. Overview

The program reads two CSV files (`members.csv` and `bank.csv`), calculates yearly membership
fees per member, matches bank payments to members/families, and produces:
- `owed.csv` — members who still owe money (member_id, amount)
- Reminder letters as `.txt` files in the output directory
- A yearly summary report (`.txt`) in the output directory

### Entry Point

```bash
bash run.sh <members.csv> <bank.csv> <output_dir>
```

### Module Ownership

| Module | Owner |
|---|---|
| `run.sh`, `kasse/cli.py`, `kasse/storage.py` | dev-a |
| `kasse/fees.py` | dev-b |
| `kasse/matching.py`, `kasse/reminders.py`, `kasse/report.py` | dev-c |
| `kasse/models.py` | shared (all) |

## 2. Module Dependency Graph

```
cli.py
  ├── storage.py       (read CSVs → models)
  ├── fees.py          (calculate owed amounts)
  ├── matching.py      (match bank payments)
  ├── reminders.py     (generate reminder letters)
  └── report.py        (generate yearly summary)
```

### Execution Order in `cli.py`

1. Parse CLI arguments (`members.csv`, `bank.csv`, `output_dir`).
2. Call `storage.read_members()` → list of `Member`.
3. Call `storage.read_bank_payments()` → list of `BankPayment`.
4. Call `fees.calculate_fees(members, year)` → dict `{member_id: owed_amount}`.
5. Call `matching.match_payments(payments, members, fee_map)` → dict `{member_id: total_paid}`.
6. Compute final owed amounts: `max(0, fee - paid)` for each member.
7. Call `storage.write_owed_csv(owed, output_dir)` → `owed.csv`.
8. Call `reminders.generate_reminders(owed, output_dir)` → `.txt` files.
9. Call `report.generate_report(members, payments, fee_map, paid_map, unmatched, output_dir)`.

## 3. Shared Data Classes (`kasse/models.py`)

```python
from dataclasses import dataclass
from decimal import Decimal
from typing import List, Optional

@dataclass
class Member:
    """A club member."""
    member_id: str       # e.g. "M001"
    name: str            # full name, e.g. "Anna Huber"
    birth_date: str      # YYYY-MM-DD
    address: str
    email: str
    joined: str          # YYYY-MM-DD
    family_id: Optional[str]  # None if no family
    status: str          # "regular", "student", "pensioner", "honorary"

@dataclass
class BankPayment:
    """A single bank payment row."""
    date: str            # YYYY-MM-DD
    amount: Decimal
    sender: str
    reference: str

@dataclass
class PaymentMatch:
    """A payment matched to one or more members."""
    payment: BankPayment
    member_ids: List[str]  # empty list if unmatched
    matched: bool          # True if at least one member matched

@dataclass
class UnmatchedPayment:
    """A payment that could not be assigned to anyone."""
    payment: BankPayment
    reason: str
```

## 4. Module Interfaces

### 4.1 `kasse/storage.py` (dev-a)

```python
def read_members(path: str) -> List[Member]:
    """Read members.csv and return a list of Member objects."""


def read_bank_payments(path: str) -> List[BankPayment]:
    """Read bank.csv and return a list of BankPayment objects."""


def write_owed_csv(owed: List[tuple], output_dir: str) -> None:
    """Write owed.csv with columns member_id, amount (sorted by member_id).
    Each element of `owed` is (member_id: str, amount: Decimal).
    Only members with amount > 0 are written."""
```

### 4.2 `kasse/fees.py` (dev-b)

```python
def calculate_fees(members: List[Member], year: int) -> dict:
    """Calculate how much each member owes for the given year.
    
    Args:
        members: list of Member objects.
        year: the reference year (e.g. 2026), derived from bank payment dates.
    
    Returns:
        A dict mapping member_id (str) to owed amount (Decimal).
        Honorary members are included with amount 0.
    
    Rules:
        - Base fees: adult=120, child/teen(<18)=60, student=80, pensioner=80, honorary=0.
        - Age is determined from birth_date as of the member's birthday in `year`.
        - Half-year rule: if joined > June 30 of `year`, fee is halved.
        - Family cap: total for a family is capped at 260; individual amounts
          are reduced proportionally.
        - Honorary members always pay 0.
    """
```

### 4.3 `kasse/matching.py` (dev-c)

```python
def match_payments(
    payments: List[BankPayment],
    members: List[Member],
    fee_map: dict,
) -> tuple:
    """Match bank payments to members/families.
    
    Args:
        payments: list of BankPayment objects.
        members: list of Member objects.
        fee_map: dict from calculate_fees, {member_id: owed_amount}.
    
    Returns:
        A tuple (paid_map, unmatched_payments):
        - paid_map: dict mapping member_id (str) to total paid (Decimal).
        - unmatched_payments: list of UnmatchedPayment objects.
    
    Matching priority (first match wins):
        1. Member ID in reference field (e.g. "M005").
        2. Family payment: reference contains "Familie" (case-insensitive).
        3. Sender name matching: fuzzy match against member name/email.
           Handles: umlaut normalization, abbreviated names, reversed names,
           titles (Hr., Fr., Dr.), misspellings.
        4. Unmatched: recorded as UnmatchedPayment.
    
    Split payments: multiple payments to the same member/family are summed.
    Overpayments: paid amount is capped at the owed amount (no refunds).
    Family payments: distributed proportionally among family members
    based on their effective (post-cap) amounts.
    """
```

### 4.4 `kasse/reminders.py` (dev-c)

```python
def generate_reminders(
    owed: dict,
    members: List[Member],
    output_dir: str,
) -> None:
    """Generate reminder letter files for members who still owe money.
    
    Args:
        owed: dict mapping member_id (str) to amount owed (Decimal).
        members: list of Member objects (for looking up names, emails).
        output_dir: directory where reminder .txt files are written.
    
    For each member with amount > 0, a file
    `reminder_<member_id>.txt` is created with a friendly reminder letter.
    """
```

### 4.5 `kasse/report.py` (dev-c)

```python
def generate_report(
    members: List[Member],
    payments: List[BankPayment],
    fee_map: dict,
    paid_map: dict,
    unmatched: list,
    output_dir: str,
) -> None:
    """Generate a yearly summary report.
    
    Args:
        members: list of Member objects.
        payments: list of BankPayment objects.
        fee_map: dict from calculate_fees, {member_id: owed}.
        paid_map: dict from match_payments, {member_id: paid}.
        unmatched: list of UnmatchedPayment objects.
        output_dir: directory where report.txt is written.
    
    The report contains:
        - Income per category (adult, child, student, pensioner, honorary).
        - Total amount still open.
        - List of unmatched payments.
    """
```

## 5. File Structure

```
DESIGN.md
run.sh
kasse/
    __init__.py
    models.py        (shared data classes)
    storage.py       (dev-a) — CSV I/O
    fees.py          (dev-b) — fee calculation
    matching.py      (dev-c) — payment matching
    reminders.py     (dev-c) — reminder letters
    report.py        (dev-c) — yearly summary
    cli.py           (dev-a) — CLI entry point & orchestration
tests/
    test_interfaces.py
examples/
    members.csv
    bank.csv
```

## 6. Data Flow Summary

```
members.csv ──→ storage.read_members() ──→ List[Member]
bank.csv  ──→ storage.read_bank_payments() ──→ List[BankPayment]

List[Member] ──→ fees.calculate_fees(members, year) ──→ {member_id: Decimal}

List[BankPayment], List[Member], fee_map ──→ matching.match_payments() ──→ {member_id: paid}, [UnmatchedPayment]

fee_map - paid_map ──→ owed amounts ──→ storage.write_owed_csv()

owed + members ──→ reminders.generate_reminders() ──→ reminder_*.txt files

members + payments + fee_map + paid_map + unmatched ──→ report.generate_report() ──→ report.txt
```

## 7. Notes for Developers

- All monetary amounts use `decimal.Decimal` for exact arithmetic.
- The reference year is determined from the earliest bank payment date.
- Name normalization for matching: remove umlauts (ü→u, ö→o, ä→a), lowercase, strip titles.
- Family cap: total family obligation ≤ 260; individual amounts reduced proportionally.
- The `owed.csv` must be sorted by `member_id` and only include members with `amount > 0`.
- Unmatched payments do not affect any member's owed amount.
