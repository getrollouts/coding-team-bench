#!/usr/bin/env python3
"""T09: Reminders: level determination, fees, and letter generation.

Implements:
- R-60: Due
- R-61: Level
- R-62: Not reminded
- R-63: Fee
- F-40: reminders.csv
- F-41: letters/<member_id>.txt
"""

from __future__ import annotations

import pandas as pd
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

from club_admin.datatypes import ReminderRecord
from club_admin.io import write_csv_file, write_text_file_with_dir


def _round2(value: float) -> float:
    """Round a value to 2 decimal places using half-up rounding."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def _fmt(value: float) -> str:
    """Format a float to exactly 2 decimal places."""
    return f"{value:.2f}"


def compute_reminders(data: dict) -> list[ReminderRecord]:
    """Compute reminders per R-60 to R-63."""
    config = data.get('config', {})
    year = config.get('year', 2026)
    today_str = config.get('today', f'{year}-12-15')
    due_date_str = config.get('due_date', f'{year}-03-31')
    collection_date_str = config.get('collection_date', f'{year+1}-01-15')
    reminder_fees = config.get('reminder_fees', {'1': 0, '2': 10, '3': 20})

    today = date.fromisoformat(today_str)
    due_date = date.fromisoformat(due_date_str)
    collection_date = date.fromisoformat(collection_date_str)

    members_current = data.get('members_current', [])
    open_items = data.get('open_items', [])
    reminders_prev_df = data.get('reminders_prev', pd.DataFrame())
    reminder_blocks_df = data.get('reminder_blocks', pd.DataFrame())
    mandates_df = data.get('mandates', pd.DataFrame())

    # Build a set of blocked member_ids
    blocked_members = set()
    if isinstance(reminder_blocks_df, pd.DataFrame) and not reminder_blocks_df.empty:
        for _, row in reminder_blocks_df.iterrows():
            mid = str(row.get('member_id', '')).strip()
            if mid:
                blocked_members.add(mid)

    # Build member lookup for R-80 active mandate check
    member_lookup = {}
    if isinstance(members_current, pd.DataFrame) and not members_current.empty:
        for _, row in members_current.iterrows():
            mid = str(row.get('member_id', '')).strip()
            if mid:
                member_lookup[mid] = row
    elif isinstance(members_current, list):
        for m in members_current:
            if hasattr(m, 'member_id'):
                member_lookup[m.member_id] = m

    # Build a set of members with active mandates (R-80)
    # R-80: A mandate with status=active and signed <= today,
    # whose member has not left before collection_date.
    active_mandate_members = set()
    if isinstance(mandates_df, pd.DataFrame) and not mandates_df.empty:
        for _, row in mandates_df.iterrows():
            if str(row.get('status', '')).strip() == 'active':
                mid = str(row.get('member_id', '')).strip()
                signed_str = str(row.get('signed', '')).strip()
                if mid and signed_str:
                    try:
                        signed = date.fromisoformat(signed_str)
                        if signed <= today:
                            # Check if member has not left before collection_date
                            member_info = member_lookup.get(mid)
                            if member_info is not None:
                                if isinstance(member_info, dict):
                                    left_str = str(member_info.get('left', '')).strip()
                                else:
                                    left_str = str(getattr(member_info, 'left', '')).strip()
                                # If member has not left (empty left), they are still a member
                                # If member has left, check if left < collection_date
                                if not left_str:
                                    # Member hasn't left, so they are still active
                                    active_mandate_members.add(mid)
                                else:
                                    try:
                                        left_date = date.fromisoformat(left_str)
                                        if left_date >= collection_date:
                                            # Member left after or on collection_date, mandate is active
                                            active_mandate_members.add(mid)
                                        # else: member left before collection_date, mandate is NOT active
                                    except (ValueError, TypeError):
                                        # Can't parse left date, assume active
                                        active_mandate_members.add(mid)
                    except (ValueError, TypeError):
                        pass

    # Build previous reminder levels per member per year
    # R-61: Filter by rem_year == year to only consider the current billed year
    prev_levels = {}
    if isinstance(reminders_prev_df, pd.DataFrame) and not reminders_prev_df.empty:
        for _, row in reminders_prev_df.iterrows():
            mid = str(row.get('member_id', '')).strip()
            rem_year = int(row.get('year', 0))
            level = int(row.get('level', 0))
            if mid and rem_year == year:
                if mid not in prev_levels or level > prev_levels[mid]:
                    prev_levels[mid] = level

    # Build open items per member (before reminder fees)
    member_open_items = {}
    for item in open_items:
        if item.amount_open > 0:
            mid = item.member_id
            if mid not in member_open_items:
                member_open_items[mid] = []
            member_open_items[mid].append(item)

    reminders = []

    for mid in sorted(member_open_items.keys()):
        items = member_open_items[mid]
        open_amount = _round2(sum(i.amount_open for i in items))

        # R-62: Skip blocked members
        if mid in blocked_members:
            continue
        # R-62: Skip members with active mandate (R-80)
        if mid in active_mandate_members:
            continue
        # R-62: Skip members with total open amount below 5.00
        if open_amount < 5.00:
            continue

        # Get member's joined date
        member_joined = ''
        if mid in member_lookup:
            m = member_lookup[mid]
            if isinstance(m, dict):
                member_joined = str(m.get('joined', '')).strip()
            else:
                member_joined = str(getattr(m, 'joined', '')).strip()

        # Check if there's a fee item for the billed year that is still open
        has_year_fee = False
        for item in items:
            if item.kind == 'fee' and item.year == year:
                if item.amount_open > 0:
                    has_year_fee = True
                    break
        if not has_year_fee:
            continue

        # R-60: Compute days overdue
        if member_joined and member_joined > due_date_str:
            try:
                join_date = date.fromisoformat(member_joined)
                effective_due = join_date + timedelta(days=30)
                days_overdue = (today - effective_due).days
            except (ValueError, TypeError):
                days_overdue = 0
        else:
            days_overdue = (today - due_date).days

        if days_overdue <= 0:
            continue

        # R-61: Determine level from overdue days
        if days_overdue > 74:
            level = 3
        elif days_overdue > 44:
            level = 2
        elif days_overdue > 14:
            level = 1
        else:
            continue

        # The new level is at most one higher than the previous highest level
        prev_max_level = prev_levels.get(mid, 0)
        new_level = min(level, prev_max_level + 1)

        # If the resulting level is not higher than the previous one, no reminder
        if new_level <= prev_max_level:
            continue

        # R-63: Compute reminder fee
        fee_amount = float(reminder_fees.get(str(new_level), 0))

        reminders.append(ReminderRecord(
            member_id=mid,
            year=year,
            level=new_level,
            open_amount=open_amount,
            fee=fee_amount,
        ))

    # Sort by member_id
    reminders.sort(key=lambda r: r.member_id)

    # Store in data for write_reminders
    data['reminders'] = reminders

    # Add reminder_fee items to open_items
    for rem in reminders:
        if rem.fee > 0:
            from club_admin.datatypes import OpenItem
            open_item = OpenItem(
                member_id=rem.member_id,
                year=year,
                kind='reminder_fee',
                date=today_str,
                amount_original=rem.fee,
                amount_open=rem.fee,
            )
            open_items.append(open_item)

    return reminders


def write_reminders(data: dict) -> None:
    """Write reminders.csv (F-40)."""
    reminders = data.get('reminders', [])
    output_dir = data['output_dirs']['output_dir']

    if not reminders:
        df = pd.DataFrame(columns=['member_id', 'year', 'level', 'open_amount', 'fee'])
    else:
        rows = []
        for r in reminders:
            rows.append({
                'member_id': r.member_id,
                'year': r.year,
                'level': r.level,
                'open_amount': _fmt(r.open_amount),
                'fee': _fmt(r.fee),
            })
        df = pd.DataFrame(rows)

    write_csv_file(output_dir, 'reminders.csv', df)


def write_letters(data: dict) -> None:
    """Write letter files (F-41)."""
    reminders = data.get('reminders', [])
    members_current = data.get('members_current', [])
    open_items = data.get('open_items', [])
    letters_dir = data['output_dirs']['letters_dir']
    config = data.get('config', {})
    year = config.get('year', 2026)

    # Build member lookup
    member_lookup = {}
    if isinstance(members_current, pd.DataFrame) and not members_current.empty:
        for _, row in members_current.iterrows():
            mid = str(row.get('member_id', '')).strip()
            if mid:
                member_lookup[mid] = row
    elif isinstance(members_current, list):
        for m in members_current:
            if hasattr(m, 'member_id'):
                member_lookup[m.member_id] = m

    # Build open items per member
    member_open_items = {}
    for item in open_items:
        if item.amount_open > 0:
            mid = item.member_id
            if mid not in member_open_items:
                member_open_items[mid] = []
            member_open_items[mid].append(item)

    # Level-specific messages per R-61 / F-41 spec
    level_messages = {
        1: "Please pay within 30 days.",
        2: "Please pay within 14 days.",
        3: "This is our final notice. Please pay within 10 days.",
    }

    for rem in reminders:
        mid = rem.member_id
        member_info = member_lookup.get(mid, {})

        if isinstance(member_info, dict):
            first_name = str(member_info.get('first_name', ''))
            last_name = str(member_info.get('last_name', ''))
            street = str(member_info.get('street', ''))
            zip_code = str(member_info.get('zip', ''))
            city = str(member_info.get('city', ''))
        else:
            first_name = str(getattr(member_info, 'first_name', ''))
            last_name = str(getattr(member_info, 'last_name', ''))
            street = str(getattr(member_info, 'street', ''))
            zip_code = str(getattr(member_info, 'zip', ''))
            city = str(getattr(member_info, 'city', ''))

        # Build item details for the letter
        items = member_open_items.get(mid, [])
        item_lines = []
        for item in items:
            item_lines.append(f"  {item.year} {item.kind} {_fmt(item.amount_open)}")

        letter_lines = [
            f"{first_name} {last_name}",
            street,
            f"{zip_code} {city}",
            "",
            f"Reminder {rem.level} for the membership fee {year}",
            "",
            f"Dear {first_name} {last_name},",
            "",
            "according to our records the following amounts are still open:",
        ]
        letter_lines.extend(item_lines)
        letter_lines.append("")
        total = _round2(sum(i.amount_open for i in items))
        letter_lines.append(f"Total: {_fmt(total)}")
        letter_lines.append("")
        letter_lines.append(level_messages.get(rem.level, "Please pay within 30 days."))
        letter_lines.append("")
        letter_lines.append("SC Example, treasurer")

        letter_text = "\n".join(letter_lines) + "\n"

        write_text_file_with_dir(letters_dir, "", f"{mid}.txt", letter_text)
