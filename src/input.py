"""Input reading module.

Reads all input files (config.json, members.csv, member_changes.csv, discounts.csv)
and returns parsed data structures.
"""
import json
import csv
import os
from typing import List, Optional

from src.data_types import Config, Member, MemberChange


def read_config(input_dir: str) -> Config:
    """Read and parse config.json.

    Args:
        input_dir: Path to the input directory.

    Returns:
        Config object with all configuration values.

    Raises:
        FileNotFoundError: If config.json does not exist.
    """
    path = os.path.join(input_dir, "config.json")
    with open(path, encoding="utf-8") as f:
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


def read_members(input_dir: str) -> List[Member]:
    """Read and parse members.csv.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of Member objects.

    Raises:
        FileNotFoundError: If members.csv does not exist.
    """
    path = os.path.join(input_dir, "members.csv")
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        members = []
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
    """Read and parse member_changes.csv (optional).

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of MemberChange objects, or empty list if file does not exist.
    """
    path = os.path.join(input_dir, "member_changes.csv")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        changes = []
        for row in reader:
            changes.append(MemberChange(
                change_id=row["change_id"],
                date=row["date"],
                member_id=row["member_id"],
                field=row["field"],
                new_value=row["new_value"],
            ))
    return changes


def read_discounts(input_dir: str) -> list:
    """Read and parse discounts.csv (optional).

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of dicts with keys: member_id, year, percent.
        Empty list if file does not exist.
    """
    path = os.path.join(input_dir, "discounts.csv")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        discounts = []
        for row in reader:
            discounts.append({
                "member_id": row["member_id"],
                "year": int(row["year"]),
                "percent": float(row["percent"]),
            })
    return discounts
