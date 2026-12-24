"""Input reading infrastructure."""
from __future__ import annotations

import csv
import json
import os
from typing import Optional

from clubadmin.data_types import (
    Member, Change, Config, Mandate, Expense, PrivacyRequest,
    BankLine, OpenItem, Credit, Event, Registration,
)


def read_config(input_dir: str) -> Config:
    """Read and return the config.json."""
    path = os.path.join(input_dir, "config.json")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Required file not found: {path}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read_members(input_dir: str) -> list[Member]:
    """Read members.csv."""
    path = os.path.join(input_dir, "members.csv")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Required file not found: {path}")
    members = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            members.append(Member(
                member_id=row["member_id"],
                first_name=row["first_name"],
                last_name=row["last_name"],
                birth_date=row["birth_date"],
                street=row["street"],
                zip=row["zip"],
                city=row["city"],
                email=row["email"],
                iban=row["iban"],
                family_id=row["family_id"],
                status=row["status"],
                joined=row["joined"],
                left=row["left"],
            ))
    return members


def read_member_changes(input_dir: str) -> list[Change]:
    """Read member_changes.csv if it exists."""
    path = os.path.join(input_dir, "member_changes.csv")
    if not os.path.exists(path):
        return []
    changes = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            changes.append(Change(
                change_id=row["change_id"],
                date=row["date"],
                member_id=row["member_id"],
                field=row["field"],
                new_value=row["new_value"],
            ))
    return changes


def read_open_items_prev(input_dir: str) -> list[OpenItem]:
    """Read open_items_prev.csv if it exists."""
    path = os.path.join(input_dir, "open_items_prev.csv")
    if not os.path.exists(path):
        return []
    items = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # open_items_prev.csv may or may not have a date column
            # If no date, use 01-01 of the year
            date_val = row.get("date", f"{row['year']}-01-01")
            items.append(OpenItem(
                member_id=row["member_id"],
                year=int(row["year"]),
                kind=row["kind"],
                date=date_val,
                amount_original=float(row["amount"]),
                amount_open=float(row["amount"]),
            ))
    return items


def read_credits_prev(input_dir: str) -> list[Credit]:
    """Read credits_prev.csv if it exists."""
    path = os.path.join(input_dir, "credits_prev.csv")
    if not os.path.exists(path):
        return []
    credits = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            credits.append(Credit(
                member_id=row["member_id"],
                amount=float(row["amount"]),
            ))
    return credits


def read_reminders_prev(input_dir: str) -> list[dict]:
    """Read reminders_prev.csv if it exists."""
    path = os.path.join(input_dir, "reminders_prev.csv")
    if not os.path.exists(path):
        return []
    reminders = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            reminders.append({
                "member_id": row["member_id"],
                "year": int(row["year"]),
                "level": int(row["level"]),
                "date": row["date"],
            })
    return reminders


def read_reminder_blocks(input_dir: str) -> list[dict]:
    """Read reminder_blocks.csv if it exists."""
    path = os.path.join(input_dir, "reminder_blocks.csv")
    if not os.path.exists(path):
        return []
    blocks = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            blocks.append({
                "member_id": row["member_id"],
                "reason": row["reason"],
            })
    return blocks


def read_collections_prev(input_dir: str) -> list[dict]:
    """Read collections_prev.csv if it exists."""
    path = os.path.join(input_dir, "collections_prev.csv")
    if not os.path.exists(path):
        return []
    collections = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            collections.append({
                "mandate_id": row["mandate_id"],
                "date": row["date"],
            })
    return collections


def read_mandates(input_dir: str) -> list[Mandate]:
    """Read mandates.csv if it exists."""
    path = os.path.join(input_dir, "mandates.csv")
    if not os.path.exists(path):
        return []
    mandates = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            mandates.append(Mandate(
                mandate_id=row["mandate_id"],
                member_id=row["member_id"],
                iban=row["iban"],
                signed=row["signed"],
                status=row["status"],
            ))
    return mandates


def read_expenses(input_dir: str) -> list[Expense]:
    """Read expenses.csv if it exists."""
    path = os.path.join(input_dir, "expenses.csv")
    if not os.path.exists(path):
        return []
    expenses = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            expenses.append(Expense(
                receipt_id=row["receipt_id"],
                date=row["date"],
                account=row["account"],
                amount=float(row["amount"]),
                text=row["text"],
                paid_from=row["paid_from"],
            ))
    return expenses


def read_opening_balances(input_dir: str) -> list[dict]:
    """Read opening_balances.csv if it exists."""
    path = os.path.join(input_dir, "opening_balances.csv")
    if not os.path.exists(path):
        return []
    balances = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            balances.append({
                "account": row["account"],
                "balance": float(row["balance"]),
            })
    return balances


def read_events(input_dir: str) -> list[Event]:
    """Read events.csv if it exists."""
    path = os.path.join(input_dir, "events.csv")
    if not os.path.exists(path):
        return []
    events = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            events.append(Event(
                event_id=row["event_id"],
                name=row["name"],
                date=row["date"],
                capacity=int(row["capacity"]),
                fee_member=float(row["fee_member"]),
                fee_guest=float(row["fee_guest"]),
                deadline=row["deadline"],
            ))
    return events


def read_registrations(input_dir: str) -> list[Registration]:
    """Read registrations.csv if it exists."""
    path = os.path.join(input_dir, "registrations.csv")
    if not os.path.exists(path):
        return []
    regs = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            regs.append(Registration(
                reg_id=row["reg_id"],
                event_id=row["event_id"],
                member_id=row["member_id"],
                guest_name=row["guest_name"],
                guest_birth_date=row["guest_birth_date"],
                registered_at=row["registered_at"],
                cancelled_at=row["cancelled_at"],
            ))
    return regs


def read_privacy_requests(input_dir: str) -> list[PrivacyRequest]:
    """Read privacy_requests.csv if it exists."""
    path = os.path.join(input_dir, "privacy_requests.csv")
    if not os.path.exists(path):
        return []
    requests = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            requests.append(PrivacyRequest(
                request_id=row["request_id"],
                date=row["date"],
                member_id=row["member_id"],
                request_type=row["type"],
            ))
    return requests
