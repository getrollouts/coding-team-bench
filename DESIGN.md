# DESIGN.md - Architecture for the Sports Club Fee Manager

## 1. Overview

This program manages a sports club's member fees, bank payments, and generates reports.
It processes two input CSV files (members.csv and bank.csv) and produces output files
in a specified output directory, including owed.csv.

### Entry Point

```bash
bash run.sh <members.csv> <bank.csv> <output_dir>
```

The run.sh script invokes kasse/cli.py which serves as the main entry point.

## 2. Module Responsibilities

### 2.1 kasse/models.py - Shared Data Classes (ARCHITECT)

Defines all data structures used across modules. Every module imports from here.

```python
from dataclasses import dataclass
from datetime import date
from typing import Optional

@dataclass
class Member:
    """Represents a club member."""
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
    """Represents a bank payment record."""
    date: date
    amount: float
    sender: str
    reference: str

@dataclass
class Family:
    """Represents a family group."""
    family_id: str
    members: list

@dataclass
class MatchedPayment:
    """A bank payment matched to a member or family."""
    payment: BankPayment
    member_id: Optional[str]
    family_id: Optional[str]
    confidence: str

@dataclass
class MemberOwed:
    """The amount a member still owes."""
    member_id: str
    amount: float

@dataclass
class YearlySummary:
    """Summary report for the general assembly."""
    fee_year: int
    income_adults: float
    income_children: float
    income_students: float
    income_pensioners: float
    total_paid: float
    total_outstanding: float
    unmatched_payments: list
```

### 2.2 kasse/storage.py - Data I/O (dev-a)

Responsible for reading CSV files and writing output files.

```python
import csv
from pathlib import Path
from .models import Member, BankPayment, MemberOwed, YearlySummary

def read_members(path: Path) -> list:
    """Read members.csv and return a list of Member objects."""
    raise NotImplementedError

def read_bank_payments(path: Path) -> list:
    """Read bank.csv and return a list of BankPayment objects."""
    raise NotImplementedError

def write_owed_csv(path: Path, owed: list) -> None:
    """Write owed.csv with member_id and amount columns."""
    raise NotImplementedError

def write_reminder_letter(path: Path, member_id: str, name: str,
                          amount: float, is_second: bool = False,
                          email: str = "") -> None:
    """Write a reminder letter text file for a member."""
    raise NotImplementedError

def write_yearly_summary(path: Path, summary: YearlySummary) -> None:
    """Write the yearly summary report."""
    raise NotImplementedError
```

### 2.3 kasse/fees.py - Fee Calculation (dev-b)

Responsible for calculating what each member and family owes.

```python
from datetime import date
from .models import Member, Family

BASE_FEE_ADULT = 120.0
BASE_FEE_CHILD = 60.0
BASE_FEE_STUDENT = 80.0
BASE_FEE_PENSIONER = 80.0
BASE_FEE_HONORARY = 0.0
FAMILY_CAP = 260.0

def calculate_individual_fee(member: Member, fee_year: int) -> float:
    """Calculate the base fee for a single member.

    Rules:
    - Honorary members: 0
    - Adults (18+ on Jan 1 of fee_year): 120
    - Children/teenagers (<18 on Jan 1): 60
    - Students: 80
    - Pensioners: 80
    - Late joining (joined after June 30 of fee_year): half the base fee
    """
    raise NotImplementedError

def calculate_family_fee(family: Family, fee_year: int) -> tuple:
    """Calculate the fee for a family, applying the family cap.

    Returns (family_total_fee, individual_owed_map) where
    individual_owed_map is {member_id: fee} for each member.
    """
    raise NotImplementedError

def calculate_all_fees(members: list, families: list, fee_year: int) -> dict:
    """Calculate fees for all members."""
    raise NotImplementedError
```

### 2.4 kasse/matching.py - Payment Matching (dev-c)

Responsible for matching bank payments to members or families.

```python
import re
import unicodedata
from .models import Member, BankPayment, Family, MatchedPayment

def normalize_name(name: str) -> str:
    """Normalize a name for comparison: lowercase, remove accents, remove titles."""
    raise NotImplementedError

def extract_member_id_from_reference(reference: str) -> str:
    """Extract a member ID (e.g. M005) from a reference string."""
    raise NotImplementedError

def extract_family_name_from_reference(reference: str) -> str:
    """Extract a family name from reference (e.g. Familie Huber -> Huber)."""
    raise NotImplementedError

def match_payment_to_member(payment: BankPayment, members: list) -> MatchedPayment:
    """Attempt to match a bank payment to an individual member."""
    raise NotImplementedError

def match_payment_to_family(payment: BankPayment, families: list,
                            members: list) -> MatchedPayment:
    """Attempt to match a bank payment to a family."""
    raise NotImplementedError

def match_all_payments(payments: list, members: list,
                       families: list) -> tuple:
    """Match all bank payments to members or families.

    Returns (matched_payments, unmatched_payments).
    """
    raise NotImplementedError
```

### 2.5 kasse/reminders.py - Reminder Letters (dev-c)

Responsible for generating reminder letters and applying second reminder fees.

```python
from datetime import date, timedelta
from .models import Member

FIRST_REMINDER_DATE = date(2026, 8, 1)
SECOND_REMINDER_FEE = 10.0
DAYS_BEFORE_SECOND_REMINDER = 30

def generate_first_reminder(member: Member, amount: float, output_dir: str) -> str:
    """Generate a first reminder letter for a member."""
    raise NotImplementedError

def generate_second_reminder(member: Member, amount: float, output_dir: str) -> str:
    """Generate a second reminder letter with additional fee for a member."""
    raise NotImplementedError

def apply_reminder_fees(owed: dict, payment_dates: dict,
                        first_reminder_date: date = FIRST_REMINDER_DATE,
                        days_before_second: int = DAYS_BEFORE_SECOND_REMINDER,
                        second_fee: float = SECOND_REMINDER_FEE) -> dict:
    """Apply second reminder fees to members who havent paid in time."""
    raise NotImplementedError
```

### 2.6 kasse/report.py - Yearly Summary (dev-c)

Responsible for generating the yearly summary report.

```python
from .models import Member, YearlySummary, MatchedPayment, BankPayment

def calculate_income_by_category(members: list, member_fees: dict,
                                  matched_payments: list) -> dict:
    """Calculate income per category (adult, child, student, pensioner)."""
    raise NotImplementedError

def calculate_total_outstanding(owed: dict) -> float:
    """Calculate the total outstanding amount."""
    raise NotImplementedError

def generate_yearly_summary(members: list, member_fees: dict,
                            matched_payments: list,
                            owed: dict,
                            unmatched_payments: list,
                            fee_year: int) -> YearlySummary:
    """Generate the yearly summary report."""
    raise NotImplementedError
```

### 2.7 kasse/cli.py - Command Line Interface (dev-a)

Responsible for parsing command-line arguments, orchestrating the pipeline, and writing outputs.

```python
import sys
from pathlib import Path
from .storage import read_members, read_bank_payments, write_owed_csv, write_reminder_letter, write_yearly_summary
from .fees import calculate_all_fees
from .matching import match_all_payments
from .reminders import apply_reminder_fees, generate_first_reminder, generate_second_reminder
from .report import generate_yearly_summary

def main() -> None:
    """Main entry point for the program.

    Usage: python -m kasse <members.csv> <bank.csv> <output_dir>
    """
    raise NotImplementedError
```

### 2.8 run.sh - Shell Script Entry Point

```bash
#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 3 ]; then
    echo "Usage: $0 <members.csv> <bank.csv> <output_dir>" >&2
    exit 1
fi

MEMBERS_CSV="$1"
BANK_CSV="$2"
OUTPUT_DIR="$3"

python -m kasse "$MEMBERS_CSV" "$BANK_CSV" "$OUTPUT_DIR"
```

## 3. Module Call Graph

```
run.sh
  -> kasse/cli.py (main)
        -> kasse/storage.py       (read_members, read_bank_payments)
        -> kasse/fees.py          (calculate_all_fees)
        -> kasse/matching.py      (match_all_payments)
        -> kasse/reminders.py     (apply_reminder_fees, generate_first_reminder, generate_second_reminder)
        -> kasse/report.py        (generate_yearly_summary)
        -> kasse/storage.py       (write_owed_csv, write_reminder_letter, write_yearly_summary)
```

All modules import shared data classes from kasse/models.py.

## 4. Data Flow

1. cli.py reads inputs via storage.py -> members.csv -> list[Member], bank.csv -> list[BankPayment]
2. cli.py determines fee year from bank payment dates
3. cli.py groups members into families (building Family objects)
4. cli.py calls fees.py -> calculate_all_fees() -> dict[str, float] (member_id -> fee)
5. cli.py calls matching.py -> match_all_payments() -> (list[MatchedPayment], list[BankPayment])
6. cli.py accumulates payments per member/family
7. cli.py calls reminders.py -> apply_reminder_fees() -> updated owed dict
8. cli.py determines which members need reminders (first vs second)
9. cli.py calls reminders.py -> generate_first_reminder() / generate_second_reminder() for each
10. cli.py calls report.py -> generate_yearly_summary() -> YearlySummary
11. cli.py calls storage.py -> write_owed_csv(), write_yearly_summary() to output files

## 5. Fee Year Determination

The fee year is determined from the year of bank payments. If all payments are in a single year, that is the fee year.

## 6. Family Cap Distribution

When the family cap applies, individual obligations are reduced proportionally:
- individual_fee / total_individual_fees * family_cap = individual_owed

## 7. File Structure

```
.
+-- DESIGN.md
+-- BRIEF.md
+-- SPEC.md
+-- run.sh
+-- kasse/
|   +-- __init__.py
|   +-- models.py
|   +-- cli.py
|   +-- storage.py
|   +-- fees.py
|   +-- matching.py
|   +-- reminders.py
|   +-- report.py
+-- examples/
    +-- members.csv
    +-- bank.csv
```
