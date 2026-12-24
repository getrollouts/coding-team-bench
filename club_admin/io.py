"""Input/output utilities for reading CSV files and writing outputs."""
import csv
import os
from typing import List, Optional, Dict, Any
from .data_types import Member, Change, Discount


def read_csv_optional(input_dir: str, filename: str) -> List[Dict[str, str]]:
    """Read an optional CSV file from input_dir. Returns empty list if file missing.

    Args:
        input_dir: Path to the input directory.
        filename: Name of the CSV file.

    Returns:
        List of row dicts with string values.
    """
    path = os.path.join(input_dir, filename)
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        return list(reader)


def read_csv_required(input_dir: str, filename: str) -> List[Dict[str, str]]:
    """Read a required CSV file from input_dir. Exits with code 2 if missing.

    Args:
        input_dir: Path to the input directory.
        filename: Name of the CSV file.

    Returns:
        List of row dicts with string values.

    Raises:
        SystemExit: If file is missing.
    """
    path = os.path.join(input_dir, filename)
    if not os.path.exists(path):
        import sys
        print(f"Error: required file {filename} not found in {input_dir}", file=sys.stderr)
        sys.exit(2)
    with open(path, 'r', encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        return list(reader)


def read_members(rows: List[Dict[str, str]]) -> List[Member]:
    """Convert raw CSV rows to Member objects.

    Args:
        rows: List of row dicts from members.csv.

    Returns:
        List of Member objects.
    """
    members = []
    for row in rows:
        members.append(Member(
            member_id=row['member_id'],
            first_name=row.get('first_name', ''),
            last_name=row.get('last_name', ''),
            birth_date=row.get('birth_date', ''),
            street=row.get('street', ''),
            zip=row.get('zip', ''),
            city=row.get('city', ''),
            email=row.get('email', ''),
            iban=row.get('iban', ''),
            family_id=row.get('family_id', ''),
            status=row.get('status', ''),
            joined=row.get('joined', ''),
            left=row.get('left', ''),
        ))
    return members


def read_changes(rows: List[Dict[str, str]]) -> List[Change]:
    """Convert raw CSV rows to Change objects.

    Args:
        rows: List of row dicts from member_changes.csv.

    Returns:
        List of Change objects.
    """
    changes = []
    for row in rows:
        changes.append(Change(
            change_id=row['change_id'],
            date=row['date'],
            member_id=row['member_id'],
            field=row['field'],
            new_value=row.get('new_value', ''),
        ))
    return changes


def read_discounts(rows: List[Dict[str, str]]) -> List[Discount]:
    """Convert raw CSV rows to Discount objects.

    Args:
        rows: List of row dicts from discounts.csv.

    Returns:
        List of Discount objects.
    """
    discounts = []
    for row in rows:
        discounts.append(Discount(
            member_id=row['member_id'],
            year=int(row['year']),
            percent=float(row['percent']),
        ))
    return discounts


def write_csv(output_dir: str, filename: str, headers: List[str], rows: List[List[str]]) -> None:
    """Write a CSV file to output_dir.

    Args:
        output_dir: Path to the output directory.
        filename: Name of the CSV file.
        headers: Column headers.
        rows: List of row value lists.
    """
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, filename)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(headers)
        for row in rows:
            writer.writerow(row)


def write_json(output_dir: str, filename: str, data: Dict[str, Any]) -> None:
    """Write a JSON file to output_dir.

    Args:
        output_dir: Path to the output directory.
        filename: Name of the JSON file.
        data: Dictionary to serialize.
    """
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, filename)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


def write_text(output_dir: str, filename: str, content: str) -> None:
    """Write a text file to output_dir.

    Args:
        output_dir: Path to the output directory.
        filename: Name of the file.
        content: File content.
    """
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, filename)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
