"""Input/output utilities for reading CSV, JSON, and XML files."""
from __future__ import annotations

import csv
import json
import os
import glob as glob_module
from typing import Any

import pandas as pd

from club_admin.models import (
    BankLine,
    CollectionPrev,
    Config,
    CreditPrev,
    Discount,
    Event,
    Expense,
    Mandate,
    Member,
    MemberChange,
    OpenItemPrev,
    OpeningBalance,
    PrivacyRequest,
    Registration,
    ReminderBlock,
    ReminderPrev,
)


def read_csv_file(path: str) -> pd.DataFrame:
    """Read a CSV file and return a DataFrame."""
    if not os.path.exists(path):
        return pd.DataFrame()
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def read_json_file(path: str) -> dict:
    """Read a JSON file and return a dict."""
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_csv_file(path: str, df: pd.DataFrame) -> None:
    """Write a DataFrame to a CSV file."""
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    df.to_csv(path, index=False, lineterminator="\n")


def write_json_file(path: str, data: Any) -> None:
    """Write data to a JSON file."""
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)
    f.close()


def write_text_file(path: str, text: str) -> None:
    """Write text to a file."""
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def read_config(input_dir: str) -> Config:
    """Read config.json from input_dir."""
    path = os.path.join(input_dir, "config.json")
    data = read_json_file(path)
    return Config(
        year=int(data["year"]),
        today=data["today"],
        fees={k: float(v) for k, v in data["fees"].items()},
        family_cap=float(data["family_cap"]),
        due_date=data["due_date"],
        collection_date=data["collection_date"],
        creditor=data["creditor"],
        return_fee=float(data["return_fee"]),
        reminder_fees={k: float(v) for k, v in data["reminder_fees"].items()},
    )


def read_members(input_dir: str) -> list[Member]:
    """Read members.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "members.csv"))
    members = []
    for _, row in df.iterrows():
        members.append(Member(
            member_id=str(row["member_id"]),
            first_name=str(row["first_name"]),
            last_name=str(row["last_name"]),
            birth_date=str(row["birth_date"]),
            street=str(row["street"]),
            zip=str(row["zip"]),
            city=str(row["city"]),
            email=str(row["email"]),
            iban=str(row["iban"]),
            family_id=str(row["family_id"]),
            status=str(row["status"]),
            joined=str(row["joined"]),
            left=str(row["left"]),
        ))
    return members


def read_member_changes(input_dir: str) -> list[MemberChange]:
    """Read member_changes.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "member_changes.csv"))
    if df.empty:
        return []
    changes = []
    for _, row in df.iterrows():
        changes.append(MemberChange(
            change_id=str(row["change_id"]),
            date=str(row["date"]),
            member_id=str(row["member_id"]),
            field=str(row["field"]),
            new_value=str(row["new_value"]),
        ))
    return changes


def read_open_items_prev(input_dir: str) -> list[OpenItemPrev]:
    """Read open_items_prev.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "open_items_prev.csv"))
    if df.empty:
        return []
    items = []
    for _, row in df.iterrows():
        items.append(OpenItemPrev(
            member_id=str(row["member_id"]),
            year=int(row["year"]),
            kind=str(row["kind"]),
            amount=float(row["amount"]),
        ))
    return items


def read_credits_prev(input_dir: str) -> list[CreditPrev]:
    """Read credits_prev.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "credits_prev.csv"))
    if df.empty:
        return []
    credits = []
    for _, row in df.iterrows():
        credits.append(CreditPrev(
            member_id=str(row["member_id"]),
            amount=float(row["amount"]),
        ))
    return credits


def read_discounts(input_dir: str) -> list[Discount]:
    """Read discounts.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "discounts.csv"))
    if df.empty:
        return []
    discounts = []
    for _, row in df.iterrows():
        discounts.append(Discount(
            member_id=str(row["member_id"]),
            year=int(row["year"]),
            percent=float(row["percent"]),
        ))
    return discounts


def read_bank_csv(input_dir: str) -> list[BankLine]:
    """Read all bank_*.csv files from input_dir."""
    lines = []
    pattern = os.path.join(input_dir, "bank_*.csv")
    files = sorted(glob_module.glob(pattern))
    for fpath in files:
        df = read_csv_file(fpath)
        if df.empty:
            continue
        fname = os.path.basename(fpath)
        for _, row in df.iterrows():
            lines.append(BankLine(
                booking_id=str(row["booking_id"]),
                date=str(row["date"]),
                amount=float(row["amount"]),
                sender=str(row["sender"]),
                sender_iban=str(row["sender_iban"]),
                reference=str(row["reference"]),
                is_return=False,
            ))
    return lines


def read_bank_camt(input_dir: str) -> list[BankLine]:
    """Read all camt_*.xml files from input_dir."""
    import xml.etree.ElementTree as ET
    lines = []
    pattern = os.path.join(input_dir, "camt_*.xml")
    files = sorted(glob_module.glob(pattern))
    ns = {
        "camt08": "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08",
        "camt04": "urn:iso:std:iso:20022:tech:xsd:camt.053.001.04",
    }
    for fpath in files:
        tree = ET.parse(fpath)
        root = tree.getroot()
        # Try both namespaces
        for ns_prefix, ns_uri in ns.items():
            camt_ns = "{" + ns_uri + "}"
            try_entries = root.findall(f".//{camt_ns}Document/{camt_ns}BkToCstmrDbtCdtNtfctn/{camt_ns}Ntry", {camt_ns: ns_uri})
            if try_entries:
                break
            try_entries = root.findall(f".//{camt_ns}Document/{camt_ns}BkToCstmrDbtCdtNtfctn/{camt_ns}Ntry", {"": ns_uri})
            if try_entries:
                camt_ns = ""
                break
        else:
            # Try without namespace
            try_entries = root.findall(".//Document/BkToCstmrDbtCdtNtfctn/Ntry")
            if try_entries:
                camt_ns = ""
            else:
                continue

        for entry in try_entries:
            acct_ns = camt_ns
            booking_id_el = entry.find(f".//{camt_ns}AcctSvcrRef")
            if booking_id_el is None or (booking_id_el.text or "").strip() == "":
                booking_id_el = entry.find(f".//{camt_ns}NtryRef")
            booking_id = (booking_id_el.text or "").strip() if booking_id_el is not None else ""

            date_el = entry.find(f".//{camt_ns}BookgDt/{camt_ns}Dt")
            date_str = (date_el.text or "").strip() if date_el is not None else ""

            amt_el = entry.find(f".//{camt_ns}Amt")
            amount = float((amt_el.text or "0").strip()) if amt_el is not None else 0.0
            if amt_el is not None:
                cdbt = amt_el.get("CdtDbtInd", "CRDT")
                if cdbt == "DBIT":
                    amount = -amount

            is_return_el = entry.find(f".//{camt_ns}RvslInd")
            is_return = (is_return_el.text or "").lower() == "true" if is_return_el is not None else False

            # Get sender info from first transaction details
            txdtls = entry.find(f".//{camt_ns}NtryDtls/{camt_ns}TxDtls")
            sender = ""
            sender_iban = ""
            reference = ""
            if txdtls is not None:
                # Try nested structure
                parties = txdtls.find(f".//{camt_ns}RltdPties")
                if parties is None:
                    parties = txdtls
                if parties is not None:
                    dbtr = parties.find(f".//{camt_ns}Dbtr")
                    if dbtr is not None:
                        name_el = dbtr.find(f".//{camt_ns}Nm")
                        if name_el is None:
                            name_el = dbtr.find(f".//{camt_ns}Pty/{camt_ns}Nm")
                        if name_el is not None:
                            sender = (name_el.text or "").strip()
                    acct_el = parties.find(f".//{camt_ns}DbtrAcct")
                    if acct_el is not None:
                        iban_el = acct_el.find(f".//{camt_ns}Id/{camt_ns}IBAN")
                        if iban_el is not None:
                            sender_iban = (iban_el.text or "").strip()

                rmt = txdtls.find(f".//{camt_ns}RmtInf")
                if rmt is not None:
                    ustrd = rmt.findall(f".//{camt_ns}Ustrd")
                    if ustrd:
                        reference = " ".join((e.text or "").strip() for e in ustrd if e.text)

            lines.append(BankLine(
                booking_id=booking_id,
                date=date_str,
                amount=amount,
                sender=sender,
                sender_iban=sender_iban,
                reference=reference,
                is_return=is_return,
            ))
    return lines


def read_expenses(input_dir: str) -> list[Expense]:
    """Read expenses.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "expenses.csv"))
    if df.empty:
        return []
    expenses = []
    for _, row in df.iterrows():
        expenses.append(Expense(
            receipt_id=str(row["receipt_id"]),
            date=str(row["date"]),
            account=str(row["account"]),
            amount=float(row["amount"]),
            text=str(row["text"]),
            paid_from=str(row["paid_from"]),
        ))
    return expenses


def read_opening_balances(input_dir: str) -> list[OpeningBalance]:
    """Read opening_balances.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "opening_balances.csv"))
    if df.empty:
        return []
    balances = []
    for _, row in df.iterrows():
        balances.append(OpeningBalance(
            account=str(row["account"]),
            balance=float(row["balance"]),
        ))
    return balances


def read_reminders_prev(input_dir: str) -> list[ReminderPrev]:
    """Read reminders_prev.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "reminders_prev.csv"))
    if df.empty:
        return []
    reminders = []
    for _, row in df.iterrows():
        reminders.append(ReminderPrev(
            member_id=str(row["member_id"]),
            year=int(row["year"]),
            level=int(row["level"]),
            date=str(row["date"]),
        ))
    return reminders


def read_reminder_blocks(input_dir: str) -> list[ReminderBlock]:
    """Read reminder_blocks.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "reminder_blocks.csv"))
    if df.empty:
        return []
    blocks = []
    for _, row in df.iterrows():
        blocks.append(ReminderBlock(
            member_id=str(row["member_id"]),
            reason=str(row["reason"]),
        ))
    return blocks


def read_mandates(input_dir: str) -> list[Mandate]:
    """Read mandates.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "mandates.csv"))
    if df.empty:
        return []
    mandates = []
    for _, row in df.iterrows():
        mandates.append(Mandate(
            mandate_id=str(row["mandate_id"]),
            member_id=str(row["member_id"]),
            iban=str(row["iban"]),
            signed=str(row["signed"]),
            status=str(row["status"]),
        ))
    return mandates


def read_collections_prev(input_dir: str) -> list[CollectionPrev]:
    """Read collections_prev.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "collections_prev.csv"))
    if df.empty:
        return []
    colls = []
    for _, row in df.iterrows():
        colls.append(CollectionPrev(
            mandate_id=str(row["mandate_id"]),
            date=str(row["date"]),
        ))
    return colls


def read_events(input_dir: str) -> list[Event]:
    """Read events.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "events.csv"))
    if df.empty:
        return []
    events = []
    for _, row in df.iterrows():
        events.append(Event(
            event_id=str(row["event_id"]),
            name=str(row["name"]),
            date=str(row["date"]),
            capacity=int(row["capacity"]),
            fee_member=float(row["fee_member"]),
            fee_guest=float(row["fee_guest"]),
            deadline=str(row["deadline"]),
        ))
    return events


def read_registrations(input_dir: str) -> list[Registration]:
    """Read registrations.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "registrations.csv"))
    if df.empty:
        return []
    regs = []
    for _, row in df.iterrows():
        regs.append(Registration(
            reg_id=str(row["reg_id"]),
            event_id=str(row["event_id"]),
            member_id=str(row["member_id"]),
            guest_name=str(row["guest_name"]),
            guest_birth_date=str(row["guest_birth_date"]),
            registered_at=str(row["registered_at"]),
            cancelled_at=str(row["cancelled_at"]),
        ))
    return regs


def read_privacy_requests(input_dir: str) -> list[PrivacyRequest]:
    """Read privacy_requests.csv from input_dir."""
    df = read_csv_file(os.path.join(input_dir, "privacy_requests.csv"))
    if df.empty:
        return []
    requests = []
    for _, row in df.iterrows():
        requests.append(PrivacyRequest(
            request_id=str(row["request_id"]),
            date=str(row["date"]),
            member_id=str(row["member_id"]),
            type=str(row["type"]),
        ))
    return requests


def check_required_files(input_dir: str) -> None:
    """Check that required input files exist."""
    required = ["config.json", "members.csv"]
    for f in required:
        if not os.path.exists(os.path.join(input_dir, f)):
            import sys
            print(f"Error: required file {f} not found in {input_dir}", file=sys.stderr)
            sys.exit(2)
