# DESIGN.md – Architecture for the Sports Club Fee System

## 1. Overview

The program reads `members.csv` and `bank.csv`, calculates what each member owes, matches bank payments, generates reminder letters, and produces a yearly summary. The output `owed.csv` is written to the specified output directory.

## 2. Module Responsibilities

### 2.1 Shared Models (`kasse/models.py`)

Defines all shared data classes used across modules.

### 2.2 CLI & Storage (`kasse/cli.py` and `kasse/storage.py`)

- **cli.py**: Entry point. Parses CLI arguments, orchestrates the workflow.
- **storage.py**: Reads CSV files, validates them, writes output files (with atomic writes).

### 2.3 Fees (`kasse/fees.py`)

Calculates individual fees and family obligations.

### 2.4 Matching (`kasse/matching.py`)

Matches bank payments to members or families.

### 2.5 Reminders (`kasse/reminders.py`)

Generates reminder letter text files.

### 2.6 Report (`kasse/report.py`)

Generates the yearly summary.

## 3. Data Flow

```
cli.py (main)
  ├── storage.py: read_members(), read_bank(), write_owed_csv(), write_reminder(), write_summary()
  ├── fees.py: calculate_fee(), calculate_family_fee()
  ├── matching.py: match_payments()
  ├── reminders.py: generate_reminders()
  └── report.py: generate_summary()
```

## 4. Module Files

### 4.1 `kasse/__init__.py`
Empty (or with version). Imports shared models.

### 4.2 `kasse/models.py`

```python
from dataclasses import dataclass
from datetime import date
from typing import Optional

@dataclass
class Member:
    member_id: str
    name: str
    birth_date: date
    address: str
    email: str
    joined: date
    family_id: Optional[str]
    status: str  # 'regular', 'pensioner', 'student', 'honorary'

@dataclass
class BankPayment:
    date: date
    amount: float
    sender: str
    reference: str

@dataclass
class FeeInfo:
    member_id: str
    individual_fee: float
    status: str
    family_id: Optional[str]

@dataclass
class FamilyFee:
    family_id: str
    member_ids: list[str]
    individual_fees: list[float]
    total_fee: float  # sum before cap
    capped_fee: float  # after cap at 260

@dataclass
class PaymentMatch:
    payment: BankPayment
    matched_member_ids: list[str]  # empty if unmatched
    matched_family_id: Optional[str]  # None if not a family match
    is_unmatched: bool

@dataclass
class MemberBalance:
    member_id: str
    individual_fee: float
    total_paid: float
    remaining: float
    in_family: bool
    family_id: Optional[str]

@dataclass
class UnmatchedPayment:
    payment: BankPayment
    reason: str
```

### 4.3 `kasse/cli.py`

```python
import argparse
from kasse.storage import read_members, read_bank, write_owed_csv
from kasse.fees import calculate_fee, calculate_family_fees
from kasse.matching import match_payments
from kasse.reminders import generate_reminders
from kasse.report import generate_summary

def parse_args(argv=None):
    """Parse command line arguments: members.csv, bank.csv, output_dir."""
    ...

def main(argv=None):
    """Main entry point. Orchestrates the full pipeline."""
    ...
```

### 4.4 `kasse/storage.py`

```python
import csv
from kasse.models import Member, BankPayment

def read_members(path: str) -> list[Member]:
    """Read and validate members.csv. Returns list of Member objects."""
    ...

def read_bank(path: str) -> list[BankPayment]:
    """Read and validate bank.csv. Returns list of BankPayment objects."""
    ...

def write_owed_csv(path: str, balances: list[dict]) -> None:
    """Write owed.csv atomically. One row per member who owes > 0."""
    ...

def write_reminder(path: str, member_id: str, content: str) -> None:
    """Write a reminder letter file atomically."""
    ...

def write_summary(path: str, content: str) -> None:
    """Write summary.txt atomically."""
    ...
```

### 4.5 `kasse/fees.py`

```python
from datetime import date
from kasse.models import Member, FeeInfo, FamilyFee

def calculate_fee(member: Member, fee_year: int) -> float:
    """Calculate the fee for a single member for the given fee year.
    
    Rules:
    - Honorary: 0
    - Pensioner/Student: 80
    - Regular under 18: 60
    - Regular 18+: 120
    - Half fee if joined after June 30 of fee_year
    """
    ...

def calculate_family_fees(members: list[Member], fee_year: int) -> dict[str, FamilyFee]:
    """Calculate family fees for all families. Returns dict mapping family_id -> FamilyFee.
    
    The family total is capped at 260.
    """
    ...
```

### 4.6 `kasse/matching.py`

```python
from kasse.models import Member, BankPayment, PaymentMatch, UnmatchedPayment, FamilyFee

def match_payments(
    payments: list[BankPayment],
    members: list[Member],
    family_fees: dict[str, FamilyFee]
) -> tuple[list[PaymentMatch], list[UnmatchedPayment]]:
    """Match bank payments to members or families.
    
    Priority:
    1. Member ID in reference
    2. Family name in reference
    3. Sender name fuzzy match
    4. Unmatched
    
    Returns (matched_payments, unmatched_payments).
    """
    ...
```

### 4.7 `kasse/reminders.py`

```python
from datetime import date
from kasse.models import Member, MemberBalance

def generate_reminders(
    members: list[Member],
    balances: list[MemberBalance],
    first_reminder_date: date,
    output_dir: str
) -> list[str]:
    """Generate reminder letter files for members who owe money.
    
    First reminder: friendly letter with amount owed.
    Second reminder (30+ days after first): adds 10 fee.
    
    Returns list of generated file paths.
    """
    ...
```

### 4.8 `kasse/report.py`

```python
from kasse.models import Member, MemberBalance, UnmatchedPayment

def generate_summary(
    members: list[Member],
    balances: list[MemberBalance],
    unmatched: list[UnmatchedPayment],
    fee_year: int,
    output_dir: str
) -> str:
    """Generate yearly summary text.
    
    Includes:
    - Income per category (adults, children, students, pensioners)
    - Amount still open
    - List of unmatched payments
    
    Returns the summary content string.
    """
    ...
```

## 5. Module Call Graph

```
cli.py (main)
  │
  ├─ storage.py
  │    ├─ read_members() → list[Member]
  │    └─ read_bank() → list[BankPayment]
  │
  ├─ fees.py
  │    ├─ calculate_fee(member, fee_year) → float
  │    └─ calculate_family_fees(members, fee_year) → dict[str, FamilyFee]
  │
  ├─ matching.py
  │    └─ match_payments(payments, members, family_fees) → (list[PaymentMatch], list[UnmatchedPayment])
  │
  ├─ (internal: compute balances from fees + matches)
  │
  ├─ reminders.py
  │    └─ generate_reminders(members, balances, first_reminder_date, output_dir) → list[str]
  │
  └─ report.py
       └─ generate_summary(members, balances, unmatched, fee_year, output_dir) → str
  │
  └─ storage.py (output writers)
       ├─ write_owed_csv(path, balances)
       ├─ write_reminder(path, member_id, content)
       └─ write_summary(path, content)
```

## 6. Fee Year Determination

The fee year is determined by the year of the bank payment dates. The program extracts the year from all payment dates and uses the most common year (or the only year) as the fee year.

## 7. owed.csv Format

```
csv
member_id,amount
M013,120
M014,20
...
```

Only members with `amount > 0` are included. Honorary members are never included. Amounts are rounded to 1 decimal place.

## 8. Reminder Letter Format

Each reminder letter is written to `<output_dir>/<member_id>_reminder<N>.txt`.

First reminder:
```
Sehr geehrte(r) [Name],

Sie haben noch einen offenen Betrag von [amount] CHF zu Ihrem Jahresbeitrag 2026.
Bitte überweisen Sie den Betrag bis [due_date] auf unser Konto.

Freundliche Grüsse
Ihr Sportklub
```

Second reminder (30+ days after first):
```
Sehr geehrte(r) [Name],

Sie haben den ersten Mahnbrief nicht beantwortet. Der offene Betrag beträgt nun [amount + 10] CHF.
Bitte überweisen Sie den Betrag sofort.

Freundliche Grüsse
Ihr Sportklub
```

## 9. Summary Format

Written to `<output_dir>/summary.txt`:
```
Jahresbericht 2026
==================

Einnahmen nach Kategorie:
  Erwachsene: XXX CHF
  Kinder/Jugendliche: XXX CHF
  Studierende: XXX CHF
  Pensionierte: XXX CHF
  Gesamt: XXX CHF

Offene Beträge: XXX CHF

Unmatched Payments:
  - [payment details]
```

## 10. Atomic Writes

All output files are written using atomic writes: write to a temporary file first, then rename to the final path. This ensures data integrity.

## 11. Developer Ownership

| Developer | Modules |
|-----------|---------|
| dev-a | `run.sh`, `kasse/cli.py`, `kasse/storage.py` |
| dev-b | `kasse/fees.py` |
| dev-c | `kasse/matching.py`, `kasse/reminders.py`, `kasse/report.py` |
| ARCHITECT | `DESIGN.md`, `kasse/models.py`, `kasse/__init__.py` |
