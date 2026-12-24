"""Configuration loading and utilities."""
import json
from typing import Dict, Any
from .data_types import Config


def load_config(input_dir: str) -> Config:
    """Load and parse config.json from input_dir.

    Args:
        input_dir: Path to the input directory containing config.json.

    Returns:
        Config object with parsed configuration values.

    Raises:
        SystemExit: If config.json is missing (required file).
    """
    import os
    config_path = os.path.join(input_dir, 'config.json')
    if not os.path.exists(config_path):
        import sys
        print(f"Error: required file config.json not found in {input_dir}", file=sys.stderr)
        sys.exit(2)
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
        reminder_fees={k: float(v) for k, v in data['reminder_fees'].items()}
    )


def normalize_name(text: str) -> str:
    """Normalize a name for comparison (R-11).

    Lower case, umlauts converted (ae/oe/ue/ss), accents removed,
    non-alphanumeric chars replaced by spaces, spaces collapsed.

    Args:
        text: The text to normalize.

    Returns:
        The normalized text.
    """
    import unicodedata
    # Lower case
    text = text.lower()
    # Convert umlauts
    text = text.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss')
    # Remove accents
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    # Replace non a-z with space
    text = ''.join(c if c in 'abcdefghijklmnopqrstuvwxyz ' else ' ' for c in text)
    # Collapse spaces
    text = ' '.join(text.split())
    return text
