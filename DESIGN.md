# DESIGN.md - Club Fee Management System

## 1. Overview

The program processes a member list and bank payment file to determine how much each member still owes for the year. It produces `owed.csv`, reminder letters, and a yearly summary report.

The code is organised into a `kasse` package with these modules:

| Module | Owner | Responsibility |
|--------|-------|----------------|
| `kasse/models.py` | Shared | Data classes (Member, Payment, etc.) |
| `kasse/__init__.py` | Shared | Package init, re-exports |
| `kasse/storage.py` | dev-a | Read members.csv / bank.csv, write output files |
| `kasse/cli.py` | dev-a | CLI entry point, wires all modules together |
| `kasse/fees.py` | dev-b | Calculate the fee for each member |
| `kasse/matching.py` | dev-c | Match bank payments to members/families |
| `kasse/reminders.py` | dev-c | Generate reminder letters (first / second) |
| `kasse/report.py` | dev-c | Yearly summary report |

## 2. Call Graph (execution order)

```
cli.py -> storage.py (load members, load payments)
    -> fees.py (compute fees per member)
    -> matching.py (allocate payments, compute owed)
    -> reminders.py (generate reminder letters)
    -> report.py (generate yearly summary)
    -> storage.py (write owed.csv, letters, summary)
```

## 3. Data Classes (kasse/models.py)

### 3.1 Member

```python
@dataclass
class Member:
    member_id: str          # e.g. "M001"
    name: str               # e.g. "Anna Huber"
    birth_date: str         # ISO date "YYYY-MM-DD"
    address: str
    email: str
    joined: str             # ISO date "YYYY-MM-DD"
    family_id: str | None   # e.g. "F01" or None
    status: str             # "regular" | "student" | "pensioner" | "honorary"
```

### 3.2 Payment

```python
@dataclass
class Payment:
    date: str               # ISO date "YYYY-MM-DD"
    amount: float
    sender: str
    reference: str
```

### 3.3 MemberOwed

```python
@dataclass
class MemberOwed:
    member_id: str
    amount: float           # rounded to 2 decimal places
```

### 3.4 ReportData

```python
@dataclass
class ReportData:
    unmatched_payments: list[Payment]
    total_income: float
    total_outstanding: float
    income_by_category: dict[str, float]   # category name -> total paid
```

## 4. Module Interfaces

### 4.1 kasse/models.py

Exports `Member`, `Payment`, `MemberOwed`, `ReportData`.

### 4.2 kasse/__init__.py

Re-exports all public symbols from models so consumers can do `from kasse import Member, Payment`.

### 4.3 kasse/storage.py

**Owner: dev-a**

```python
def load_members(path: str) -> list[Member]:
    """Read members.csv and return a list of Member objects."""

def load_payments(path: str) -> list[Payment]:
    """Read bank.csv and return a list of Payment objects."""

def write_owed_csv(path: str, owed: list[MemberOwed]) -> None:
    """Write owed.csv with columns member_id, amount. Sorted by member_id."""

def write_reminder_letter(path: str, member_id: str, name: str, amount: float, reminder_num: int) -> None:
    """Write a text file with a reminder letter for the given member."""

def write_report(path: str, report: ReportData) -> None:
    """Write the yearly summary report as a text file."""
```

### 4.4 kasse/fees.py

**Owner: dev-b**

```python
def compute_reference_year(payments: list[Payment]) -> int:
    """Determine the reference year from payment dates (max year in bank.csv)."""

def compute_member_fee(member: Member, reference_year: int) -> float:
    """Compute the full (or half) fee for a single member.

    - Honorary: 0
    - Student/Pensioner: 80 (or 40 if late joiner)
    - Regular adult (age >= 18): 120 (or 60 if late joiner)
    - Regular child/teen (age < 18): 60 (or 30 if late joiner)
    """

def compute_family_effective_total(family_members: list[Member], reference_year: int) -> float:
    """Compute the effective family total (sum of individual fees, capped at 260)."""
```

### 4.5 kasse/matching.py

**Owner: dev-c**

```python
def match_payments(payments: list[Payment], members: list[Member], reference_year: int) -> dict[str, float]:
    """Match each payment to a member or family.

    Returns a dict mapping member_id to total amount paid.
    Matching priority:
    1. M### in reference -> direct member match
    2. "Familie" in reference -> family match by name or sender
    3. Individual name match -> member match

    Unmatched payments are silently ignored.
    """
```

### 4.6 kasse/reminders.py

**Owner: dev-c**

```python
def generate_reminders(owed: list[MemberOwed], members: list[Member], output_dir: str) -> list[dict]:
    """Generate reminder letters for all members who owe money.

    For each member who owes > 0:
    - First reminder is generated.
    - If a second reminder is needed (30 days after first), add fee of 10.

    Returns a list of dicts with member_id, amount, reminder_num.
    """
```

### 4.7 kasse/report.py

**Owner: dev-c**

```python
def build_report(members: list[Member], payments: list[Payment],
                 matched_payments: dict[str, float],
                 owed: list[MemberOwed], reference_year: int) -> ReportData:
    """Build the yearly summary report data.

    Computes:
    - unmatched_payments: payments that could not be matched
    - total_income: sum of all matched payments
    - total_outstanding: sum of all owed amounts
    - income_by_category: income grouped by fee category
    """
```

## 5. Data Flow

1. **cli.py** parses CLI args: `<members.csv> <bank.csv> <output_dir>`
2. **storage.py** reads both CSVs into `Member` and `Payment` objects
3. **fees.py** determines the reference year and computes each member's fee
4. **matching.py** allocates each payment to a member/family
5. **fees.py** (via cli.py) applies family cap and computes final owed per member
6. **reminders.py** generates reminder text files
7. **report.py** builds the summary report data
8. **storage.py** writes `owed.csv`, reminder letters, and the report

## 6. Fee Calculation Algorithm

1. For each member, compute the base fee from status:
   - honorary -> 0
   - student/pensioner -> 80
   - regular, age >= 18 -> 120
   - regular, age < 18 -> 60
2. If member joined after June (month > 6), halve the fee
3. Group members by family_id. For each family:
   - Sum individual fees -> `family_total`
   - Effective family total = min(family_total, 260)
   - For each family member: proportional_share = (individual_fee / family_total) * effective_total (if family_total > 0)
4. For each member: `owed = max(0, individual_fee - total_payments_received)`
5. For family members: `owed = max(0, proportional_share - individual_payments - proportional_family_payment)`

## 7. Payment Matching Algorithm

1. Parse reference for `M###` pattern -> direct match
2. If reference contains "Familie" (case-insensitive):
   a. Try to find family name in reference
   b. If not found, match sender to a member, use that member's family_id
3. Otherwise, normalize sender name and match to member name
4. Unmatched payments -> stored as unmatched

## 8. Output Files

- `<output_dir>/owed.csv`: header `member_id,amount`, one row per member with amount > 0, sorted by member_id
- `<output_dir>/reminder_<member_id>.txt`: one file per member who owes money
- `<output_dir>/report.txt`: yearly summary
