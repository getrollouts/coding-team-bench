# DESIGN.md - Club Fee Calculation Program

## 1. Overview

The program reads a members CSV and a bank CSV, computes what every member owes,
matches bank payments to members/families, and writes owed.csv (plus optional
reminder letters and a yearly summary) into an output directory.

**Entry point:** bash run.sh <members.csv> <bank.csv> <output_dir>
**Module package:** kasse/ (Python package)

---

## 2. Module Responsibilities & Call Order

```
run.sh
  --> kasse/cli.py
        --> kasse/storage.py        (read members & bank CSVs)
        --> kasse/fees.py           (compute each member's fee)
        --> kasse/matching.py       (assign bank payments to members/families)
        --> kasse/reminders.py      (generate reminder letters, apply 2nd-reminder fee)
        --> kasse/report.py         (write owed.csv, summary, letters)
```

### 2.1 Data Flow

1. **storage.py** parses the two CSVs into lists of dataclass instances.
2. **fees.py** computes the raw annual fee for every member (age-based, status-based, half-year rule).
3. **matching.py** iterates over bank payments and assigns each to one or more members (by member_id, by name, by family).
4. **reminders.py** checks which members still owe money, generates reminder letters, and applies the 10 CHF second-reminder fee if applicable.
5. **report.py** writes owed.csv (sorted by member_id, only members with amount > 0), reminder letters, and a yearly summary.

### 2.2 Shared Data Classes - kasse/models.py

```python
from dataclasses import dataclass
from datetime import date
from typing import List, Optional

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

@dataclass
class BankPayment:
    date: date
    amount: float
    sender: str
    reference: str

@dataclass
class MemberOwe:
    member_id: str
    amount: float

@dataclass
class MatchResult:
    member_id: Optional[str]
    family_id: Optional[str]
    amount_applied: float

@dataclass
class ReminderLetter:
    member_id: str
    name: str
    letter_number: int
    amount_due: float
    date_sent: date
    text: str
```

---

## 3. Module-by-Module Specifications

### 3.1 kasse/storage.py

**Purpose:** Read and parse CSV files into dataclass instances.

```python
def read_members(path: str) -> List[Member]:
    """Read members.csv and return a list of Member objects."""

def read_bank(path: str) -> List[BankPayment]:
    """Read bank.csv and return a list of BankPayment objects."""
```

- Use csv module or pandas/duckdb.
- Parse dates from YYYY-MM-DD strings.
- family_id: if the CSV field is empty or whitespace, store None.

---

### 3.2 kasse/fees.py

**Purpose:** Compute the annual fee for each member based on age, status, join date, and family cap.

```python
def compute_member_fee(member: Member, reference_year: int = 2026) -> float:
    """
    Compute the raw annual fee for a single member.
    - Honorary: 0
    - Under 18 (as of reference_year): 60
    - Student/Pensioner (18+): 80
    - Regular (18+): 120
    - Joined on or after July 1 of reference_year: half the above fee.
    """

def compute_family_cap(family_members: List[Member], reference_year: int = 2026) -> float:
    """
    Return the capped total fee for a family (max 260).
    Sums individual fees; if > 260, returns 260.
    """

def compute_all_fees(members: List[Member], reference_year: int = 2026) -> dict:
    """
    Return a dict mapping member_id -> raw_fee (float).
    Honorary members get 0.0.
    """
```

---

### 3.3 kasse/matching.py

**Purpose:** Match bank payments to members and families, tracking how much each member has paid.

```python
def match_payment(payment: BankPayment, members: List[Member],
                  member_fees: dict, payments: dict) -> MatchResult:
    """
    Try to match a single bank payment:
    1. Check if reference contains a member ID (M001, M014, etc.)
    2. Check if reference contains "Familie" + family name
    3. Try to match by sender name (normalize, case-insensitive, initials, misspellings)
    4. If no match -> unmatched
    """

def process_all_payments(bank_payments: List[BankPayment], members: List[Member],
                         member_fees: dict) -> dict:
    """
    Process all bank payments and return a dict mapping member_id -> total_paid.
    """
```

---

### 3.4 kasse/reminders.py

**Purpose:** Generate reminder letters and apply second-reminder fees.

```python
def generate_reminder_letters(members: List[Member], member_fees: dict,
                              payments: dict, output_dir: str) -> List[ReminderLetter]:
    """
    For each member who still owes money, generate a first reminder letter.
    If a member has not paid 30 days after the first reminder date,
    apply a 10 CHF second-reminder fee.
    """

def apply_second_reminder_fee(members: List[Member], member_fees: dict,
                              payments: dict, letters: List[ReminderLetter]) -> dict:
    """
    Apply 10 CHF fee to members who still owe money 30 days after first reminder.
    Returns updated member_fees dict.
    """
```

---

### 3.5 kasse/report.py

**Purpose:** Write output files - owed.csv, reminder letters, yearly summary.

```python
def write_owed_csv(members: List[Member], member_fees: dict,
                   payments: dict, output_dir: str) -> str:
    """
    Write owed.csv with columns: member_id, amount
    Only members with amount > 0. Sorted by member_id. Amount to 2 decimal places.
    """

def write_yearly_summary(members: List[Member], member_fees: dict,
                         payments: dict, unmatched: list, output_dir: str) -> str:
    """
    Write a yearly summary text file with income per category,
    total still open, and unmatched payments.
    """

def write_reminder_files(letters: List[ReminderLetter], output_dir: str) -> None:
    """
    Write individual reminder letter text files into output_dir.
    Each file named: reminder_<member_id>.txt
    """
```

---

### 3.6 kasse/cli.py

**Purpose:** Command-line entry point. Parses arguments, wires all modules together.

```python
def main():
    """
    Entry point called from run.sh.
    Usage: python -m kasse.cli <members.csv> <bank.csv> <output_dir>
    """

def process(members_path: str, bank_path: str, output_dir: str) -> None:
    """
    Main processing pipeline:
    1. Read data (storage)
    2. Compute fees (fees)
    3. Match payments (matching)
    4. Generate reminders (reminders)
    5. Write outputs (report)
    """
```

---

## 4. File Layout

```
kasse/
    __init__.py        # Re-exports key classes/functions
    models.py          # Data classes
    storage.py         # read_members, read_bank
    fees.py            # compute_member_fee, compute_family_cap, compute_all_fees
    matching.py        # match_payment, process_all_payments
    reminders.py       # generate_reminder_letters, apply_second_reminder_fee
    report.py          # write_owed_csv, write_yearly_summary, write_reminder_files
    cli.py             # main, process
run.sh                 # Shell wrapper
tests/
    test_interfaces.py # Integration tests
```

---

## 5. Naming Conventions

- All function names use snake_case.
- Data class attributes use snake_case.
- Public functions start with a verb (compute_, read_, match_, write_, generate_).

---

## 6. Error Handling

- storage.py: Raise ValueError on malformed CSV.
- fees.py: Raise ValueError on unknown status values.
- matching.py: Return MatchResult with None for unmatched.
- report.py: Create output_dir if it doesn't exist.
- cli.py: Print errors to stderr and exit with code 1.

---

## 7. Key Rules from SPEC.md

- Reference year: 2026
- Under 18: reference_year - birth_year < 18
- Family cap: 260 CHF max per family
- Honorary members: 0 CHF, never in owed.csv
- Overpayments: clamped to 0
- Second reminder fee: 10 CHF if still owes 30 days after first reminder
- Half-year rule: joined on or after July 1 -> half fee
