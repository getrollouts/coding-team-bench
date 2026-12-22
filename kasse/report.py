"""report.py - Build the yearly summary report."""

from kasse.models import Member, MemberOwed, Payment, ReportData


def build_report(members: list[Member], payments: list[Payment],
                 matched_payments: dict, owed: list[MemberOwed],
                 reference_year: int) -> ReportData:
    """Build the yearly summary report data.

    Computes:
    - unmatched_payments: payments that could not be matched
    - total_income: sum of all matched payments
    - total_outstanding: sum of all owed amounts
    - income_by_category: income grouped by fee category
    """
    raise NotImplementedError
