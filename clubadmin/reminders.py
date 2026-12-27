"""Reminder management module (T11)."""
import os
from typing import List, Dict, Any, Tuple
from datetime import date, timedelta

from clubadmin.data_types import Reminder, OpenItem, Config


def _mget(member, key, default=None):
    """Get attribute from member, handling both dict and dataclass."""
    if isinstance(member, dict):
        return member.get(key, default)
    return getattr(member, key, default)


def _get_config_value(config, key, default=None):
    """Get a value from config, supporting both dict and Config object."""
    if isinstance(config, Config):
        return getattr(config, key, default)
    return config.get(key, default)


def _is_mandate_active(mandate, member, config, today_date):
    """Check if a mandate is active per R-80."""
    if isinstance(mandate, dict):
        status = mandate.get("status", "")
        signed = mandate.get("signed", "")
    else:
        status = mandate.status
        signed = mandate.signed
    if status != "active":
        return False
    if not signed:
        return False
    if date.fromisoformat(signed) > today_date:
        return False
    collection_date_str = _get_config_value(config, "collection_date", "")
    if collection_date_str:
        collection_date = date.fromisoformat(collection_date_str)
        member_left = _mget(member, "left", "")
        if member_left:
            member_left_date = date.fromisoformat(member_left)
            if member_left_date < collection_date:
                return False
    return True


def process_reminders(
    members, open_items, reminders_prev, reminder_blocks,
    config, today, year, mandates=None,
):
    """Process reminders for overdue members."""
    today_date = date.fromisoformat(today)
    due_date_str = _get_config_value(config, "due_date", f"{year}-03-31")
    due_date_date = date.fromisoformat(due_date_str)
    reminder_fees_raw = _get_config_value(config, "reminder_fees", {"1": 0, "2": 10, "3": 20})
    reminder_fees = {int(k): float(v) for k, v in reminder_fees_raw.items()}

    members_dict = {}
    for m in members:
        if isinstance(m, dict):
            members_dict[m.get("member_id", "")] = m
        else:
            members_dict[m.member_id] = m

    blocked_members = set()
    for block in reminder_blocks:
        if isinstance(block, dict):
            blocked_members.add(block.get("member_id", ""))
        else:
            blocked_members.add(block.member_id)

    prev_reminders = {}
    for r in reminders_prev:
        if isinstance(r, dict):
            mid = r.get("member_id", "")
            ryear = int(r.get("year", 0))
            rlevel = int(r.get("level", 0))
            if ryear == year:
                if mid not in prev_reminders or rlevel > prev_reminders[mid]:
                    prev_reminders[mid] = rlevel

    mandate_members = set()
    if mandates:
        for mand in mandates:
            if isinstance(mand, dict):
                mid = mand.get("member_id", "")
            else:
                mid = mand.member_id
            member = members_dict.get(mid)
            if member and _is_mandate_active(mand, member, config, today_date):
                mandate_members.add(mid)

    member_open_items = {}
    for oi in open_items:
        mid = oi.member_id
        if mid not in member_open_items:
            member_open_items[mid] = []
        member_open_items[mid].append(oi)

    reminders = []
    letter_paths = []
    new_items = []

    for member_id in sorted(members_dict.keys()):
        member = members_dict[member_id]
        if not member:
            continue
        if member_id in blocked_members:
            continue
        if member_id in mandate_members:
            continue

        member_items = member_open_items.get(member_id, [])
        total_open = 0.0
        has_year_fee = False
        year_fee_open = 0.0

        for oi in member_items:
            if oi.kind == "fee" and oi.year == year and oi.amount_open > 0:
                has_year_fee = True
                year_fee_open = oi.amount_open
            if oi.kind != "credit" and oi.amount_open > 0:
                total_open += oi.amount_open

        if total_open < 5.00:
            continue
        if not has_year_fee or year_fee_open <= 0:
            continue

        member_joined = _mget(member, "joined", "")
        if member_joined:
            joined_date = date.fromisoformat(member_joined)
            if joined_date > due_date_date:
                effective_due = joined_date + timedelta(days=30)
            else:
                effective_due = due_date_date
        else:
            effective_due = due_date_date

        overdue_days = (today_date - effective_due).days
        if overdue_days <= 0:
            continue

        if overdue_days > 74:
            level = 3
        elif overdue_days > 44:
            level = 2
        elif overdue_days > 14:
            level = 1
        else:
            continue

        prev_level = prev_reminders.get(member_id, 0)
        max_level = prev_level + 1
        if level > max_level:
            level = max_level
        if level <= prev_level:
            continue

        fee_amount = reminder_fees.get(level, 0)
        if fee_amount > 0:
            new_oi = OpenItem(
                member_id=member_id,
                year=year,
                kind="reminder_fee",
                date=today_date.isoformat(),
                amount_original=fee_amount,
                amount_open=fee_amount
            )
            open_items.append(new_oi)
            new_items.append(new_oi)
            total_open += fee_amount

        reminder = Reminder(
            member_id=member_id,
            year=year,
            level=level,
            open_amount=round(total_open - fee_amount, 2),
            fee=fee_amount
        )
        reminders.append(reminder)

        letter_text = generate_letter(member, level, year, member_items, fee_amount, total_open - fee_amount, today)
        letter_paths.append(letter_text)

    return reminders, letter_paths, new_items


def generate_letter(member, level, year, open_items, fee, open_amount, today):
    """Generate a reminder letter text."""
    first_name = _mget(member, "first_name", "")
    last_name = _mget(member, "last_name", "")
    street = _mget(member, "street", "")
    zip_code = _mget(member, "zip", "")
    city = _mget(member, "city", "")

    lines = [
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

    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}
    sorted_items = sorted(open_items, key=lambda oi: (
        oi.year,
        kind_order.get(oi.kind, 99),
        oi.date
    ))

    for oi in sorted_items:
        if oi.kind == "credit" or oi.amount_open <= 0:
            continue
        if oi.kind in ("fee", "event", "reminder_fee", "return_fee"):
            lines.append(f"  {oi.year} {oi.kind} {oi.amount_open:.2f}")

    if fee > 0:
        lines.append(f"  {year} reminder_fee {fee:.2f}")

    total = round(open_amount + fee, 2)
    lines.append("")
    lines.append(f"Total: {total:.2f}")
    lines.append("")

    if level == 1:
        lines.append("Please pay within 30 days.")
    elif level == 2:
        lines.append("Please pay within 14 days.")
    elif level == 3:
        lines.append("This is our final notice. Please pay within 10 days.")

    lines.append("")
    lines.append("SC Example, treasurer")
    lines.append("")

    return "\n".join(lines)
