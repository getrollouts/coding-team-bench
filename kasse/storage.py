"""Storage module: read input CSVs, write output files."""

from kasse.models import Member, Payment, ReminderLetter, SummaryData


def load_members(path: str) -> list[Member]:
    """Parse members.csv and return a list of Member objects."""
    raise NotImplementedError


def load_payments(path: str) -> list[Payment]:
    """Parse bank.csv and return a list of Payment objects."""
    raise NotImplementedError


def write_owed_csv(output_dir: str, owed: dict[str, float]) -> str:
    """Write owed.csv with columns member_id, amount.
    Only members with amount > 0 are included.
    Returns the filepath that was written.
    """
    raise NotImplementedError


def write_reminder_letters(output_dir: str, letters: list[ReminderLetter]) -> list[str]:
    """Write one .txt file per reminder letter. Returns list of written paths."""
    raise NotImplementedError


def write_summary_txt(output_dir: str, summary: SummaryData) -> str:
    """Write yearly_summary.txt. Returns the filepath."""
    raise NotImplementedError
