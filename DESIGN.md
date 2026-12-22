# DESIGN.md - Club Fee Management System

## Architecture Overview

The program is organized into a single Python package  with these modules:

| Module | Owner | Responsibility |
|--------|-------|----------------|
| kasse/__init__.py | -- | Package init, re-exports public symbols |
| kasse/models.py | -- | Shared data classes (Member, BankPayment, etc.) |
| kasse/cli.py | dev-a | CLI entry-point, argument parsing, orchestration, output writing |
| kasse/storage.py | dev-a | Reading members.csv and bank.csv |
| kasse/fees.py | dev-b | Computing each member effective fee |
| kasse/matching.py | dev-c | Matching bank payments to members/families |
| kasse/reminders.py | dev-c | Generating reminder letters |
| kasse/report.py | dev-c | Generating yearly summary report |

## Shared Data Classes (kasse/models.py)

### Member
- member_id: str
- name: str
- birth_date: datetime.date
- address: str
- email: str
- joined: datetime.date
- family_id: str (may be empty)
- status: str (regular, student, pensioner, honorary)

### BankPayment
- date: datetime.date
- amount: float
- sender: str
- reference: str

### MemberFee
- member_id: str
- individual_fee: float
- effective_fee: float

### MemberBalance
- member_id: str
- effective_fee: float
- total_paid: float
- amount_owed: float

### MatchedPayment
- payment: BankPayment
- matched_member_ids: list[str]
- individual_amounts: dict[str, float]

### UnmatchedPayment
- payment: BankPayment
- reason: str

## Module Dependencies (Call Graph)

cli.py calls in order:
1. storage.read_members(members_path) -> list[Member]
2. storage.read_bank_payments(bank_path) -> list[BankPayment]
3. storage.determine_reference_year(payments) -> int
4. fees.compute_fees(members, ref_year) -> dict[str, MemberFee]
5. matching.match_payments(payments, members, fees_map, ref_year) -> (dict, list)
6. matching.compute_balances(members, fees_map, payment_map) -> dict[str, MemberBalance]
7. storage.write_owed_csv(balances, output_dir) -> None
8. reminders.generate_reminders(balances, output_dir) -> None
9. report.generate_summary(members, fees_map, payment_map, balances, output_dir) -> None

## Function Signatures

### kasse/storage.py (dev-a)

- read_members(path: str) -> list[Member]
  Read members.csv and return a list of Member objects.

- read_bank_payments(path: str) -> list[BankPayment]
  Read bank.csv and return a list of BankPayment objects.

- determine_reference_year(payments: list[BankPayment]) -> int
  Determine the reference year from bank payment dates.

- write_owed_csv(balances: dict[str, MemberBalance], output_dir: str) -> None
  Write owed.csv to output_dir. Atomic write (temp then rename).

### kasse/fees.py (dev-b)

- compute_fees(members: list[Member], ref_year: int) -> dict[str, MemberFee]
  Compute each member fee. Returns dict[member_id, MemberFee].

### kasse/matching.py (dev-c)

- match_payments(payments: list[BankPayment], members: list[Member],
    fees_map: dict[str, MemberFee], ref_year: int)
    -> tuple[dict[str, list[MatchedPayment]], list[UnmatchedPayment]]
  Match bank payments to members/families.

- compute_balances(members: list[Member], fees_map: dict[str, MemberFee],
    payment_map: dict[str, list[MatchedPayment]])
    -> dict[str, MemberBalance]
  Compute each member balance.

### kasse/reminders.py (dev-c)

- generate_reminders(balances: dict[str, MemberBalance], output_dir: str) -> None
  Generate reminder letter .txt files in output_dir for members who owe money.

### kasse/report.py (dev-c)

- generate_summary(members: list[Member], fees_map: dict[str, MemberFee],
    payment_map: dict[str, list[MatchedPayment]],
    balances: dict[str, MemberBalance], output_dir: str) -> None
  Generate a yearly summary report in output_dir.

## cli.py / run.sh

run.sh:
  #!/usr/bin/env bash
  python -m kasse.cli "$@"

kasse/cli.py is the package entry point:
  import sys
  def main() -> None:
      # parse sys.argv, call orchestration

## Output Files

- owed.csv: <output_dir>/owed.csv (member_id, amount)
- Reminder letters: <output_dir>/reminder_<member_id>.txt
- Summary report: <output_dir>/summary.txt

## Key Design Decisions

1. Family cap applied proportionally: effective_fee = individual_fee * (260 / sum_of_individual_fees)
2. Family payments distributed proportionally based on individual fees before capping
3. Atomic writes for owed.csv: write to temp file, then os.rename
4. Reference year derived from bank payment dates
5. Honorary members have fee=0, excluded from owed.csv
6. Overpayments not refunded; owed amount clamped to 0
