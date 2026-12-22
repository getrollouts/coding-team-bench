"""CSV reading and safe file writing for the club fee management program."""

from kasse.models import Member, Payment


def read_members(path: str) -> list[Member]:
    """Read members.csv and return a list of Member objects.

    Args:
        path: Path to the members CSV file.

    Returns:
        List of Member dataclass instances.
    """
    raise NotImplementedError


def read_payments(path: str) -> list[Payment]:
    """Read bank.csv and return a list of Payment objects.

    Args:
        path: Path to the bank CSV file.

    Returns:
        List of Payment dataclass instances.
    """
    raise NotImplementedError


def write_csv_atomic(path: str, headers: list[str], rows: list[list[str]]) -> None:
    """Write a CSV file atomically (write to temp, then rename).

    Args:
        path: Destination file path.
        headers: Column headers for the CSV.
        rows: List of rows, each row is a list of string values.
    """
    raise NotImplementedError


def write_text_atomic(path: str, content: str) -> None:
    """Write a text file atomically (write to temp, then rename).

    Args:
        path: Destination file path.
        content: The text content to write.
    """
    raise NotImplementedError
