"""Bank line reading (CSV and CAMT.053) (T06)."""
from __future__ import annotations

import os
import glob

from clubadmin.data_types import BankLine


def read_bank_csv(input_dir: str) -> list[BankLine]:
    """Read all bank_*.csv files."""
    raise NotImplementedError


def read_camt_xml(input_dir: str) -> list[BankLine]:
    """Read all camt_*.xml files."""
    raise NotImplementedError


def merge_bank_lines(
    csv_lines: list[BankLine],
    camt_lines: list[BankLine],
) -> list[BankLine]:
    """Merge bank lines, CAMT wins over CSV for duplicate booking_ids."""
    raise NotImplementedError
