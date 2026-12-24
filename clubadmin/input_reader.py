#!/usr/bin/env python3
"""Input reading infrastructure for the club administration system."""
import os
import csv
import json
from typing import List, Dict, Optional, Any


def read_config(input_dir: str) -> Optional[Dict[str, Any]]:
    """Read config.json from the input directory.
    
    Returns None if the file does not exist.
    Raises SystemExit with code 2 if the file is required and missing.
    """
    config_path = os.path.join(input_dir, 'config.json')
    if not os.path.exists(config_path):
        print(f"Error: required file config.json not found in {input_dir}", file=__import__('sys').stderr)
        __import__('sys').exit(2)
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def read_members(input_dir: str) -> List[Dict[str, str]]:
    """Read members.csv from the input directory.
    
    Returns a list of dicts with keys: member_id, first_name, last_name,
    birth_date, street, zip, city, email, iban, family_id, status, joined, left.
    Returns empty list if file does not exist.
    """
    members_path = os.path.join(input_dir, 'members.csv')
    if not os.path.exists(members_path):
        print(f"Error: required file members.csv not found in {input_dir}", file=__import__('sys').stderr)
        __import__('sys').exit(2)
    with open(members_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)


def read_member_changes(input_dir: str) -> List[Dict[str, str]]:
    """Read member_changes.csv from the input directory.
    
    Returns a list of dicts with keys: change_id, date, member_id, field, new_value.
    Returns empty list if file does not exist.
    """
    changes_path = os.path.join(input_dir, 'member_changes.csv')
    if not os.path.exists(changes_path):
        return []
    with open(changes_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)


def read_discounts(input_dir: str) -> List[Dict[str, str]]:
    """Read discounts.csv from the input directory.
    
    Returns a list of dicts with keys: member_id, year, percent.
    Returns empty list if file does not exist.
    """
    discounts_path = os.path.join(input_dir, 'discounts.csv')
    if not os.path.exists(discounts_path):
        return []
    with open(discounts_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)


def read_optional_csv(input_dir: str, filename: str) -> List[Dict[str, str]]:
    """Read an optional CSV file from the input directory.
    
    Returns a list of dicts. Returns empty list if file does not exist.
    """
    filepath = os.path.join(input_dir, filename)
    if not os.path.exists(filepath):
        return []
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)


def write_csv(filepath: str, rows: List[Dict[str, str]], fieldnames: List[str]):
    """Write rows to a CSV file."""
    os.makedirs(os.path.dirname(filepath) or '.', exist_ok=True)
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
