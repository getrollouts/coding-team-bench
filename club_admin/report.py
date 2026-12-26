#!/usr/bin/env python3
"""T12: Annual report generation.

Implements:
- F-70: report.json
"""

from __future__ import annotations

import pandas as pd
import json

from club_admin.datatypes import AnnualReport
from club_admin.io import write_json_file


def generate_report(data: dict) -> AnnualReport:
    """Generate the annual report per section 11.

    Args:
        data: Pipeline data dict.

    Returns:
        AnnualReport object.
    """
    raise NotImplementedError


def write_report(data: dict) -> None:
    """Write report.json (F-70).

    Args:
        data: Pipeline data dict with 'report' AnnualReport.
    """
    report = data.get('report', None)
    if report is None:
        report_data = {
            'year': data['config'].get('year', 2026),
            'members_total': 0,
            'members_by_class': {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0},
            'joined_in_year': 0,
            'left_in_year': 0,
            'fees_billed': 0.0,
            'fees_collected': 0.0,
            'open_total': 0.0,
            'open_previous_years': 0.0,
            'event_income': 0.0,
            'unassigned_receipts': 0.0,
        }
    else:
        report_data = {
            'year': report.year,
            'members_total': report.members_total,
            'members_by_class': report.members_by_class,
            'joined_in_year': report.joined_in_year,
            'left_in_year': report.left_in_year,
            'fees_billed': report.fees_billed,
            'fees_collected': report.fees_collected,
            'open_total': report.open_total,
            'open_previous_years': report.open_previous_years,
            'event_income': report.event_income,
            'unassigned_receipts': report.unassigned_receipts,
        }
    write_json_file(data['output_dirs']['output_dir'], 'report.json', report_data)
