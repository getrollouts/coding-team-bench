"""Input/Output helpers for the club administration program.

No ticket owns this file. It provides functions for reading input files
and writing output files.
"""
import csv
import json
import os
from decimal import Decimal, ROUND_HALF_UP


def read_config(path):
    """Read config.json and return as dict.
    
    Args:
        path: Path to config.json
    
    Returns:
        dict with config values
    """
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read_csv_file(path, columns):
    """Read a CSV file and return list of dicts.
    
    Args:
        path: Path to the CSV file
        columns: List of column names
    
    Returns:
        List of dicts, one per row
    """
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def read_members(path):
    """Read members.csv and return list of member dicts.
    
    Args:
        path: Path to members.csv
    
    Returns:
        List of member dicts with keys from MEMBER_COLUMNS
    """
    return read_csv_file(path, [
        "member_id", "first_name", "last_name", "birth_date", "street", "zip", "city",
        "email", "iban", "family_id", "status", "joined", "left"
    ])


def read_changes(path):
    """Read member_changes.csv and return list of change dicts.
    
    Args:
        path: Path to member_changes.csv
    
    Returns:
        List of change dicts with keys: change_id, date, member_id, field, new_value
    """
    return read_csv_file(path, ["change_id", "date", "member_id", "field", "new_value"])


def read_discounts(path):
    """Read discounts.csv and return list of discount dicts.
    
    Args:
        path: Path to discounts.csv
    
    Returns:
        List of discount dicts with keys: member_id, year, percent
    """
    return read_csv_file(path, ["member_id", "year", "percent"])


def round_amount(value):
    """Round a value to 2 decimals using half-up rounding (R-01).
    
    Args:
        value: Numeric value to round
    
    Returns:
        float rounded to 2 decimals, half up
    """
    d = Decimal(str(value))
    return float(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def format_amount(value):
    """Format an amount with exactly 2 decimals and a dot.
    
    Args:
        value: Numeric value
    
    Returns:
        String like "120.00"
    """
    return f"{round_amount(value):.2f}"


def write_csv_file(path, rows, columns):
    """Write a list of dicts to a CSV file.
    
    Args:
        path: Output file path
        rows: List of dicts
        columns: List of column names in order
    """
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_json_file(path, data):
    """Write data to a JSON file.
    
    Args:
        path: Output file path
        data: JSON-serializable data
    """
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
