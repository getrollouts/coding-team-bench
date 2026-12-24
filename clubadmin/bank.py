"""Bank line ingestion and CAMT parsing."""
import csv
import os
import glob
import re
from typing import List, Dict, Optional
from clubadmin.data_types import BankLine


def read_bank_csv(input_dir: str) -> List[BankLine]:
    """Read all bank_*.csv files from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of BankLine objects (deduplicated by booking_id).
    """
    raise NotImplementedError


def read_camt_xml(input_dir: str) -> List[BankLine]:
    """Read all camt_*.xml files from input_dir.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of BankLine objects parsed from CAMT.053 XML.
    """
    raise NotImplementedError


def combine_bank_lines(
    csv_lines: List[BankLine],
    camt_lines: List[BankLine],
) -> List[BankLine]:
    """Combine bank lines from CSV and CAMT, CAMT wins on conflicts.

    Args:
        csv_lines: Bank lines from CSV files.
        camt_lines: Bank lines from CAMT XML files.

    Returns:
        Combined and sorted list of BankLine objects.
    """
    raise NotImplementedError


def write_bank_lines(
    bank_lines: List[BankLine],
    output_dir: str,
) -> None:
    """Write bank_lines.csv to output_dir (for debugging).

    Args:
        bank_lines: List of BankLine objects.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError
