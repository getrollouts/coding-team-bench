"""Input reading utilities for the club administration system."""
import csv
import json
import os
import glob as glob_module
from typing import List, Dict, Any, Optional

from clubadmin.data_types import (
    Config, Member, MemberChange, BankLine, Expense, Registration,
    Mandate, PrivacyRequest, OpenItem,
)


def read_config(input_dir: str) -> Config:
    """Read and parse config.json from the input directory."""
    config_path = os.path.join(input_dir, "config.json")
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Required file not found: {config_path}")
    with open(config_path, encoding="utf-8") as f:
        data = json.load(f)
    return Config(
        year=int(data["year"]),
        today=data["today"],
        fees=data["fees"],
        family_cap=float(data["family_cap"]),
        due_date=data["due_date"],
        collection_date=data["collection_date"],
        creditor=data["creditor"],
        return_fee=float(data["return_fee"]),
        reminder_fees=data["reminder_fees"],
    )


def read_members(input_dir: str) -> List[Member]:
    """Read members.csv from the input directory."""
    members_path = os.path.join(input_dir, "members.csv")
    if not os.path.exists(members_path):
        raise FileNotFoundError(f"Required file not found: {members_path}")
    members = []
    with open(members_path, encoding="utf-8", newline="") as f:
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


def read_member_changes(input_dir: str) -> List[MemberChange]:
    """Read member_changes.csv from the input directory (optional)."""
    changes_path = os.path.join(input_dir, "member_changes.csv")
    if not os.path.exists(changes_path):
        return []
    changes = []
    with open(changes_path, encoding="utf-8", newline="") as f:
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


def read_open_items_prev(input_dir: str) -> List[OpenItem]:
    """Read open_items_prev.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "open_items_prev.csv")
    if not os.path.exists(path):
        return []
    items = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            items.append(OpenItem(
                member_id=row["member_id"],
                year=int(row["year"]),
                kind=row["kind"],
                date="",
                amount_original=float(row["amount"]),
                amount_open=float(row["amount"]),
            ))
    return items


def read_credits_prev(input_dir: str) -> List[Dict[str, Any]]:
    """Read credits_prev.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "credits_prev.csv")
    if not os.path.exists(path):
        return []
    credits = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            credits.append({
                "member_id": row["member_id"],
                "amount": float(row["amount"]),
            })
    return credits


def read_discounts(input_dir: str) -> List[Dict[str, Any]]:
    """Read discounts.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "discounts.csv")
    if not os.path.exists(path):
        return []
    discounts = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            discounts.append({
                "member_id": row["member_id"],
                "year": int(row["year"]),
                "percent": float(row["percent"]),
            })
    return discounts


def read_bank_csv(input_dir: str) -> List[BankLine]:
    """Read all bank_*.csv files from the input directory."""
    pattern = os.path.join(input_dir, "bank_*.csv")
    files = sorted(glob_module.glob(pattern))
    bank_lines = []
    seen_ids = set()
    for filepath in files:
        with open(filepath, encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                bid = row["booking_id"]
                if bid not in seen_ids:
                    seen_ids.add(bid)
                    bank_lines.append(BankLine(
                        booking_id=bid,
                        date=row["date"],
                        amount=float(row["amount"]),
                        sender=row["sender"],
                        sender_iban=row["sender_iban"],
                        reference=row["reference"],
                    ))
    return bank_lines


def read_bank_camt(input_dir: str) -> List[BankLine]:
    """Read all camt_*.xml files from the input directory."""
    pattern = os.path.join(input_dir, "camt_*.xml")
    files = sorted(glob_module.glob(pattern))
    bank_lines = []
    seen_ids = set()
    for filepath in files:
        bank_lines.extend(_parse_camt(filepath, seen_ids))
    return bank_lines


def _parse_camt(filepath: str, seen_ids: set) -> List[BankLine]:
    """Parse a CAMT.053 XML file and extract bank lines."""
    import xml.etree.ElementTree as ET
    bank_lines = []
    try:
        tree = ET.parse(filepath)
        root = tree.getroot()
    except Exception:
        return bank_lines

    # Define namespace handling
    ns = {}
    for tag in [root.tag]:
        if "}" in tag:
            prefix, local = tag.rsplit("}", 1)
            ns[prefix.lstrip("{")] = prefix.strip("{") + "}" if prefix else ""

    def find_all(elem, tag):
        """Find elements with or without namespace."""
        results = []
        if "}" in tag:
            results.extend(elem.findall(tag))
        else:
            results.extend(elem.findall("{%s}%s" % (ns.get("", ""), tag)))
            results.extend(elem.findall(tag))
        return results

    def find_text(elem, tag, default=""):
        """Find text content of an element."""
        child = find_all(elem, tag)
        if child:
            return child[0].text or default
        return default

    for ntry in find_all(root, "Ntry"):
        booking_id = find_text(ntry, "AcctSvcrRef") or find_text(ntry, "NtryRef", "")
        if not booking_id or booking_id in seen_ids:
            continue
        seen_ids.add(booking_id)

        date = find_text(find_all(ntry, "NtryDtls")[0] if find_all(ntry, "NtryDtls") else ntry,
                         "BookgDt", "")
        if date:
            dt_elem = find_all(find_all(ntry, "NtryDtls")[0] if find_all(ntry, "NtryDtls") else ntry,
                               "BookgDt")[0] if find_all(ntry, "BookgDt") else None
            if dt_elem is not None:
                date = find_text(dt_elem, "Dt", "")

        amount_str = find_text(ntry, "Amt", "0")
        try:
            amount = float(amount_str)
        except ValueError:
            amount = 0.0

        cdt_dbt = find_text(ntry, "CdtDbtInd", "CRDT")
        if cdt_dbt == "DBIT":
            amount = abs(amount)
            amount = -amount

        is_return = find_text(ntry, "RvslInd", "false").lower() == "true"

        # Extract transaction details
        txdtls = find_all(ntry, "NtryDtls")
        if txdtls:
            txdtls = txdtls[0]
            txdtls = find_all(txdtls, "TxDtls")
            if txdtls:
                tx = txdtls[0]
                # Sender
                rltd = find_all(tx, "RltdPties")
                if not rltd:
                    rltd = find_all(tx, "Dbtr")
                sender = ""
                if rltd:
                    nm = find_text(rltd[0], "Nm", "")
                    if not nm:
                        nm = find_text(find_all(rltd[0], "Pty")[0] if find_all(rltd[0], "Pty") else rltd[0], "Nm", "")
                    sender = nm

                # Sender IBAN
                iban = ""
                acct = find_all(rltd[0] if rltd else tx, "RltdPtiesDbtrAcct")
                if not acct:
                    acct = find_all(tx, "DbtrAcct")
                if acct:
                    id_elem = find_all(acct[0], "Id")
                    if id_elem:
                        iban = find_text(id_elem[0], "IBAN", "")

                # Reference
                rmtinf = find_all(tx, "RmtInf")
                reference_parts = []
                for ri in rmtinf:
                    ustrd = find_all(ri, "Ustrd")
                    for u in ustrd:
                        if u.text:
                            reference_parts.append(u.text)
                reference = " ".join(reference_parts)

                bank_lines.append(BankLine(
                    booking_id=booking_id,
                    date=date,
                    amount=amount,
                    sender=sender,
                    sender_iban=iban,
                    reference=reference,
                    is_return=is_return,
                ))
    return bank_lines


def read_expenses(input_dir: str) -> List[Expense]:
    """Read expenses.csv from the input directory (optional)."""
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


def read_opening_balances(input_dir: str) -> List[Dict[str, Any]]:
    """Read opening_balances.csv from the input directory (optional)."""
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


def read_reminders_prev(input_dir: str) -> List[Dict[str, Any]]:
    """Read reminders_prev.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "reminders_prev.csv")
    if not os.path.exists(path):
        return []
    data = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append({
                "member_id": row["member_id"],
                "year": int(row["year"]),
                "level": int(row["level"]),
                "date": row["date"],
            })
    return data


def read_reminder_blocks(input_dir: str) -> List[Dict[str, Any]]:
    """Read reminder_blocks.csv from the input directory (optional)."""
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


def read_mandates(input_dir: str) -> List[Mandate]:
    """Read mandates.csv from the input directory (optional)."""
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


def read_collections_prev(input_dir: str) -> List[Dict[str, Any]]:
    """Read collections_prev.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "collections_prev.csv")
    if not os.path.exists(path):
        return []
    data = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append({
                "mandate_id": row["mandate_id"],
                "date": row["date"],
            })
    return data


def read_events(input_dir: str) -> List[Dict[str, Any]]:
    """Read events.csv from the input directory (optional)."""
    path = os.path.join(input_dir, "events.csv")
    if not os.path.exists(path):
        return []
    events = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            events.append({
                "event_id": row["event_id"],
                "name": row["name"],
                "date": row["date"],
                "capacity": int(row["capacity"]),
                "fee_member": float(row["fee_member"]),
                "fee_guest": float(row["fee_guest"]),
                "deadline": row["deadline"],
            })
    return events


def read_registrations(input_dir: str) -> List[Registration]:
    """Read registrations.csv from the input directory (optional)."""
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


def read_privacy_requests(input_dir: str) -> List[PrivacyRequest]:
    """Read privacy_requests.csv from the input directory (optional)."""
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
                type=row["type"],
            ))
    return requests
