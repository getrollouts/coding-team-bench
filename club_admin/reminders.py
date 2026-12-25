"""Module T09: Reminder letters.

Implements:
- send_reminders: Section 8, R-60, R-61, R-62, R-63
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

from club_admin.models import Mandate, Member, OpenItem, Reminder, ReminderBlock, ReminderPrev


def round_amount(val: float) -> float:
    """Round to 2 decimals using half-up rounding."""
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def send_reminders(
    open_items: list[OpenItem],
    config: Config,
    reminders_prev: list[ReminderPrev],
    reminder_blocks: list[ReminderBlock],
    mandates: list[Mandate],
    members: list[Member],
    year: int,
) -> tuple[list[Reminder], list[OpenItem]]:
    """Send reminder letters."""
    today = config.today
    due_date = config.due_date
    reminder_fees = config.reminder_fees

    # Build member lookup
    member_lookup = {m.member_id: m for m in members}

    # Build open items by member - only for the current year with amount_open > 0
    items_by_member: dict[str, list[OpenItem]] = defaultdict(list)
    for item in open_items:
        if item.amount_open > 0:
            items_by_member[item.member_id].append(item)

    # Build previous reminder levels by member
    prev_levels: dict[str, int] = defaultdict(int)
    for rp in reminders_prev:
        if rp.year == year:
            prev_levels[rp.member_id] = max(prev_levels[rp.member_id], rp.level)

    # Build blocked members
    blocked_members = {rb.member_id for rb in reminder_blocks}

    # Build active mandates
    active_mandate_members: set[str] = set()
    for m in mandates:
        if m.status == "active" and m.signed <= today:
            active_mandate_members.add(m.member_id)

    reminders: list[Reminder] = []
    new_items: list[OpenItem] = []

    try:
        today_dt = date.fromisoformat(today[:10] if len(today) >= 10 else today)
        due_dt = date.fromisoformat(due_date[:10] if len(due_date) >= 10 else due_date)
    except:
        today_dt = None
        due_dt = None

    for member_id in sorted(items_by_member.keys()):
        if member_id in blocked_members:
            continue
        if member_id in active_mandate_members:
            continue

        member_items = items_by_member[member_id]

        # Check if member has at least one year-fee item for the current year (R-60)
        has_year_fee_item = any(item.kind == 'fee' and item.year == year for item in member_items)
        if not has_year_fee_item:
            continue

        # Calculate total open amount (before reminder fees) - ALL items (R-62 uses F-23)
        total_open = sum(item.amount_open for item in member_items if item.amount_open > 0)

        if total_open < 5.00:
            continue

        # Calculate overdue days per R-60
        member = member_lookup.get(member_id)
        if member:
            joined = member.joined
            if joined and due_dt and today_dt and joined > due_date:
                # Member joined after due date: overdue from (join date + 30 days)
                try:
                    join_dt = date.fromisoformat(joined[:10] if len(joined) >= 10 else joined)
                    overdue_days = (today_dt - (join_dt + timedelta(days=30))).days
                except:
                    overdue_days = 0
            elif due_dt and today_dt:
                overdue_days = (today_dt - due_dt).days
            else:
                overdue_days = 0
        else:
            overdue_days = 0

        # Determine level per R-61
        if overdue_days > 74:
            level = 3
        elif overdue_days > 44:
            level = 2
        elif overdue_days > 14:
            level = 1
        else:
            continue

        # Level can be at most one higher than previous
        prev_level = prev_levels.get(member_id, 0)
        if level > prev_level + 1:
            level = prev_level + 1

        # Only send if level is higher than previous
        if level <= prev_level:
            continue

        fee = float(reminder_fees.get(str(level), 0))

        reminders.append(Reminder(
            member_id=member_id,
            year=year,
            level=level,
            open_amount=round_amount(total_open),
            fee=fee,
        ))

        if fee > 0:
            new_items.append(OpenItem(
                member_id=member_id,
                year=year,
                kind="reminder_fee",
                date=today[:10] if len(today) >= 10 else today,
                amount_original=fee,
                amount_open=fee,
            ))

    return reminders, new_items
