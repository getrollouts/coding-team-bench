"""Reminder processing module (T10)."""
from __future__ import annotations
from datetime import datetime, timedelta
from typing import Optional
from decimal import Decimal
from collections import defaultdict
from .data_types import Reminder, OpenItem, round_half_up


def process_reminders(
    open_items: list[OpenItem],
    members: list,
    config,
    reminders_prev: list[dict],
    reminder_blocks: list[dict],
    mandates: list[dict],
    collections_prev: list[dict],
) -> tuple[list[Reminder], list[dict]]:
    """Process reminders (R-60, R-61, R-62, R-63, F-40, F-41)."""
    from .payments import _sort_key_for_open_item

    year = config.year
    today = config.today
    due_date = config.due_date
    reminder_fees = config.reminder_fees

    # Build lookup structures
    members_by_id = {}
    for m in members:
        mid = m.member_id if hasattr(m, 'member_id') else m.get('member_id', '')
        members_by_id[mid] = m

    # Build previous reminder levels per member per year
    prev_levels = defaultdict(lambda: defaultdict(int))
    for r in reminders_prev:
        mid = r.get('member_id', '')
        ry = int(r.get('year', year))
        level = int(r.get('level', 0))
        prev_levels[mid][ry] = max(prev_levels[mid][ry], level)

    # Build set of blocked member IDs
    blocked_ids = set()
    for rb in reminder_blocks:
        blocked_ids.add(rb.get('member_id', ''))

    # Build set of members with active mandates
    active_mandate_members = set()
    for m in members:
        mid = m.member_id if hasattr(m, 'member_id') else m.get('member_id', '')
        best_mandate = None
        best_signed = None
        member_mandates = [md for md in mandates if md.get('member_id', '') == mid]
        for md in member_mandates:
            if md.get('status') == 'active' and md.get('signed', '') <= today:
                signed = md.get('signed', '')
                if best_signed is None or signed > best_signed or (signed == best_signed and md.get('mandate_id', '') > best_mandate.get('mandate_id', '')):
                    best_mandate = md
                    best_signed = signed
        if best_mandate is not None:
            active_mandate_members.add(mid)

    # Group open items by member
    items_by_member = defaultdict(list)
    for item in open_items:
        mid = item.member_id if hasattr(item, 'member_id') else item.get('member_id', '')
        items_by_member[mid].append(item)

    # Compute owed amounts per member (before reminder fees)
    owed_by_member = defaultdict(lambda: Decimal('0'))
    for item in open_items:
        mid = item.member_id if hasattr(item, 'member_id') else item.get('member_id', '')
        if item.amount_open > 0:
            owed_by_member[mid] += item.amount_open

    reminders = []
    letter_paths = []

    for mid in sorted(members_by_id.keys()):
        if mid in blocked_ids:
            continue
        if mid in active_mandate_members:
            continue

        total_open = owed_by_member.get(mid, Decimal('0'))
        if total_open < Decimal('5.00'):
            continue

        member_items = [item for item in items_by_member[mid] if item.year == year and item.kind == 'fee' and item.amount_open > 0]
        if not member_items:
            continue

        member = members_by_id.get(mid, {})
        joined_date = member.joined if hasattr(member, 'joined') else member.get('joined', '')

        # Calculate overdue days
        overdue_days = 0
        if joined_date and joined_date > due_date:
            try:
                join_dt = datetime.strptime(joined_date, '%Y-%m-%d')
                due_dt = join_dt + timedelta(days=30)
                today_dt = datetime.strptime(today, '%Y-%m-%d')
                overdue_days = (today_dt - due_dt).days
            except (ValueError, TypeError):
                overdue_days = 0
        else:
            try:
                due_dt = datetime.strptime(due_date, '%Y-%m-%d')
                today_dt = datetime.strptime(today, '%Y-%m-%d')
                overdue_days = (today_dt - due_dt).days
            except (ValueError, TypeError):
                overdue_days = 0

        if overdue_days <= 0:
            continue

        # Determine reminder level (R-61)
        prev_max = prev_levels[mid].get(year, 0)
        if overdue_days > 74:
            new_level = 3
        elif overdue_days > 44:
            new_level = 2
        elif overdue_days > 14:
            new_level = 1
        else:
            new_level = 0

        max_level = prev_max + 1
        if new_level > max_level:
            new_level = max_level

        if new_level <= prev_max:
            continue

        fee = Decimal(str(reminder_fees.get(str(new_level), 0)))

        reminder = Reminder(
            member_id=mid,
            year=year,
            level=new_level,
            open_amount=total_open,
            fee=fee,
        )
        reminders.append(reminder)

        # Add reminder fee item if > 0
        if fee > 0:
            open_items.append(OpenItem(
                member_id=mid,
                year=year,
                kind='reminder_fee',
                date=today,
                amount_original=fee,
                amount_open=fee,
            ))

        letter = _generate_reminder_letter(
            member,
            config,
            new_level,
            year,
            items_by_member[mid],
            total_open,
            fee,
        )

        letter_path = f"letters/{mid}.txt"
        letter_paths.append({
            'path': letter_path,
            'content': letter,
        })

    return reminders, letter_paths


def _generate_reminder_letter(member, config, level, year, member_items, open_amount, fee):
    """Generate a reminder letter (F-41)."""
    from .data_types import fmt_amount
    from .payments import _sort_key_for_open_item

    first_name = member.first_name if hasattr(member, 'first_name') else member.get('first_name', '')
    last_name = member.last_name if hasattr(member, 'last_name') else member.get('last_name', '')
    street = member.street if hasattr(member, 'street') else member.get('street', '')
    zip_code = member.zip if hasattr(member, 'zip') else member.get('zip', '')
    city = member.city if hasattr(member, 'city') else member.get('city', '')

    sorted_items = sorted(member_items, key=_sort_key_for_open_item)

    lines = []
    for item in sorted_items:
        if item.amount_open > 0:
            lines.append(f"  {item.year} {item.kind} {fmt_amount(item.amount_open)}")

    if fee > 0:
        lines.append(f"  {year} reminder_fee {fmt_amount(fee)}")

    total = open_amount + fee

    level_messages = {
        1: "Please pay within 30 days.",
        2: "Please pay within 14 days.",
        3: "This is our final notice. Please pay within 10 days.",
    }
    level_msg = level_messages.get(level, "")

    letter_lines = [
        f"{first_name} {last_name}",
        street,
        f"{zip_code} {city}",
        "",
        f"Reminder {level} for the membership fee {year}",
        "",
        f"Dear {first_name} {last_name},",
        "",
        "according to our records the following amounts are still open:",
    ]
    letter_lines.extend(lines)
    letter_lines.append("")
    letter_lines.append(f"Total: {fmt_amount(total)}")
    letter_lines.append("")
    letter_lines.append(level_msg)
    letter_lines.append("")
    letter_lines.append("SC Example, treasurer")

    return "\n".join(letter_lines) + "\n"


def determine_overdue_days(due_date: str, join_date: str, today: str) -> int:
    """Determine how many days overdue a fee is (R-60)."""
    try:
        due_dt = datetime.strptime(due_date, '%Y-%m-%d')
        today_dt = datetime.strptime(today, '%Y-%m-%d')
        if join_date and join_date > due_date:
            join_dt = datetime.strptime(join_date, '%Y-%m-%d')
            effective_due = join_dt + timedelta(days=30)
            return (today_dt - effective_due).days
        else:
            return (today_dt - due_dt).days
    except (ValueError, TypeError):
        return 0


def determine_reminder_level(overdue_days: int, previous_max_level: int) -> int:
    """Determine the reminder level (R-61)."""
    if overdue_days > 74:
        new_level = 3
    elif overdue_days > 44:
        new_level = 2
    elif overdue_days > 14:
        new_level = 1
    else:
        new_level = 0
    max_level = previous_max_level + 1
    if new_level > max_level:
        new_level = max_level
    return new_level


def generate_reminder_letter(member: dict, config, level: int, year: int, open_items_lines: list[str], open_amount: float, fee: float) -> str:
    """Generate a reminder letter (F-41)."""
    from .data_types import fmt_amount

    first_name = member.get('first_name', '')
    last_name = member.get('last_name', '')
    street = member.get('street', '')
    zip_code = member.get('zip', '')
    city = member.get('city', '')

    letter_lines = [
        f"{first_name} {last_name}",
        street,
        f"{zip_code} {city}",
        "",
        f"Reminder {level} for the membership fee {year}",
        "",
        f"Dear {first_name} {last_name},",
        "",
        "according to our records the following amounts are still open:",
    ]
    letter_lines.extend(open_items_lines)
    letter_lines.append("")
    total = open_amount + fee
    letter_lines.append(f"Total: {fmt_amount(total)}")
    letter_lines.append("")

    level_messages = {
        1: "Please pay within 30 days.",
        2: "Please pay within 14 days.",
        3: "This is our final notice. Please pay within 10 days.",
    }
    letter_lines.append(level_messages.get(level, ""))
    letter_lines.append("")
    letter_lines.append("SC Example, treasurer")

    return "\n".join(letter_lines) + "\n"
