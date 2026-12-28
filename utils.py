# utils.py - Shared utilities

import re
import unicodedata
from decimal import Decimal, ROUND_HALF_UP


def round2(value):
    """Round to 2 decimal places, half up (R-01)."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def format_amount(value):
    """Format an amount as string with exactly 2 decimals."""
    return f"{round2(value):.2f}"


def normalize(text):
    """Normalize text per R-11:
    lowercase, ae/oe/ue/ss for umlauts, remove accents,
    keep only a-z, collapse spaces, strip.
    """
    if not text:
        return ""
    # Replace German umlauts
    text = text.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss')
    # Lowercase
    text = text.lower()
    # Remove accents
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    # Keep only a-z
    text = re.sub(r'[^a-z]', ' ', text)
    # Collapse spaces
    text = re.sub(r' +', ' ', text).strip()
    return text


def levenshtein(a, b):
    """Compute Levenshtein distance between two strings."""
    if len(a) < len(b):
        return levenshtein(b, a)
    if len(b) == 0:
        return len(a)
    prev_row = list(range(len(b) + 1))
    for i, ca in enumerate(a):
        curr_row = [i + 1]
        for j, cb in enumerate(b):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (ca != cb)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]


def parse_date(date_str):
    """Parse YYYY-MM-DD date string to (year, month, day) tuple. Returns None on invalid input."""
    if not date_str:
        return None
    try:
        parts = date_str.split('-')
        if len(parts) != 3:
            return None
        return (int(parts[0]), int(parts[1]), int(parts[2]))
    except (ValueError, TypeError):
        return None


def date_to_str(y, m, d):
    """Format (year, month, day) to YYYY-MM-DD."""
    return f"{y:04d}-{m:02d}-{d:02d}"


def member_id_sort_key(member_id):
    """Sort key for member_id: M followed by 4 digits. Extract numeric part."""
    m = re.match(r'^M(\d+)$', member_id)
    if m:
        return int(m.group(1))
    return 0
