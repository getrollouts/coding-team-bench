"""Direct debit processing for the club administration system.

Implements T11:
- T11: Process mandates, produce pain008.xml and collections.csv
"""

from typing import List, Dict, Any, Optional


def process_direct_debit(members: List[Dict[str, str]], mandates: List[Dict[str, str]],
                         owed: List[Dict[str, str]], collections_prev: List[Dict[str, str]],
                         config: Dict[str, Any]) -> tuple:
    """Process direct debit collections.

    R-80: Identify active mandates.
    R-81: Collect for members with active mandate and amount > 0.
    R-82: Determine sequence type.

    Args:
        members: List of current member dictionaries.
        mandates: List of mandate dictionaries.
        owed: List of owed dictionaries.
        collections_prev: List of previous collections.
        config: Configuration dictionary.

    Returns:
        A tuple of (collections, pain008_content).
        pain008_content is None if there is nothing to collect.
    """
    raise NotImplementedError


def generate_pain008(mandates: List[Dict[str, str]], config: Dict[str, Any]) -> str:
    """Generate a pain.008.001.08 XML file for direct debit.

    Args:
        mandates: List of mandate dictionaries for collection.
        config: Configuration dictionary.

    Returns:
        The XML content as a string.
    """
    raise NotImplementedError
