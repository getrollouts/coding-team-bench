#!/usr/bin/env python3
"""T10: Direct debit: mandate checking, collection, and pain.008 XML generation.

Implements:
- R-80: Active mandate
- R-81: Collection
- R-82: Sequence type
- F-50: pain008.xml
- F-51: collections.csv
"""

from __future__ import annotations

import pandas as pd

from club_admin.datatypes import CollectionRecord
from club_admin.io import write_csv_file, write_xml_file


def process_direct_debit(data: dict) -> list[CollectionRecord]:
    """Process direct debit per R-80 to R-82.

    Args:
        data: Pipeline data dict.

    Returns:
        List of CollectionRecord objects.
    """
    raise NotImplementedError


def write_collections(data: dict) -> None:
    """Write collections.csv (F-51).

    Args:
        data: Pipeline data dict with 'collections' list.
    """
    collections = data.get('collections', [])
    if not collections:
        df = pd.DataFrame(columns=['mandate_id', 'member_id', 'sequence', 'amount'])
    else:
        df = pd.DataFrame([
            {'mandate_id': c.mandate_id, 'member_id': c.member_id,
             'sequence': c.sequence, 'amount': c.amount}
            for c in collections
        ])
        write_csv_file(data['output_dirs']['output_dir'], 'collections.csv', df)


def write_pain008(data: dict) -> None:
    """Write pain008.xml (F-50).

    Args:
        data: Pipeline data dict with 'collections' list.
    """
    collections = data.get('collections', [])
    if not collections:
        # No file if nothing to collect
        return
    raise NotImplementedError
