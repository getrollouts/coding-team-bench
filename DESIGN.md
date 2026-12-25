# Design Document

## Architecture Overview

The club administration system is organized as a Python package `club_admin/` with one module per functional area as planned in `backlog.json`.

## Module Structure

```
club_admin/
├── __init__.py          # Package marker
├── main.py              # Main entry point, batch/serve modes, orchestration
├── models.py            # Shared data types (dataclasses for all input/output)
├── io.py                # Input/output utilities (CSV, JSON, XML reading)
├── members.py           # T02/T03: Member changes, duplicate detection
├── events.py            # T06: Event management
├── fees.py              # T05/C12: Fee computation
├── openitems.py         # T07: Open items and credit management
├── payments.py          # T08: Bank payment processing
├── reminders.py         # T09: Reminder letters
├── directdebit.py       # T10: Direct debit (SEPA)
├── bookkeeping.py       # T11: Bookkeeping
├── report.py            # T12/C13: Reports
├── privacy.py           # T13: Privacy requests
└── serve.py             # T14: HTTP interface
```

## Processing Order (Section 2.2 of CLIENT_SPEC.md)

1. **T02** - Apply member changes → F-01, F-03, F-04
2. **T03** - Detect duplicates → F-02
3. **T06** - Process events → F-60, F-61
4. **T05** - Compute fees → F-10
5. **T07** - Create open items → F-24, F-22
6. **T08** - Process payments → F-20, F-21
7. **T09** - Send reminders → F-40, F-41
8. **T10** - Direct debit → F-50, F-51
9. **T11** - Bookkeeping → F-30, F-31, F-32
10. **T12** - Report → F-70
11. **T13** - Privacy requests → F-80, privacy/

## Data Flow

### Input Files (read by `io.py`)
- `config.json` → Config object
- `members.csv` → list[Member]
- `member_changes.csv` → list[MemberChange]
- `open_items_prev.csv` → list[OpenItemPrev]
- `credits_prev.csv` → list[CreditPrev]
- `discounts.csv` → list[Discount]
- `bank_*.csv` → list[BankLine]
- `camt_*.xml` → list[BankLine]
- `expenses.csv` → list[Expense]
- `opening_balances.csv` → list[OpeningBalance]
- `reminders_prev.csv` → list[ReminderPrev]
- `reminder_blocks.csv` → list[ReminderBlock]
- `mandates.csv` → list[Mandate]
- `collections_prev.csv` → list[CollectionPrev]
- `events.csv` → list[Event]
- `registrations.csv` → list[Registration]
- `privacy_requests.csv` → list[PrivacyRequest]

### Output Files (written by `main.py`)
- `members_current.csv` (F-01)
- `duplicates.csv` (F-02)
- `rejected_changes.csv` (F-03)
- `audit.csv` (F-04)
- `fees.csv` (F-10)
- `open_items.csv` (F-24)
- `credits.csv` (F-22)
- `owed.csv` (intermediate)
- `allocations.csv` (F-20)
- `unmatched.csv` (F-21)
- `reminders.csv` (F-40)
- `letters/*.txt` (F-41)
- `pain008.xml` (F-50)
- `collections.csv` (F-51)
- `event_participants.csv` (F-60)
- `events_summary.csv` (F-61)
- `journal.csv` (F-30)
- `trial_balance.csv` (F-31)
- `closing.json` (F-32)
- `report.json` (F-70)
- `privacy_log.csv` (F-80)
- `privacy/*.json` (R-90)

## Error Handling

Each step in the main flow is wrapped in try/except so that:
- NotImplementedError → prints warning to stderr, continues
- Any other exception → prints warning + traceback to stderr, continues
- Each step produces its own outputs independently
- `bash run.sh examples <out>` exits with code 0

## Testing

- `tests/run_all.py` - Runs all test_*.py files
- `tests/test_contracts.py` - Verifies all modules and function signatures exist

## Ticket Assignment

| Ticket | Module | Description | Outputs |
|--------|--------|-------------|---------|
| T01 | main.py, models.py, io.py | Skeleton, infrastructure | (this file) |
| T02 | members.py | Member changes | F-01, F-03, F-04 |
| T03 | members.py | Duplicate detection | F-02 |
| T05 | fees.py | Fee computation | F-10 |
| T06 | events.py | Event management | F-60, F-61 |
| T07 | openitems.py | Open items, credits | F-24, F-22 |
| T08 | payments.py | Bank payments | F-20, F-21 |
| T09 | reminders.py | Reminder letters | F-40, F-41 |
| T10 | directdebit.py | Direct debit | F-50, F-51 |
| T11 | bookkeeping.py | Bookkeeping | F-30, F-31, F-32 |
| T12 | report.py | Reports | F-70 |
| T13 | privacy.py | Privacy requests | F-80, privacy/ |
| T14 | serve.py | HTTP interface | HTTP |
| C11 | members.py | Passive status in member changes | (none) |
| C12 | fees.py | Passive fee class | (none) |
| C13 | report.py | Passive in members_by_class | (none) |

## Function Signatures

```python
def apply_member_changes(
    members: list[Member],
    changes: list[MemberChange],
    today: str,
) -> tuple[list[Member], list[RejectedChange], list[AuditEntry]]:
    """Section 3: Apply member changes, produce members_current, rejected_changes, audit."""

def detect_duplicates(
    members: list[Member],
) -> list[Duplicate]:
    """Section 3: Detect duplicate members."""

def compute_fees(
    members: list[Member],
    config: Config,
    discounts: list[Discount],
    changes: list[MemberChange],
) -> list[Fee]:
    """Section 4: Compute annual fees. Changes are needed for date-based status determination."""

def compute_open_items(
    fees: list[Fee],
    open_items_prev: list[OpenItemPrev],
    credits_prev: list[CreditPrev],
    events: list[Event],
    participants: list[EventParticipant],
    year: int,
) -> tuple[list[OpenItem], list[Credit]]:
    """Section 5: Create open items and apply previous credits."""

def process_payments(
    bank_lines: list[BankLine],
    open_items: list[OpenItem],
    members: list[Member],
    config: Config,
) -> tuple[list[Allocation], list[BankLine]]:
    """Section 6: Match bank payments to open items."""

def send_reminders(
    open_items: list[OpenItem],
    config: Config,
    reminders_prev: list[ReminderPrev],
    reminder_blocks: list[ReminderBlock],
    mandates: list[Mandate],
    members: list[Member],
    year: int,
) -> tuple[list[Reminder], list[OpenItem]]:
    """Section 8: Send reminder letters."""

def process_events(
    events: list[Event],
    registrations: list[Registration],
    members: list,
    today: str,
) -> tuple[list[EventParticipant], list[EventSummary]]:
    """Section 10: Process event registrations."""

def collect_direct_debit(
    mandates: list[Mandate],
    collections_prev: list[CollectionPrev],
    owed: dict[str, float],
    returned_members: set[str],
    config: Config,
    members: list[Member],
) -> tuple[list[Collection], str]:
    """Section 9: Process direct debit collections."""

def create_bookkeeping(
    config: Config,
    open_items: list[OpenItem],
    allocations: list[Allocation],
    reminders: list[Reminder],
    expenses: list[Expense],
    opening_balances: list[OpeningBalance],
    participants: list[EventParticipant],
    unmatched_lines: list[BankLine],
    credits_used: list[Credit],
    collections: list[Collection],
    returns: list[BankLine],
) -> tuple[list[JournalEntry], list[TrialBalance], dict]:
    """Section 7: Create bookkeeping journal, trial balance, closing."""

def create_report(
    config: Config,
    members: list[Member],
    fees: list[Fee],
    allocations: list[Allocation],
    open_items: list[OpenItem],
    journal: list[JournalEntry],
) -> dict:
    """Section 11: Create report.json."""

def handle_privacy_requests(
    requests: list[PrivacyRequest],
    members: list[Member],
    audit: list[AuditEntry],
    fees: list[Fee],
    allocations: list[Allocation],
    open_items: list[OpenItem],
    credits: list[Credit],
    reminders: list[Reminder],
    participants: list[EventParticipant],
) -> tuple[list[PrivacyLogEntry], list[Member], list[AuditEntry]]:
    """Section 12: Handle privacy requests (access and deletion)."""

def serve_http(
    input_dir: str,
    port: int,
    processed_data: dict,
) -> None:
    """Section 13: HTTP interface."""
```

## Change Request 1: Passive Members (C11, C12, C13)

### Overview
The general assembly introduced a new membership status: `passive`. Passive members support the club but do not take part in training.

### Changes

#### C11: Member changes (members.py)
- Status `passive` is already handled as a valid value in the `valid_fields` set for the `status` field.
- No code changes needed: `status` changes to/from `passive` follow R-10 and R-21 like every other status change.
- Passive members appear in `members_current.csv` (F-01) with their status.

#### C12: Fee computation (fees.py)
- **R-24**: After checking for `honorary`, a member whose status on a given day is `passive` has the class `passive`, regardless of age.
- The fee for passive class is read from `config.json` fees dict (e.g., `"passive": 40`).
- Half-year fee = half of the annual fee of the passive class.
- F-10 may contain class `passive` in `class_h1` and `class_h2` columns.
- Passive members are included in fee computation and family cap calculations.
- Honorary members still count with 0 for family cap purposes.

#### C13: Report (report.py)
- F-70 `members_by_class` must include the key `passive` with the count of members who have class `passive` on `today`.
- Members active on today with status `passive` are counted under `passive` in `members_by_class`.
- `members_total` includes passive members.

### Design Impact
- The `_get_fee_class` function in `fees.py` must check for `passive` status after `honorary` and before other checks.
- The report module must include `passive` in the default members_by_class template and count passive members.
- All existing code paths that handle fee classes must work with `passive` (family cap, open items, etc.).
