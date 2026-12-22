# DESIGN.md – Sports Club Fee Management System

## Overview

This document describes the architecture for a program that manages a sports club's member fees, bank payments, and generates reports. The program reads `members.csv` and `bank.csv`, calculates what each member owes, and produces `owed.csv` and other outputs (reminder letters, yearly summary).

## Module Structure

```
kasse/
├── __init__.py        # Package init – exports shared types
├── models.py          # Shared data classes (Member, BankPayment, FamilySummary)
├── cli.py             # Command-line entry point (dev-a)
├── storage.py         # CSV reading / writing, data integrity (dev-a)
├── fees.py            # Fee calculation per member (dev-b)
├── matching.py        # Bank payment matching to members/families (dev-c)
├── reminders.py       # Reminder letter generation (dev-c)
└── report.py          # Yearly summary report (dev-c)
```

## Data Flow

```
storage.py (read CSVs)
    ↓
models.py (data classes)
    ↓
fees.py (calculate what each member owes)
    ↓
matching.py (match bank payments to members/families)
    ↓
report.py (generate yearly summary)
reminders.py (generate reminder letters)
    ↓
cli.py (orchestrate, write owed.csv and other outputs)
    ↓
storage.py (write output files)
```

## Module Responsibilities

### kasse/models.py – Shared Data Classes

Defines the core data structures used across all modules.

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
    family_id: str  # empty string if no family
    status: str       # 'regular', 'pensioner', 'student', 'honorary'

    # Derived / computed fields (set after calculation)
    base_fee: float = 0.0
    individual_fee: float = 0.0
    capped_fee: float = 0.0
    amount_paid: float = 0.0
    amount_owed: float = 0.0

@dataclass
class BankPayment:
    """Represents a bank payment record."""
    date: date
    amount: float
    sender: str
    reference: str

    # Derived field (set after matching)
    matched_member_ids: Optional[list[str]] = None  # list of member IDs or None if unmatched
    matched_amount: float = 0.0

@dataclass
class FamilySummary:
    """Holds computed data for a family group."""
    family_id: str
    member_ids: list[str]
    individual_fees: list[float]  # individual_fee for each member
    total_individual_fees: float  # sum of individual fees
    capped_total: float           # min(total_individual_fees, 260)
    payments: float = 0.0         # total payments matched to this family

@dataclass
class UnmatchedPayment:
    """Represents a payment that could not be matched."""
    date: date
    amount: float
    sender: str
    reference: str
```

### kasse/storage.py – CSV I/O (dev-a)

Handles reading input CSVs and writing output CSVs. Ensures data integrity by writing to temp files first.

```python
import pandas as pd
from kasse.models import Member, BankPayment

def read_members(path: str) -> list[Member]:
    """Read members.csv and return a list of Member objects.
    
    Args:
        path: Path to the members CSV file.
    
    Returns:
        List of Member objects.
    """
    ...

def read_bank_payments(path: str) -> list[BankPayment]:
    """Read bank.csv and return a list of BankPayment objects.
    
    Args:
        path: Path to the bank CSV file.
    
    Returns:
        List of BankPayment objects.
    """
    ...

def write_owed_csv(path: str, owed_data: list[tuple[str, float]]) -> None:
    """Write owed.csv to the given path.
    
    Args:
        path: Output path for owed.csv.
        owed_data: List of (member_id, amount) tuples for members who owe money.
    """
    ...

def write_reminder_letter(path: str, member: Member, amount_owed: float, reminder_number: int = 1) -> None:
    """Write a reminder letter for a member.
    
    Args:
        path: Output path for the reminder letter.
        member: The Member object for whom the reminder is generated.
        amount_owed: The amount the member owes.
        reminder_number: 1 for first reminder, 2 for second (with fee).
    """
    ...

def write_summary_report(path: str, summary_data: dict) -> None:
    """Write the yearly summary report.
    
    Args:
        path: Output path for the summary report.
        summary_data: Dictionary with summary information.
    """
    ...
```

### kasse/fees.py – Fee Calculation (dev-b)

Calculates what each member and family owes for the year.

```python
from datetime import date
from kasse.models import Member, FamilySummary

def calculate_base_fee(member: Member, current_year: int) -> float:
    """Calculate the base fee for a member based on their status and age.
    
    Args:
        member: The Member object.
        current_year: The year for which fees are calculated.
    
    Returns:
        The base fee as a float.
    """
    ...

def apply_late_join_discount(member: Member, base_fee: float, current_year: int) -> float:
    """Apply the late-join discount: half fee if joined after June 30.
    
    Args:
        member: The Member object.
        base_fee: The base fee before discount.
        current_year: The year for which fees are calculated.
    
    Returns:
        The fee after late-join discount (if applicable).
    """
    ...

def calculate_family_cap(family_members: list[Member], current_year: int) -> FamilySummary:
    """Calculate the family cap for a group of family members.
    
    The total fee for a family is capped at 260. If the sum of individual
    fees exceeds 260, the cap is distributed proportionally.
    
    Args:
        family_members: List of Member objects sharing the same family_id.
        current_year: The year for which fees are calculated.
    
    Returns:
        A FamilySummary with computed individual fees, capped total, etc.
    """
    ...

def compute_all_fees(members: list[Member], current_year: int) -> list[Member]:
    """Compute fees for all members, including family caps.
    
    This is the main entry point for fee calculation. It processes
    all members, applies category rules, age rules, late-join discounts,
    and family caps.
    
    Args:
        members: List of all Member objects.
        current_year: The year for which fees are calculated.
    
    Returns:
        The same list of Member objects, with base_fee, individual_fee,
        and capped_fee fields populated.
    """
    ...
```

### kasse/matching.py – Payment Matching (dev-c)

Matches bank payments to members or families.

```python
import re
from kasse.models import Member, BankPayment, UnmatchedPayment

def extract_member_id(reference: str, sender: str) -> list[str]:
    """Extract member IDs (M\d{3}) from reference and sender fields.
    
    Args:
        reference: The reference text from the bank payment.
        sender: The sender name from the bank payment.
    
    Returns:
        List of member IDs found.
    """
    ...

def normalize_name(name: str) -> str:
    """Normalize a name for matching purposes.
    
    - Lowercases the name
    - Removes titles (Hr., Fr., Dr., etc.)
    - Handles reversed name order ("Baumann Kevin" -> "Kevin Baumann")
    - Handles umlauts (Müller -> Mueller for fuzzy matching)
    
    Args:
        name: The raw name string.
    
    Returns:
        The normalized name.
    """
    ...

def find_member_by_name(members: list[Member], sender: str, reference: str) -> list[str]:
    """Find member(s) by matching sender name against member names.
    
    Handles abbreviations, reversed names, misspellings, and titles.
    
    Args:
        members: List of all Member objects.
        sender: The sender name from the bank payment.
        reference: The reference text from the bank payment.
    
    Returns:
        List of member IDs that match.
    """
    ...

def find_family_by_reference(members: list[Member], reference: str) -> list[str]:
    """Find family members by matching family name in reference.
    
    Looks for patterns like "Familie Huber", "Familie Steiner", etc.
    
    Args:
        members: List of all Member objects.
        reference: The reference text from the bank payment.
    
    Returns:
        List of member IDs belonging to the matched family.
    """
    ...

def match_payment(payment: BankPayment, members: list[Member]) -> BankPayment:
    """Match a single bank payment to member(s) or mark as unmatched.
    
    Matching priority:
    1. Member ID in reference or sender
    2. Sender name match
    3. Family name in reference
    4. Unmatched
    
    Args:
        payment: The BankPayment object.
        members: List of all Member objects.
    
    Returns:
        The BankPayment object with matched_member_ids and matched_amount set.
    """
    ...

def match_all_payments(payments: list[BankPayment], members: list[Member]) -> tuple[list[BankPayment], list[UnmatchedPayment]]:
    """Match all bank payments to members/families.
    
    Args:
        payments: List of all BankPayment objects.
        members: List of all Member objects.
    
    Returns:
        Tuple of (matched_payments, unmatched_payments).
    """
    ...

def distribute_family_payment(payment: BankPayment, family_members: list[Member], 
                               family_capped_fees: list[float]) -> dict[str, float]:
    """Distribute a family payment proportionally among family members.
    
    Args:
        payment: The matched BankPayment for the family.
        family_members: List of Member objects in the family.
        family_capped_fees: List of capped_fee for each family member.
    
    Returns:
        Dictionary mapping member_id to the amount distributed to that member.
    """
    ...
```

### kasse/reminders.py – Reminder Letters (dev-c)

Generates friendly reminder letters for members who owe money.

```python
from kasse.models import Member

def generate_reminder_letter(member: Member, amount_owed: float, 
                              reminder_number: int = 1, current_date: str = "") -> str:
    """Generate the content of a reminder letter for a member.
    
    Args:
        member: The Member object.
        amount_owed: The amount the member owes.
        reminder_number: 1 for first reminder, 2 for second (adds 10 fee).
        current_date: Current date as string for the letter date.
    
    Returns:
        The reminder letter as a string.
    """
    ...

def generate_all_reminders(members_with_debt: list[Member], output_dir: str, 
                            reminder_number: int = 1) -> list[str]:
    """Generate reminder letters for all members who owe money.
    
    Args:
        members_with_debt: List of Member objects who still owe money.
        output_dir: Directory where reminder letters will be written.
        reminder_number: 1 for first, 2 for second reminder.
    
    Returns:
        List of paths to the generated reminder letter files.
    """
    ...
```

### kasse/report.py – Yearly Summary (dev-c)

Generates a yearly summary report with income per category, total owed, and unmatched payments.

```python
from kasse.models import Member, BankPayment, UnmatchedPayment

def compute_income_by_category(members: list[Member], matched_payments: list[BankPayment]) -> dict[str, float]:
    """Compute total income received per member category.
    
    Args:
        members: List of all Member objects.
        matched_payments: List of matched BankPayment objects.
    
    Returns:
        Dictionary mapping category (e.g., 'regular', 'pensioner') to total income.
    """
    ...

def compute_total_owed(members: list[Member]) -> float:
    """Compute the total amount still owed by all members.
    
    Args:
        members: List of all Member objects.
    
    Returns:
        Total amount owed.
    """
    ...

def compute_total_expected(members: list[Member]) -> float:
    """Compute the total amount that should be received (from all members).
    
    Args:
        members: List of all Member objects.
    
    Returns:
        Total expected amount.
    """
    ...

def generate_summary_report(members: list[Member], matched_payments: list[BankPayment], 
                             unmatched_payments: list[UnmatchedPayment], 
                             current_year: int) -> dict:
    """Generate the complete yearly summary report data.
    
    Args:
        members: List of all Member objects.
        matched_payments: List of matched BankPayment objects.
        unmatched_payments: List of unmatched payment records.
        current_year: The year for the report.
    
    Returns:
        Dictionary with keys:
            - 'income_by_category': dict[str, float]
            - 'total_expected': float
            - 'total_received': float
            - 'total_owed': float
            - 'unmatched_payments': list[UnmatchedPayment]
            - 'members_count': int
    """
    ...
```

### kasse/cli.py – Command-Line Entry Point (dev-a)

Orchestrates the entire workflow: reads inputs, calls fees/matching/report/reminders, writes outputs.

```python
import argparse
import os
from kasse.models import Member, BankPayment, UnmatchedPayment
from kasse.storage import read_members, read_bank_payments, write_owed_csv, write_reminder_letter, write_summary_report
from kasse.fees import compute_all_fees
from kasse.matching import match_all_payments, distribute_family_payment
from kasse.report import generate_summary_report
from kasse.reminders import generate_all_reminders

def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(description='Sports Club Fee Management System')
    parser.add_argument('members_csv', help='Path to members CSV file')
    parser.add_argument('bank_csv', help='Path to bank payments CSV file')
    parser.add_argument('output_dir', help='Directory for output files')
    args = parser.parse_args()
    
    # Create output directory if it doesn't exist
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Step 1: Read data
    members: list[Member] = read_members(args.members_csv)
    payments: list[BankPayment] = read_bank_payments(args.bank_csv)
    
    # Step 2: Determine current year from data
    current_year = determine_current_year(payments, members)
    
    # Step 3: Calculate fees
    members = compute_all_fees(members, current_year)
    
    # Step 4: Match payments
    matched_payments, unmatched_payments = match_all_payments(payments, members)
    
    # Step 5: Apply payments to members
    apply_payments(members, matched_payments)
    
    # Step 6: Calculate final owed amounts
    calculate_owed_amounts(members)
    
    # Step 7: Write owed.csv
    owed_data = [(m.member_id, round(m.amount_owed, 2)) for m in members if m.amount_owed > 0]
    owed_data.sort(key=lambda x: x[0])
    write_owed_csv(os.path.join(args.output_dir, 'owed.csv'), owed_data)
    
    # Step 8: Generate reminder letters
    generate_all_reminders([m for m in members if m.amount_owed > 0], args.output_dir)
    
    # Step 9: Generate yearly summary
    summary = generate_summary_report(members, matched_payments, unmatched_payments, current_year)
    write_summary_report(os.path.join(args.output_dir, 'summary.txt'), summary)

def determine_current_year(payments: list[BankPayment], members: list[Member]) -> int:
    """Determine the current year from the data (uses bank payment dates)."""
    ...

def apply_payments(members: list[Member], matched_payments: list[BankPayment]) -> None:
    """Apply matched payments to member accounts."""
    ...

def calculate_owed_amounts(members: list[Member]) -> None:
    """Calculate final owed amounts for all members."""
    ...

if __name__ == '__main__':
    main()
```

## Module Call Graph

```
cli.py
├── storage.py (read_members, read_bank_payments)
├── fees.py (compute_all_fees)
├── matching.py (match_all_payments)
│   └── uses models.py types
├── report.py (generate_summary_report)
├── reminders.py (generate_all_reminders)
└── storage.py (write_owed_csv, write_reminder_letter, write_summary_report)
```

## Shared Types in models.py

All modules import from `kasse.models`:
- `Member` – core member data with computed fee fields
- `BankPayment` – bank payment data with matching results
- `FamilySummary` – computed family-level data
- `UnmatchedPayment` – unmatched payment records

## Data Integrity

- All output files are written to temporary files first, then moved to the final location.
- The `write_owed_csv` and other write functions in `storage.py` handle this.

## Assumptions

1. Current year is 2026, derived from bank payment dates.
2. Half-fee applies to base fee, not family-capped amount.
3. Family cap (260) is distributed proportionally among family members.
4. Overpayments are not refunded and don't carry over.
5. Reminder system is separate from initial owed calculation.
6. No second reminder fee applies to the initial owed.csv.
7. "After June 30" means strictly after June 30 (July 1 onwards).
8. Age is determined by birth_date relative to current year (under 18 as of Dec 31).
