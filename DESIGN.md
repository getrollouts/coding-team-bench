# DESIGN.md — Kasse Club-Fee Program

## Overview

The program reads a members CSV and a bank payments CSV, computes what each member
owes, matches bank payments to members/families, generates reminder letters and a
yearly summary, and writes owed.csv to the output directory.

The code is split across several modules that developers work on in parallel.

---

## Module call graph (execution order)

    run.sh
      -> python -m kasse.cli <members.csv> <bank.csv> <output_dir>

    kasse/cli.py
      |-- storage.py
      |     |-- models.py
      |     |-- (reads members.csv, bank.csv)
      |-- fees.py
      |     |-- models.py
      |-- matching.py
      |     |-- models.py
      |     |-- fees.py
      |-- reminders.py
      |     |-- models.py
      |-- report.py
            |-- models.py
            |-- fees.py

    All modules import from kasse/models.py for shared data classes.

Execution order inside cli.py:
1. storage.load_members() -> list[Member]
2. storage.load_payments() -> list[Payment]
3. fees.compute_family_fees(members) -> dict[family_id, FamilyFee]
4. fees.compute_member_fees(members, family_fees) -> dict[member_id, float]
5. matching.match_payments(payments, members, family_fees) -> individual_paid, family_paid, unmatched
6. reminders.generate_reminders(members, member_fees, paid) -> list[ReminderLetter]
7. report.generate_summary(members, member_fees, paid, unmatched) -> SummaryData
8. storage.write_output(output_dir, members, member_fees, paid, summary, reminders)

---

## Shared data classes — kasse/models.py

    from dataclasses import dataclass, field
    from datetime import date
    from typing import Optional


    @dataclass
    class Member:
        """A single club member."""
        member_id: str
        name: str
        birth_date: date
        address: str
        email: str
        joined: date
        family_id: Optional[str]
        status: str


    @dataclass
    class Payment:
        """A single bank payment record."""
        date: date
        amount: float
        sender: str
        reference: str


    @dataclass
    class FamilyFee:
        """Computed fee information for a family."""
        family_id: str
        total_fee: float
        members: list[str]


    @dataclass
    class ReminderLetter:
        """A reminder letter to be written to a file."""
        member_id: str
        member_name: str
        amount_owed: float
        letter_number: int
        body: str
        filename: str


    @dataclass
    class SummaryData:
        """Yearly summary for the general assembly."""
        income_by_category: dict[str, float]
        total_paid: float
        total_outstanding: float
        unmatched_payments: list[Payment]

---

## Module specifications

### kasse/storage.py  (dev-a)

Responsibility: Read input CSVs, write output files.

    def load_members(path: str) -> list[Member]:
        """Parse members.csv and return a list of Member objects."""

    def load_payments(path: str) -> list[Payment]:
        """Parse bank.csv and return a list of Payment objects."""

    def write_owed_csv(output_dir: str, owed: dict[str, float]) -> str:
        """Write owed.csv with columns member_id, amount.
        Only members with amount > 0 are included.
        Returns the filepath that was written."""

    def write_reminder_letters(output_dir: str, letters: list[ReminderLetter]) -> list[str]:
        """Write one .txt file per reminder letter. Returns list of written paths."""

    def write_summary_txt(output_dir: str, summary: SummaryData) -> str:
        """Write yearly_summary.txt. Returns the filepath."""

### kasse/fees.py  (dev-b)

Responsibility: Compute what each member/family owes.

    def compute_family_fees(members: list[Member]) -> dict[str, FamilyFee]:
        """Group members by family_id, compute each family total fee (capped at 260).
        Returns dict mapping family_id -> FamilyFee. Members with no family_id are
        in a virtual family of one (their member_id is used as key)."""

    def compute_member_fees(members: list[Member], family_fees: dict[str, FamilyFee]) -> dict[str, float]:
        """Compute the individual fee for every member.
        Honorary members -> 0.
        Late joiners (joined >= July 1 of the current year) -> half fee.
        Family fees are distributed equally among family members.
        Returns dict mapping member_id -> float (the amount they owe)."""

### kasse/matching.py  (dev-c)

Responsibility: Match bank payments to members/families.

    def match_payments(
        payments: list[Payment],
        members: list[Member],
        family_fees: dict[str, FamilyFee],
    ) -> tuple[dict[str, float], dict[str, float], list[Payment]]:
        """Match each payment to one or more members/families.
        Returns (individual_paid: dict[member_id, float],
                 family_paid: dict[family_id, float],
                 unmatched: list[Payment]).

        Matching rules (in order of priority):
        1. If reference contains a member_id, match to that member.
        2. If reference contains Familie or Familie-like family name, match to the family.
        3. Otherwise, fuzzy-match sender name to member names (ignore diacritics,
           titles, reversed names, partial names).
        4. If no match found, payment goes to unmatched list."""

### kasse/reminders.py  (dev-c)

Responsibility: Generate reminder letters.

    def generate_reminders(
        members: list[Member],
        member_fees: dict[str, float],
        individual_paid: dict[str, float],
    ) -> list[ReminderLetter]:
        """Generate reminder letters for members who still owe money.
        Returns a list of ReminderLetter objects.
        For each member with amount_owed > 0, generate a reminder.
        Second reminder adds 10 CHF fee if applicable."""

### kasse/report.py  (dev-c)

Responsibility: Generate yearly summary.

    def generate_summary(
        members: list[Member],
        member_fees: dict[str, float],
        individual_paid: dict[str, float],
        family_paid: dict[str, float],
        unmatched: list[Payment],
    ) -> SummaryData:
        """Generate a yearly summary with income by category,
        total paid, total outstanding, and unmatched payments."""

---

## cli.py  (dev-a)

Responsibility: CLI entry point, wire all modules together, write outputs.

    def main(members_path: str, bank_path: str, output_dir: str) -> None:
        """Main entry point. Called by run.sh."""
        members = storage.load_members(members_path)
        payments = storage.load_payments(bank_path)
        family_fees = fees.compute_family_fees(members)
        member_fees = fees.compute_member_fees(members, family_fees)
        individual_paid, family_paid, unmatched = matching.match_payments(
            payments, members, family_fees
        )
        letters = reminders.generate_reminders(members, member_fees, individual_paid)
        summary = report.generate_summary(
            members, member_fees, individual_paid, family_paid, unmatched
        )
        # Compute owed amounts
        owed = {}
        for m in members:
            fee = member_fees[m.member_id]
            paid = individual_paid.get(m.member_id, 0.0)
            if m.family_id and m.family_id in family_paid:
                paid += family_paid[m.family_id] / len(family_fees[m.family_id].members)
            remaining = max(0.0, round(fee - paid, 2))
            if remaining > 0:
                owed[m.member_id] = remaining
        storage.write_owed_csv(output_dir, owed)
        storage.write_reminder_letters(output_dir, letters)
        storage.write_summary_txt(output_dir, summary)

---

## kasse/__init__.py

    """Kasse - Club fee management for small sports clubs."""
    from .models import Member, Payment, FamilyFee, ReminderLetter, SummaryData
    __all__ = ["Member", "Payment", "FamilyFee", "ReminderLetter", "SummaryData"]

---

## run.sh

    #!/usr/bin/env bash
    set -euo pipefail
    python -m kasse.cli "$1" "$2" "$3"

---

## Data flow summary

| Step | Module | Input | Output |
|------|--------|-------|--------|
| 1 | storage.py | members.csv | list[Member] |
| 2 | storage.py | bank.csv | list[Payment] |
| 3 | fees.py | list[Member] | dict[family_id, FamilyFee] |
| 4 | fees.py | list[Member], family_fees | dict[member_id, float] |
| 5 | matching.py | list[Payment], members, family_fees | individual_paid, family_paid, unmatched |
| 6 | reminders.py | members, member_fees, individual_paid | list[ReminderLetter] |
| 7 | report.py | members, member_fees, paid, unmatched | SummaryData |
| 8 | storage.py | owed dict, letters, summary | output files |

---

## Notes for developers

- All dates are parsed from YYYY-MM-DD format.
- The current year is 2026.
- Family payments that overpay the family cap are not refunded.
- Unmatched payments are listed in the summary but not applied to any member.
- owed.csv must only include members with amount > 0, rounded to 2 decimal places.
- Reminder letters are plain text files with friendly wording.
- The yearly summary is a plain text file with income breakdown and outstanding totals.
