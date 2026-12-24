"""Open items management (F-24)."""
import csv
import os
from typing import List, Dict
from clubadmin.data_types import Member, Config, FeeRecord, OpenItem


def create_open_items(
    members: List[Member],
    config: Config,
    fee_records: List[FeeRecord],
    open_items_prev: List[Dict[str, str]],
) -> List[OpenItem]:
    """Create open items for all members.

    Args:
        members: List of Member objects.
        config: Program configuration.
        fee_records: List of FeeRecord objects from fee computation.
        open_items_prev: Previous year open items from input.

    Returns:
        List of OpenItem objects.
    """
    raise NotImplementedError


def write_open_items(
    open_items: List[OpenItem],
    output_dir: str,
) -> None:
    """Write open_items.csv to output_dir.

    Args:
        open_items: List of OpenItem objects.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError
