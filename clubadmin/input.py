"""Input reading utilities for the club administration system."""
from __future__ import annotations
import csv
import glob
import json
import os
from decimal import Decimal
from typing import Optional
from .data_types import Config, Member, MemberChange, OpenItem


def read_config(input_dir: str) -> Config:
    """Read and parse config.json from the input directory."""
    config_path = os.path.join(input_dir, "config.json")
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Required file not found: {config_path}")
    with open(config_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return Config(
        year=data["year"],
        today=data["today"],
        fees=data["fees"],
        family_cap=data["family_cap"],
        due_date=data["due_date"],
        collection_date=data["collection_date"],
        creditor=data["creditor"],
        return_fee=data["return_fee"],
        reminder_fees=data["reminder_fees"],
    )


def read_members(input_dir: str) -> list[Member]:
    """Read members.csv from the input directory."""
    path = os.path.join(input_dir, "members.csv")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Required file not found: {path}")
    members = []
    with open(path, "r", encoding="utf-8") as f:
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


def read_member_changes(input_dir: str) -> list[MemberChange]:
    """Read member_changes.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "member_changes.csv")
    if not os.path.exists(path):
        return []
    changes = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            changes.append(MemberChange(
                change_id=row["change_id"],
                date=row["date"],
                member_id=row["member_id"],
                field=row["field"],
                new_value=row["new_value"],
            ))
    return changes


def read_open_items_prev(input_dir: str) -> list[OpenItem]:
    """Read open_items_prev.csv from the input directory (optional).

    The CSV has columns: member_id, year, kind, amount
    Optionally: event_id (for event items that need R-30 sorting)
    """
    path = os.path.join(input_dir, "open_items_prev.csv")
    if not os.path.exists(path):
        return []
    items = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            year = int(row["year"])
            amount = Decimal(row["amount"])
            event_id = row.get("event_id", "")
            items.append(OpenItem(
                member_id=row["member_id"],
                year=year,
                kind=row["kind"],
                date=f"{year}-01-01",
                amount_original=amount,
                amount_open=amount,
                event_id=event_id,
            ))
    return items


def read_credits_prev(input_dir: str) -> list[dict]:
    """Read credits_prev.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "credits_prev.csv")
    if not os.path.exists(path):
        return []
    credits = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            credits.append({
                "member_id": row["member_id"],
                "amount": row["amount"],
            })
    return credits


def read_bank_files(input_dir: str) -> list[str]:
    """Return sorted list of bank_*.csv file paths."""
    pattern = os.path.join(input_dir, "bank_*.csv")
    return sorted(glob.glob(pattern))


def read_camt_files(input_dir: str) -> list[str]:
    """Return sorted list of camt_*.xml file paths."""
    pattern = os.path.join(input_dir, "camt_*.xml")
    return sorted(glob.glob(pattern))


def read_reminders_prev(input_dir: str) -> list[dict]:
    """Read reminders_prev.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "reminders_prev.csv")
    if not os.path.exists(path):
        return []
    reminders = []
    with open(path, "r", encoding="utf-8") as f:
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
    """Read reminder_blocks.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "reminder_blocks.csv")
    if not os.path.exists(path):
        return []
    blocks = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            blocks.append({
                "member_id": row["member_id"],
                "reason": row["reason"],
            })
    return blocks


def read_mandates(input_dir: str) -> list[dict]:
    """Read mandates.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "mandates.csv")
    if not os.path.exists(path):
        return []
    mandates = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            mandates.append({
                "mandate_id": row["mandate_id"],
                "member_id": row["member_id"],
                "iban": row["iban"],
                "signed": row["signed"],
                "status": row["status"],
            })
    return mandates


def read_collections_prev(input_dir: str) -> list[dict]:
    """Read collections_prev.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "collections_prev.csv")
    if not os.path.exists(path):
        return []
    collections = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            collections.append({
                "mandate_id": row["mandate_id"],
                "date": row["date"],
            })
    return collections


def read_events(input_dir: str) -> list[dict]:
    """Read events.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "events.csv")
    if not os.path.exists(path):
        return []
    events = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            events.append(row)
    return events


def read_registrations(input_dir: str) -> list[dict]:
    """Read registrations.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "registrations.csv")
    if not os.path.exists(path):
        return []
    registrations = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            registrations.append(row)
    return registrations


def read_privacy_requests(input_dir: str) -> list[dict]:
    """Read privacy_requests.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "privacy_requests.csv")
    if not os.path.exists(path):
        return []
    requests = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            requests.append({
                "request_id": row["request_id"],
                "date": row["date"],
                "member_id": row["member_id"],
                "type": row["type"],
            })
    return requests


def read_expenses(input_dir: str) -> list[dict]:
    """Read expenses.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "expenses.csv")
    if not os.path.exists(path):
        return []
    expenses = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            expenses.append(row)
    return expenses


def read_opening_balances(input_dir: str) -> list[dict]:
    """Read opening_balances.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "opening_balances.csv")
    if not os.path.exists(path):
        return []
    balances = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            balances.append({
                "account": row["account"],
                "balance": row["balance"],
            })
    return balances


def read_discounts(input_dir: str) -> list[dict]:
    """Read discounts.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "discounts.csv")
    if not os.path.exists(path):
        return []
    discounts = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            discounts.append({
                "member_id": row["member_id"],
                "year": int(row["year"]),
                "percent": int(row["percent"]),
            })
    return discounts
