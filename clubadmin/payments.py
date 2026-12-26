"""Bank line processing, payment matching, and allocation.

Implements T07, T08, T09:
- T07: Read bank CSV and CAMT files
- T08: Payment matching (R-40 to R-45)
- T09: Payment allocation, credits, and returns (R-46, R-47, R-48)
"""

from typing import List, Dict, Any, Optional


def read_bank_lines(input_dir: str) -> List[Dict[str, str]]:
    """Read all bank lines from CSV and CAMT files.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of bank line dictionaries.
    """
    raise NotImplementedError


def match_payment(bank_line: Dict[str, str], members: List[Dict[str, str]],
                  open_items: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Match a bank line to members using R-40 to R-45.

    Args:
        bank_line: The bank line to match.
        members: List of current members.
        open_items: List of open items.

    Returns:
        List of allocation dicts or unmatched info.
    """
    raise NotImplementedError


def allocate_payments(bank_lines: List[Dict[str, str]], open_items: List[Dict[str, str]],
                      credits_prev: List[Dict[str, str]], config: Dict[str, Any]) -> tuple:
    """Allocate payments to open items and handle credits/returns.

    R-46: Payments pay open items in R-30 order.
    R-47: Use credits before and after bank lines.
    R-48: Handle returns.

    Args:
        bank_lines: List of bank line dictionaries.
        open_items: List of open item dictionaries.
        credits_prev: List of previous credits.
        config: Configuration dictionary.

    Returns:
        A tuple of (allocations, credits, unmatched, updated_open_items).
    """
    raise NotImplementedError


def compute_allocations(allocations: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Aggregate allocations for output.

    Args:
        allocations: List of allocation dicts.

    Returns:
        List of aggregated allocation dicts.
    """
    raise NotImplementedError


def compute_credits(credits: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Compute final credits for output.

    Args:
        credits: List of credit dicts.

    Returns:
        List of credit dicts with amount > 0.
    """
    raise NotImplementedError
