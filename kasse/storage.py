"""
kasse.storage – Read and write CSV files.
"""


def load_members(path: str) -> list:
    """Read members CSV and return a list of Member objects."""
    raise NotImplementedError


def load_bank_payments(path: str) -> list:
    """Read bank CSV and return a list of BankPayment objects."""
    raise NotImplementedError


def write_owed(path: str, owed_data: list) -> None:
    """Write owed.csv with header member_id,amount sorted by member_id."""
    raise NotImplementedError
