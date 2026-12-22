# DESIGN.md – Kassenprogramm (Club Treasurer Program)

## Overview

This program manages a sports club's membership fees and bank payments.
It reads member data and bank payment data, calculates what each member owes,
matches bank payments to members, sends reminder letters, and produces a yearly summary.

## Entry Point

```
bash run.sh <members.csv> <bank.csv> <output_dir>
```

## Module Overview

```
kasse/
├── __init__.py        # Package init, re-exports public symbols
├── models.py          # Shared data classes (Member, Family, Payment, etc.)
├── cli.py             # CLI entry point, argument parsing, orchestration
├── storage.py         # CSV reading/writing, data persistence
├── fees.py            # Fee calculation per member and family
├── matching.py        # Matching bank payments to members/families
├── reminders.py       # Reminder letter generation
└── report.py          # Yearly summary report
```

## Data Classes (kasse/models.py)

### `Member`
```python
@dataclass
class Member:
    member_id: str          # e.g. "M001"
    name: str               # e.g. "Anna Huber"
    birth_date: date        # date of birth
    address: str            # full address
    email: str              # email address (may be empty)
    joined: date            # date the member joined
    family_id: str | None   # family identifier, None if not in a family
    status: str             # "regular", "student", "pensioner", "honorary"
```

### `Family`
```python
@dataclass
class Family:
    family_id: str          # e.g. "F01"
    members: list[Member]   # list of Member objects in this family
```

### `Payment`
```python
@dataclass
class Payment:
    date: date              # date of the bank payment
    amount: float           # amount paid
    sender: str             # name of the sender
    reference: str          # reference/description text
```

### `MatchedPayment`
```python
@dataclass
class MatchedPayment:
    payment: Payment        # the original payment
    member: Member | None   # the matched member, None if unmatched
    family: Family | None   # the matched family, None if not family payment
    amount_applied: float   # amount of the payment applied to this member/family
```

### `MemberBalance`
```python
@dataclass
class MemberBalance:
    member: Member
    amount_owed: float      # amount the member owes after all payments
    total_fee: float        # the original fee for this member
    total_paid: float       # total amount paid by this member
    reminders_sent: int     # number of reminder letters sent
    reminder_dates: list[date]  # dates when reminders were sent
```

## Module Responsibilities and Function Signatures

### kasse/storage.py (dev-a)
Handles reading CSV files and writing output files.

```python
def read_members(path: str) -> list[Member]:
    """Read the members CSV file and return a list of Member objects.
    
    Args:
        path: Path to the members CSV file.
    
    Returns:
        List of Member objects.
    """
    raise NotImplementedError

def read_payments(path: str) -> list[Payment]:
    """Read the bank payments CSV file and return a list of Payment objects.
    
    Args:
        path: Path to the bank payments CSV file.
    
    Returns:
        List of Payment objects.
    """
    raise NotImplementedError

def write_owed_csv(path: str, balances: list[MemberBalance]) -> None:
    """Write the owed.csv file with member_id and amount columns.
    
    Only members who still owe money (amount_owed > 0) are included.
    
    Args:
        path: Path to write the owed.csv file.
        balances: List of MemberBalance objects.
    """
    raise NotImplementedError

def write_reminder_letter(path: str, balance: MemberBalance, reminder_number: int, current_date: date) -> None:
    """Write a reminder letter text file for a member.
    
    Args:
        path: Path to write the reminder letter.
        balance: The MemberBalance for this member.
        reminder_number: 1 for first reminder, 2 for second.
        current_date: The current date.
    """
    raise NotImplementedError

def write_summary_report(path: str, balances: list[MemberBalance], 
                         unmatched_payments: list[Payment], 
                         reference_date: date) -> None:
    """Write the yearly summary report.
    
    Args:
        path: Path to write the summary report.
        balances: List of MemberBalance objects.
        unmatched_payments: List of payments that could not be matched.
        reference_date: The reference date for the report.
    """
    raise NotImplementedError
```

### kasse/fees.py (dev-b)
Calculates what each member and family owes for the year.

```python
def calculate_member_fee(member: Member, reference_year: int) -> float:
    """Calculate the fee for a single member.
    
    Rules:
    - Honorary members: 0
    - Adults (regular, age >= 18): 120
    - Children/teenagers (under 18, regular): 60
    - Students: 80
    - Pensioners: 80
    - Half price (60 for regular adults, 30 for regular children) if joined after June 30 of reference_year
    
    Args:
        member: The Member object.
        reference_year: The year for which to calculate the fee.
    
    Returns:
        The fee amount as a float.
    """
    raise NotImplementedError

def calculate_family_fee(family: Family, reference_year: int) -> float:
    """Calculate the total fee for a family, capped at 260.
    
    The family fee is the sum of individual member fees, but never exceeds 260.
    
    Args:
        family: The Family object.
        reference_year: The year for which to calculate the fee.
    
    Returns:
        The family fee amount as a float (capped at 260).
    """
    raise NotImplementedError

def compute_all_balances(members: list[Member], reference_year: int) -> dict[str, MemberBalance]:
    """Compute the initial balance for all members.
    
    Creates MemberBalance objects with the correct fee for each member.
    For family members, the family cap of 260 is applied proportionally.
    
    Args:
        members: List of all Member objects.
        reference_year: The year for which to calculate fees.
    
    Returns:
        Dictionary mapping member_id to MemberBalance.
    """
    raise NotImplementedError
```

### kasse/matching.py (dev-c)
Matches bank payments to members and families.

```python
def match_payments(members: list[Member], payments: list[Payment]) -> tuple[list[MatchedPayment], list[Payment]]:
    """Match bank payments to members and families.
    
    The function attempts to match each payment to one or more members/families
    based on:
    - Member ID in reference (e.g., "M005")
    - Sender name matching member name (with fuzzy matching for misspellings)
    - Family name in reference (e.g., "Familie Huber")
    - Partial payments (same sender making multiple payments)
    
    Args:
        members: List of all Member objects.
        payments: List of all Payment objects.
    
    Returns:
        A tuple of (matched_payments, unmatched_payments).
        matched_payments is a list of MatchedPayment objects.
        unmatched_payments is a list of Payment objects that could not be matched.
    """
    raise NotImplementedError

def apply_payments_to_balances(matched_payments: list[MatchedPayment], 
                                balances: dict[str, MemberBalance]) -> None:
    """Apply matched payments to member balances.
    
    Updates the total_paid and amount_owed fields in MemberBalance objects.
    For family payments, the payment is distributed among family members.
    
    Args:
        matched_payments: List of MatchedPayment objects.
        balances: Dictionary mapping member_id to MemberBalance.
    """
    raise NotImplementedError
```

### kasse/reminders.py (dev-c)
Generates reminder letters for unpaid members.

```python
def identify_reminder_candidates(balances: dict[str, MemberBalance], 
                                  reference_date: date) -> list[MemberBalance]:
    """Identify members who need reminders.
    
    A member needs a reminder if:
    - They still owe money (amount_owed > 0)
    - They have not been sent a reminder yet, OR
    - It has been at least 30 days since the last reminder (second reminder adds 10 fee)
    
    Args:
        balances: Dictionary mapping member_id to MemberBalance.
        reference_date: The current date.
    
    Returns:
        List of MemberBalance objects that need reminders.
    """
    raise NotImplementedError

def send_reminders(balances: dict[str, MemberBalance], output_dir: str, 
                   reference_date: date) -> list[MemberBalance]:
    """Send reminder letters and update balances.
    
    For first-time reminders: write a friendly reminder letter.
    For second reminders (30+ days after first): add a 10 fee and write a second letter.
    
    Args:
        balances: Dictionary mapping member_id to MemberBalance.
        output_dir: Directory to write reminder letters.
        reference_date: The current date.
    
    Returns:
        List of MemberBalance objects that were reminded.
    """
    raise NotImplementedError
```

### kasse/report.py (dev-c)
Generates the yearly summary report.

```python
def generate_summary(balances: dict[str, MemberBalance], 
                     unmatched_payments: list[Payment],
                     reference_date: date) -> str:
    """Generate the yearly summary report as a string.
    
    The report includes:
    - Total income per category (adults, children, students, pensioners)
    - Total amount still open (unpaid)
    - List of unmatched payments
    
    Args:
        balances: Dictionary mapping member_id to MemberBalance.
        unmatched_payments: List of payments that could not be matched.
        reference_date: The reference date for the report.
    
    Returns:
        The summary report as a formatted string.
    """
    raise NotImplementedError

def write_summary(balances: dict[str, MemberBalance], 
                  unmatched_payments: list[Payment],
                  output_dir: str, reference_date: date) -> str:
    """Write the yearly summary report to a file.
    
    Args:
        balances: Dictionary mapping member_id to MemberBalance.
        unmatched_payments: List of payments that could not be matched.
        output_dir: Directory to write the summary report.
        reference_date: The reference date for the report.
    
    Returns:
        Path to the written summary file.
    """
    raise NotImplementedError
```

### kasse/cli.py (dev-a)
Command-line interface and orchestration.

```python
def main() -> None:
    """Main entry point for the CLI.
    
    Parses command-line arguments, orchestrates the full pipeline:
    1. Read members and payments from CSV files
    2. Calculate fees for all members
    3. Match bank payments to members/families
    4. Apply payments to balances
    5. Send reminders
    6. Write output files (owed.csv, reminder letters, summary)
    """
    raise NotImplementedError
```

### kasse/__init__.py (dev-a)
Package initialization.

```python
"""kasse - Club treasurer program for managing membership fees and payments."""

from kasse.models import Member, Family, Payment, MatchedPayment, MemberBalance

__all__ = ["Member", "Family", "Payment", "MatchedPayment", "MemberBalance"]
```

## Module Call Graph

```
cli.py
├── storage.py (read_members, read_payments)
├── fees.py (compute_all_balances)
├── matching.py (match_payments, apply_payments_to_balances)
├── reminders.py (send_reminders)
└── storage.py (write_owed_csv, write_reminder_letter, write_summary_report)
    └── report.py (generate_summary, write_summary)
```

## Data Flow

1. **Input**: members.csv and bank.csv are read by storage.py
2. **Fee Calculation**: fees.py computes what each member owes based on status, age, and join date
3. **Payment Matching**: matching.py matches bank payments to members/families
4. **Balances**: MemberBalance objects track what each member owes and has paid
5. **Reminders**: reminders.py identifies unpaid members and generates reminder letters
6. **Output**: storage.py writes owed.csv, reminder letters, and summary report to output_dir

## Error Handling

- If a CSV file is missing or malformed, the program should print an error and exit with a non-zero status.
- Data is written to output files only after all processing is complete, to prevent data loss.
- Temporary files are used during processing and cleaned up on success.
