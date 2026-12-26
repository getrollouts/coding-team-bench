#!/usr/bin/env python3
"""T05: Bank line parsing: CSV and CAMT.053 XML.

Implements:
- Parsing bank_*.csv files
- Parsing camt_*.xml files
- Merging and deduplication
- F-20 allocations (data structure only)
"""

from __future__ import annotations

from club_admin.datatypes import BankLine


def parse_bank_lines(data: dict) -> list[BankLine]:
    """Parse all bank lines from CSV and CAMT files.

    Args:
        data: Pipeline data dict with 'bank_csv_files', 'camt_xml_files'.

    Returns:
        List of BankLine objects, sorted by date then booking_id.
    """
    raise NotImplementedError
