# DESIGN.md - Club Fee Calculator

## Architecture Overview

The program is organized into a Python package `kasse/` with a shell entry point `run.sh`.
Three developers work in parallel on separate modules. All shared data structures are
defined in `kasse/models.py` and imported by every module that needs them.

## Module Ownership

### dev-a: run.sh, kasse/cli.py, kasse/storage.py
- **run.sh**: Shell script that invokes the Python entry point with three positional arguments.
- **kasse/cli.py**: CLI entry point. Parses arguments, calls the pipeline, writes outputs.
- **kasse/storage.py**: Reads CSV input files (members.csv, bank.csv) and writes output files (owed.csv, letters, report). Handles atomic writes for data safety.

### dev-b: kasse/fees.py
- Computes what each member/family owes based on fee rules (category, age, late joiner, family cap).

### dev-c: kasse/matching.py, kasse/reminders.py, kasse/report.py
- **kasse/matching.py**: Matches bank payments to members/families.
- **kasse/reminders.py**: Generates reminder letters (first and second).
- **kasse/report.py**: Produces the yearly summary report.

## Module Dependency Graph

```
run.sh --> kasse/cli.py
    --> kasse/storage.py (read input, write output)
    --> kasse/models.py (shared data classes)
    --> kasse/fees.py (compute owed amounts)
    --> kasse/matching.py (match payments)
    --> kasse/reminders.py (generate letters)
    --> kasse/report.py (yearly summary)
```

## Shared Data Classes (kasse/models.py)

```python
from dataclasses import dataclass
from datetime import date
from typing import Optional

@dataclass
class Member:
    """A club member."""
    member_id: str
    name: str
    birth_date: date
    address: str
    email: str
    joined: date
    family_id: Optional[str]  # None if not in a family
    status: str  # 'regular', 'student', 'pensioner', 'honorary'

@dataclass
class Payment:
    """A bank payment."""
    date: date
    amount: float
    sender: str
    reference: str

@dataclass
class FeeInfo:
    """Computed fee information for a member."""
    member_id: str
    base_fee: float       # Individual fee before family cap
    family_id: Optional[str]
    is_in_family: bool

@dataclass
class MatchedPayment:
    """A payment matched to a member or family."""
    payment: Payment
    member_ids: list[str]  # One or more member IDs (empty for unmatched)
    family_id: Optional[str]
    is_unmatched: bool
```

## Function Signatures

### kasse/storage.py (dev-a)

```python
def read_members(path: str) -> list[Member]:
    """Read members.csv and return a list of Member objects.

    Args:
        path: Path to the members CSV file.
    Returns:
        List of Member dataclass instances.
    Raises:
        ValueError if required columns are missing or data is invalid.
    """

def read_payments(path: str) -> list[Payment]:
    """Read bank.csv and return a list of Payment objects.

    Args:
        path: Path to the bank CSV file.
    Returns:
        List of Payment dataclass instances.
    Raises:
        ValueError if required columns are missing or data is invalid.
    """

def write_owed_csv(path: str, owed: dict[str, float]) -> None:
    """Write owed.csv with member_id,amount for members who still owe money.

    Args:
        path: Output path for owed.csv.
        owed: Mapping of member_id to amount owed (positive values only).
    """

def write_reminder_letter(path: str, member_id: str, name: str, amount: float, reminder_number: int, due_date: date) -> None:
    """Write a single reminder letter as a text file.

    Args:
        path: Output path for the letter file.
        member_id: The member's ID.
        name: The member's name.
        amount: Amount owed.
        reminder_number: 1 for first reminder, 2 for second.
        due_date: Deadline date.
    """

def write_summary_report(path: str, report_data: dict) -> None:
    """Write the yearly summary report as a text file.

    Args:
        path: Output path for the summary report.
        report_data: Dict with keys: income_by_category, outstanding_balance, unmatched_payments.
    """
```

### kasse/fees.py (dev-b)

```python
from kasse.models import Member, FeeInfo

def compute_individual_fee(member: Member, current_year: int) -> float:
    """Compute the individual fee for a member.

    Rules:
    - Honorary: 0
    - Student/Pensioner: 80 (40 if joined >= July 1 of current_year)
    - Regular under 18: 60 (30 if joined >= July 1)
    - Regular 18+: 120 (60 if joined >= July 1)

    Args:
        member: The member to compute the fee for.
        current_year: The year for which to compute the fee.
    Returns:
        The individual fee as a float.
    """

def compute_family_cap(family_members: list[Member], current_year: int) -> tuple[float, list[FeeInfo]]:
    """Compute the family fee with the 260 cap.

    Args:
        family_members: List of Member objects in the same family.
        current_year: The year for which to compute the fee.
    Returns:
        A tuple of (family_total_fee, list of FeeInfo for each member).
        family_total_fee is capped at 260.
    """

def compute_all_fees(members: list[Member], current_year: int) -> dict[str, float]:
    """Compute the final owed amount for each member after family cap.

    Args:
        members: All members.
        current_year: The current year.
    Returns:
        Mapping of member_id to the amount each member owes.
    """
```

### kasse/matching.py (dev-c)

```python
from kasse.models import Member, Payment, MatchedPayment

def match_payments(payments: list[Payment], members: list[Member]) -> list[MatchedPayment]:
    """Match bank payments to members or families.

    Matching priority:
    1. Member ID in reference
    2. Family name in reference
    3. Fuzzy name match on sender

    Args:
        payments: List of Payment objects from bank.csv.
        members: List of Member objects from members.csv.
    Returns:
        List of MatchedPayment objects.
    """

def get_member_payments(member_id: str, matched: list[MatchedPayment]) -> list[Payment]:
    """Get all payments matched to a specific member.

    Args:
        member_id: The member's ID.
        matched: List of MatchedPayment from match_payments.
    Returns:
        List of Payment objects for this member.
    """

def get_family_payments(family_id: str, matched: list[MatchedPayment]) -> list[Payment]:
    """Get all payments matched to a specific family.

    Args:
        family_id: The family ID.
        matched: List of MatchedPayment from match_payments.
    Returns:
        List of Payment objects for this family.
    """

def get_unmatched_payments(matched: list[MatchedPayment]) -> list[Payment]:
    """Get all payments that could not be matched.

    Args:
        matched: List of MatchedPayment from match_payments.
    Returns:
        List of unmatched Payment objects.
    """
```

### kasse/reminders.py (dev-c)

```python
from datetime import date
from kasse.models import Member

def generate_reminders(owed: dict[str, float], members: list[Member],
                       first_reminder_date: date, output_dir: str) -> list[str]:
    """Generate reminder letters for members who owe money.

    Generates first reminder letters for all members who owe money.
    For the purpose of this spec, all members who owe money get a first reminder.

    Args:
        owed: Mapping of member_id to amount owed.
        members: List of all members.
        first_reminder_date: The date of the first reminder.
        output_dir: Directory to write letter files.
    Returns:
        List of paths to generated letter files.
    """

def generate_second_reminders(owed: dict[str, float], members: list[Member],
                               first_reminder_date: date, output_dir: str) -> list[str]:
    """Generate second reminder letters with a 10 CHF fee for members who haven't paid.

    Args:
        owed: Mapping of member_id to amount owed (including the 10 CHF fee).
        members: List of all members.
        first_reminder_date: The date of the first reminder.
        output_dir: Directory to write letter files.
    Returns:
        List of paths to generated letter files.
    """
```

### kasse/report.py (dev-c)

```python
from kasse.models import MatchedPayment, Payment

def generate_yearly_summary(owed: dict[str, float], matched: list[MatchedPayment],
                            members: list[Member], output_dir: str) -> str:
    """Generate the yearly summary report.

    Includes:
    - Income per category (adult, child, student, pensioner, family)
    - Outstanding balance
    - List of unmatched payments

    Args:
        owed: Mapping of member_id to amount owed.
        matched: List of MatchedPayment from matching.
        members: List of all members.
        output_dir: Directory to write the report.
    Returns:
        Path to the generated report file.
    """
```

### kasse/cli.py (dev-a)

```python
import sys
from datetime import date
from kasse.storage import read_members, read_payments, write_owed_csv
from kasse.fees import compute_all_fees
from kasse.matching import match_payments
from kasse.reminders import generate_reminders
from kasse.report import generate_yearly_summary

def main(members_path: str, bank_path: str, output_dir: str) -> None:
    """Main entry point for the club fee calculator.

    Args:
        members_path: Path to members.csv.
        bank_path: Path to bank.csv.
        output_dir: Directory for output files.
    """
```

### run.sh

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

python -m kasse.cli "$MEMBERS_CSV" "$BANK_CSV" "$OUTPUT_DIR"
```

## Data Flow

1. **run.sh** calls `python -m kasse.cli <members.csv> <bank.csv> <output_dir>`
2. **cli.py** calls `storage.read_members()` and `storage.read_payments()` to load data
3. **cli.py** calls `fees.compute_all_fees()` to compute what each member owes
4. **cli.py** calls `matching.match_payments()` to match bank payments
5. **cli.py** updates owed amounts based on payments
6. **cli.py** calls `storage.write_owed_csv()` to write owed.csv
7. **cli.py** calls `reminders.generate_reminders()` to generate reminder letters
8. **cli.py** calls `report.generate_yearly_summary()` to generate the yearly summary

## Module Call Graph

```
cli.py
  |-- storage.py (read_members, read_payments, write_owed_csv, write_reminder_letter, write_summary_report)
  |-- fees.py (compute_all_fees, compute_individual_fee, compute_family_cap)
  |-- matching.py (match_payments, get_member_payments, get_family_payments, get_unmatched_payments)
  |-- reminders.py (generate_reminders, generate_second_reminders)
  |-- report.py (generate_yearly_summary)

All modules import from models.py (Member, Payment, FeeInfo, MatchedPayment)
```
