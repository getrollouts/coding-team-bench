"""Output writing for the club administration system."""
import csv
import json
import os
from typing import List, Dict, Any, Union


def write_csv(filepath: str, rows: List[Dict[str, str]], fieldnames: List[str]) -> None:
    """Write rows to a CSV file.

    Args:
        filepath: Path to the output file.
        rows: List of dictionaries with string values.
        fieldnames: Column order for the CSV.
    """
    os.makedirs(os.path.dirname(filepath) or '.', exist_ok=True)
    with open(filepath, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def write_json(filepath: str, data: Any) -> None:
    """Write data to a JSON file.

    Args:
        filepath: Path to the output file.
        data: Data to serialize (dict, list, etc.).
    """
    os.makedirs(os.path.dirname(filepath) or '.', exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


def write_text_file(filepath: str, content: str) -> None:
    """Write text content to a file.

    Args:
        filepath: Path to the output file.
        content: Text content to write.
    """
    os.makedirs(os.path.dirname(filepath) or '.', exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)


def format_amount(value: float) -> str:
    """Format a float as a string with exactly 2 decimal places.

    Args:
        value: The amount to format.

    Returns:
        Formatted string like "120.00".
    """
    return f"{value:.2f}"


def write_members_current(filepath: str, members: List[Dict[str, str]]) -> None:
    """Write members_current.csv (F-01).

    Args:
        filepath: Path to the output file.
        members: List of member dictionaries.
    """
    fieldnames = ['member_id', 'first_name', 'last_name', 'birth_date', 'street',
                  'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']
    write_csv(filepath, members, fieldnames)


def write_duplicates(filepath: str, duplicates: List[Dict[str, str]]) -> None:
    """Write duplicates.csv (F-02).

    Args:
        filepath: Path to the output file.
        duplicates: List of duplicate pair dictionaries.
    """
    fieldnames = ['member_id_a', 'member_id_b', 'reason']
    write_csv(filepath, duplicates, fieldnames)


def write_rejected_changes(filepath: str, rejected: List[Dict[str, str]]) -> None:
    """Write rejected_changes.csv (F-03).

    Args:
        filepath: Path to the output file.
        rejected: List of rejected change dictionaries.
    """
    fieldnames = ['change_id', 'member_id', 'field', 'reason']
    write_csv(filepath, rejected, fieldnames)


def write_audit(filepath: str, audit_entries: List[Dict[str, str]]) -> None:
    """Write audit.csv (F-04).

    Args:
        filepath: Path to the output file.
        audit_entries: List of audit entry dictionaries.
    """
    fieldnames = ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value']
    write_csv(filepath, audit_entries, fieldnames)


def write_fees(filepath: str, fees: List[Dict[str, str]]) -> None:
    """Write fees.csv (F-10).

    Args:
        filepath: Path to the output file.
        fees: List of fee dictionaries.
    """
    fieldnames = ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                  'discount', 'family_reduction', 'fee']
    write_csv(filepath, fees, fieldnames)
