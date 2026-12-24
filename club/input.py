"""Input file reading for the club administration system."""
import csv
import json
import os
from typing import List, Dict, Optional, Any

from club.data import Member, Change, Config, Discount


VALID_MEMBER_FIELDS = {
    'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
    'email', 'iban', 'family_id', 'status', 'joined', 'left'
}


def read_config(input_dir: str) -> Config:
    """Read and parse config.json.

    Args:
        input_dir: Path to the input directory.

    Returns:
        Config object with parsed configuration.

    Raises:
        FileNotFoundError: If config.json is missing.
    """
    config_path = os.path.join(input_dir, 'config.json')
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Required file config.json not found in {input_dir}")

    with open(config_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    return Config(
        year=int(data['year']),
        today=data['today'],
        fees=data['fees'],
        family_cap=float(data['family_cap']),
        due_date=data['due_date'],
        collection_date=data['collection_date'],
        creditor=data['creditor'],
        return_fee=float(data['return_fee']),
        reminder_fees={int(k): float(v) for k, v in data['reminder_fees'].items()}
    )


def read_members(input_dir: str) -> List[Member]:
    """Read and parse members.csv.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of Member objects.

    Raises:
        FileNotFoundError: If members.csv is missing.
    """
    members_path = os.path.join(input_dir, 'members.csv')
    if not os.path.exists(members_path):
        raise FileNotFoundError(f"Required file members.csv not found in {input_dir}")

    members = []
    with open(members_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            members.append(Member(
                member_id=row['member_id'],
                first_name=row['first_name'],
                last_name=row['last_name'],
                birth_date=row['birth_date'],
                street=row['street'],
                zip=row['zip'],
                city=row['city'],
                email=row['email'],
                iban=row['iban'],
                family_id=row['family_id'],
                status=row['status'],
                joined=row['joined'],
                left=row['left']
            ))
    return members


def read_member_changes(input_dir: str) -> List[Change]:
    """Read and parse member_changes.csv (optional).

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of Change objects. Empty list if file doesn't exist.
    """
    changes_path = os.path.join(input_dir, 'member_changes.csv')
    if not os.path.exists(changes_path):
        return []

    changes = []
    with open(changes_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            changes.append(Change(
                change_id=row['change_id'],
                date=row['date'],
                member_id=row['member_id'],
                field=row['field'],
                new_value=row['new_value']
            ))
    return changes


def read_discounts(input_dir: str) -> List[Discount]:
    """Read and parse discounts.csv (optional).

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of Discount objects. Empty list if file doesn't exist.
    """
    discounts_path = os.path.join(input_dir, 'discounts.csv')
    if not os.path.exists(discounts_path):
        return []

    discounts = []
    with open(discounts_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            discounts.append(Discount(
                member_id=row['member_id'],
                year=int(row['year']),
                percent=float(row['percent'])
            ))
    return discounts


def read_optional_csv(input_dir: str, filename: str) -> List[Dict[str, str]]:
    """Read an optional CSV file and return its rows as dictionaries.

    Args:
        input_dir: Path to the input directory.
        filename: Name of the CSV file.

    Returns:
        List of dictionaries, or empty list if file doesn't exist.
    """
    filepath = os.path.join(input_dir, filename)
    if not os.path.exists(filepath):
        return []

    rows = []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(dict(row))
    return rows
