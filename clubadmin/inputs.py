"""Input file reading utilities."""
import csv
import os
import glob
from typing import List, Dict, Optional
from clubadmin.data_types import Member, MemberChange, BankLine, Config


def read_csv_file(path: str) -> List[Dict[str, str]]:
    """Read a CSV file and return a list of row dicts.

    Args:
        path: Path to the CSV file.

    Returns:
        List of dictionaries, one per row.
    """
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def read_members(input_dir: str) -> List[Member]:
    """Read members.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of Member objects.
    """
    rows = read_csv_file(os.path.join(input_dir, "members.csv"))
    members = []
    for row in rows:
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
    """Read member_changes.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of MemberChange objects, or empty list if file does not exist.
    """
    rows = read_csv_file(os.path.join(input_dir, "member_changes.csv"))
    changes = []
    for row in rows:
        changes.append(MemberChange(
            change_id=row["change_id"],
            date=row["date"],
            member_id=row["member_id"],
            field=row["field"],
            new_value=row["new_value"],
        ))
    return changes


def read_open_items_prev(input_dir: str) -> List[Dict[str, str]]:
    """Read open_items_prev.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of row dicts, or empty list if file does not exist.
    """
    return read_csv_file(os.path.join(input_dir, "open_items_prev.csv"))


def read_credits_prev(input_dir: str) -> List[Dict[str, str]]:
    """Read credits_prev.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of row dicts, or empty list if file does not exist.
    """
    return read_csv_file(os.path.join(input_dir, "credits_prev.csv"))


def read_discounts(input_dir: str) -> List[Dict[str, str]]:
    """Read discounts.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of row dicts, or empty list if file does not exist.
    """
    return read_csv_file(os.path.join(input_dir, "discounts.csv"))


def read_bank_lines(input_dir: str) -> List[BankLine]:
    """Read all bank_*.csv files from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of BankLine objects.
    """
    pattern = os.path.join(input_dir, "bank_*.csv")
    files = sorted(glob.glob(pattern))
    all_lines = []
    seen_ids = set()
    for filepath in files:
        rows = read_csv_file(filepath)
        for row in rows:
            bid = row["booking_id"]
            if bid not in seen_ids:
                seen_ids.add(bid)
                all_lines.append(BankLine(
                    booking_id=bid,
                    date=row["date"],
                    amount=float(row["amount"]),
                    sender=row["sender"],
                    sender_iban=row["sender_iban"],
                    reference=row["reference"],
                ))
    return all_lines


def read_reminder_blocks(input_dir: str) -> List[Dict[str, str]]:
    """Read reminder_blocks.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of row dicts, or empty list if file does not exist.
    """
    return read_csv_file(os.path.join(input_dir, "reminder_blocks.csv"))


def read_reminders_prev(input_dir: str) -> List[Dict[str, str]]:
    """Read reminders_prev.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of row dicts, or empty list if file does not exist.
    """
    return read_csv_file(os.path.join(input_dir, "reminders_prev.csv"))


def read_mandates(input_dir: str) -> List[Dict[str, str]]:
    """Read mandates.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of row dicts, or empty list if file does not exist.
    """
    return read_csv_file(os.path.join(input_dir, "mandates.csv"))


def read_collections_prev(input_dir: str) -> List[Dict[str, str]]:
    """Read collections_prev.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of row dicts, or empty list if file does not exist.
    """
    return read_csv_file(os.path.join(input_dir, "collections_prev.csv"))


def read_events(input_dir: str) -> List[Dict[str, str]]:
    """Read events.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of row dicts, or empty list if file does not exist.
    """
    return read_csv_file(os.path.join(input_dir, "events.csv"))


def read_registrations(input_dir: str) -> List[Dict[str, str]]:
    """Read registrations.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of row dicts, or empty list if file does not exist.
    """
    return read_csv_file(os.path.join(input_dir, "registrations.csv"))


def read_privacy_requests(input_dir: str) -> List[Dict[str, str]]:
    """Read privacy_requests.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of row dicts, or empty list if file does not exist.
    """
    return read_csv_file(os.path.join(input_dir, "privacy_requests.csv"))


def read_expenses(input_dir: str) -> List[Dict[str, str]]:
    """Read expenses.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of row dicts, or empty list if file does not exist.
    """
    return read_csv_file(os.path.join(input_dir, "expenses.csv"))


def read_opening_balances(input_dir: str) -> List[Dict[str, str]]:
    """Read opening_balances.csv from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of row dicts, or empty list if file does not exist.
    """
    return read_csv_file(os.path.join(input_dir, "opening_balances.csv"))


def check_required_files(input_dir: str):
    """Check that all required input files exist.

    Args:
        input_dir: Path to the input directory.

    Raises:
        FileNotFoundError: If a required file is missing.
    """
    required = ["config.json", "members.csv"]
    for fname in required:
        fpath = os.path.join(input_dir, fname)
        if not os.path.exists(fpath):
            raise FileNotFoundError(f"Required file {fname} not found in {input_dir}")
