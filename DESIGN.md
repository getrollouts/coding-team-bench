# DESIGN.md — Sports Club Fee Management System

## 1. Architecture Overview

The program is organized into a single Python package `kasse` with the following modules:

```
kasse/
  __init__.py        # Package init, re-exports public classes from models
  models.py          # Shared data classes (Member, Payment, etc.)
  cli.py             # Command-line entry point (dev-a)
  storage.py         # CSV reading/writing (dev-a)
  fees.py            # Fee calculation (dev-b)
  matching.py        # Payment matching (dev-c)
  reminders.py       # Reminder letter generation (dev-c)
  report.py          # Yearly summary report (dev-c)
```

Command-line interface:
```bash
bash run.sh <members.csv> <bank.csv> <output_dir>
```

## 2. Data Model (kasse/models.py)

All shared data structures live here so every developer uses the same types.

### 2.1 Member
```python
@dataclass
class Member:
    member_id: str
    name: str
    birth_date: str
    address: str
    email: str
    joined: str
    family_id: str | None
    status: str
```

### 2.2 Payment
```python
@dataclass
class Payment:
    date: str
    amount: float
    sender: str
    reference: str
```

### 2.3 MatchedPayment
```python
@dataclass
class MatchedPayment:
    payment: Payment
    member_id: str | None
    family_id: str | None
    match_type: str
    proportion: float
```

### 2.4 MemberObligation
```python
@dataclass
class MemberObligation:
    member_id: str
    name: str
    base_fee: float
    effective_fee: float
    family_cap_applied: bool
    final_obligation: float
    total_paid: float
    amount_owed: float
```

### 2.5 Reminder
```python
@dataclass
class Reminder:
    member_id: str
    name: str
    amount_owed: float
    letter_number: int
    second_reminder_fee: float
```

### 2.6 Summary
```python
@dataclass
class Summary:
    income_by_category: dict
    total_income: float
    total_owed: float
    unmatched_payments: list
```

## 3. Module Responsibilities and Function Signatures

### 3.1 kasse/storage.py (dev-a)

```python
def read_members(path: str) -> list:
    """Read members.csv and return a list of Member objects."""
    raise NotImplementedError

def read_payments(path: str) -> list:
    """Read bank.csv and return a list of Payment objects."""
    raise NotImplementedError

def write_owed_csv(path: str, owed_data: list) -> None:
    """Write owed.csv with columns member_id, amount. Sorted by member_id."""
    raise NotImplementedError

def write_reminder_letters(path: str, reminders: list) -> None:
    """Write one .txt reminder letter per reminder into path/reminders/."""
    raise NotImplementedError

def write_summary(path: str, summary: Summary) -> None:
    """Write summary.txt to path/summary.txt."""
    raise NotImplementedError
```

### 3.2 kasse/fees.py (dev-b)

```python
def calculate_member_fee(member: Member, reference_year: int = 2026) -> float:
    """Calculate effective fee for a single member before family cap."""
    raise NotImplementedError

def apply_family_cap(families: dict, reference_year: int = 2026) -> dict:
    """Apply 260 family cap. Returns dict member_id -> final_obligation."""
    raise NotImplementedError

def compute_all_obligations(members: list, reference_year: int = 2026) -> dict:
    """Main entry. Returns dict member_id -> MemberObligation."""
    raise NotImplementedError
```

### 3.3 kasse/matching.py (dev-c)

```python
def extract_member_id_from_reference(reference: str) -> str | None:
    """Extract a member ID (M followed by digits) from reference text."""
    raise NotImplementedError

def normalize_name(name: str) -> str:
    """Normalize name for comparison: lowercase, remove titles, strip diacritics."""
    raise NotImplementedError

def match_payment(payment: Payment, members: list) -> MatchedPayment:
    """Try to match a single bank payment to a member or family."""
    raise NotImplementedError

def match_all_payments(payments: list, members: list) -> list:
    """Match all payments. Returns list of MatchedPayment."""
    raise NotImplementedError

def distribute_family_payment(matched: MatchedPayment, obligations: dict) -> None:
    """Distribute family payment proportionally among family members."""
    raise NotImplementedError

def distribute_individual_payment(matched: MatchedPayment, obligations: dict) -> None:
    """Update the member's total_paid for individual payment."""
    raise NotImplementedError
```

### 3.4 kasse/reminders.py (dev-c)

```python
def generate_reminders(obligations: dict, first_reminder_date: str = "2026-07-01",
                       second_reminder_date: str = "2026-07-31",
                       second_fee: float = 10.0) -> list:
    """Generate reminder letters for members who still owe money."""
    raise NotImplementedError
```

### 3.5 kasse/report.py (dev-c)

```python
def compute_summary(obligations: dict, matched_payments: list,
                    reference_year: int = 2026) -> Summary:
    """Compute the yearly summary report."""
    raise NotImplementedError
```

### 3.6 kasse/cli.py (dev-a)

```python
def main(members_path: str, bank_path: str, output_dir: str) -> None:
    """Main entry point. Called from run.sh."""
    raise NotImplementedError
```

## 4. Call Order in cli.py main()

The main() function in kasse/cli.py calls modules in this exact order:

1. storage.read_members(members_path) -> list[Member]
2. storage.read_payments(bank_path) -> list[Payment]
3. fees.compute_all_obligations(members, reference_year) -> dict[str, MemberObligation]
4. matching.match_all_payments(payments, members) -> list[MatchedPayment]
5. For each MatchedPayment:
   - If individual: matching.distribute_individual_payment(matched, obligations)
   - If family: matching.distribute_family_payment(matched, obligations)
6. reminders.generate_reminders(obligations) -> list[Reminder]
7. report.compute_summary(obligations, matched_payments) -> Summary
8. Build owed_data from obligations where amount_owed > 0, sorted by member_id
9. storage.write_owed_csv(output_dir + "/owed.csv", owed_data)
10. storage.write_reminder_letters(output_dir + "/reminders", reminders)
11. storage.write_summary(output_dir + "/summary.txt", summary)

## 5. Development Assignments

- dev-a: run.sh, kasse/cli.py, kasse/storage.py
- dev-b: kasse/fees.py
- dev-c: kasse/matching.py, kasse/reminders.py, kasse/report.py

Shared: kasse/models.py, kasse/__init__.py

## 6. Reference Year

The reference year is 2026.
