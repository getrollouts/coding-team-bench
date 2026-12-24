"""Reminders and letters (F-40, F-41)."""
import csv
import os
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from clubadmin.data_types import (
    Member, Config, OpenItem, ReminderRecord, RejectedChange
)


def compute_reminder_level(overdue_days: int, prev_level: int) -> int:
    """Compute the reminder level based on overdue days (R-61).

    Overdue > 14 days: level 1; > 44: level 2; > 74: level 3.
    The new level is at most one higher than the member's highest level
    in reminders_prev.csv for the billed year (no previous reminder = level 0).

    Args:
        overdue_days: Number of overdue days.
        prev_level: Previous highest reminder level.

    Returns:
        The new reminder level (0 if no reminder).
    """
    if overdue_days > 74:
        new_level = 3
    elif overdue_days > 44:
        new_level = 2
    elif overdue_days > 14:
        new_level = 1
    else:
        new_level = 0

    # The new level is at most one higher than previous
    if new_level > prev_level + 1:
        new_level = prev_level + 1

    return new_level


def should_skip_reminder(
    member_id: str,
    reminder_blocks: List[Dict[str, str]],
    open_amount: float,
    active_mandate_members: set,
) -> bool:
    """Determine if a reminder should be skipped (R-62).

    R-62: Skip if member is in reminder_blocks, has active mandate,
    or total open amount < 5.00.

    Args:
        member_id: The member ID.
        reminder_blocks: List of blocked members.
        open_amount: Total open amount.
        active_mandate_members: Set of member IDs with active mandates.

    Returns:
        True if the reminder should be skipped.
    """
    # Check if member is blocked
    blocked_ids = {r['member_id'] for r in reminder_blocks}
    if member_id in blocked_ids:
        return True

    # Check if open amount is below threshold
    if open_amount < 5.00:
        return True

    # Check for active mandate (R-80)
    if member_id in active_mandate_members:
        return True

    return False


def process_reminders(
    members: List[Member],
    config: Config,
    open_items: List[OpenItem],
    reminder_blocks: List[Dict[str, str]],
    reminders_prev: List[Dict[str, str]],
    mandates: List[Dict[str, str]] = None,
) -> Tuple[List[ReminderRecord], List[str]]:
    """Process all reminders.

    Args:
        members: List of Member objects.
        config: Program configuration.
        open_items: List of OpenItem objects.
        reminder_blocks: List of blocked members.
        reminders_prev: Previous reminders from input.
        mandates: List of mandate dicts (optional).

    Returns:
        Tuple of (reminders, letter_paths).
    """
    # Build reminder_prev lookup: member_id -> max level for billed year
    prev_levels = {}
    for r in reminders_prev:
        mid = r['member_id']
        year = int(r['year'])
        level = int(r['level'])
        if year == config.year:
            if mid not in prev_levels or level > prev_levels[mid]:
                prev_levels[mid] = level

    # Build member lookup
    member_lookup = {m.member_id: m for m in members}

    # Build mandate lookup for active mandate check
    active_mandate_members = set()
    if mandates:
        today = config.today
        for m in mandates:
            if m.get('status') == 'active' and m.get('signed', '') <= today:
                mid = m['member_id']
                if mid in member_lookup:
                    member = member_lookup[mid]
                    if not member.left or member.left > m.get('collection_date', ''):
                        active_mandate_members.add(mid)

    # Group open items by member_id - ALL items (for total_open calculation)
    all_items_by_member = {}
    for item in open_items:
        mid = item.member_id
        if mid not in all_items_by_member:
            all_items_by_member[mid] = []
        all_items_by_member[mid].append(item)

    # Group fee items of current year by member_id (for overdue check)
    fee_items_by_member = {}
    for item in open_items:
        if item.kind == 'fee' and item.year == config.year:
            mid = item.member_id
            if mid not in fee_items_by_member:
                fee_items_by_member[mid] = []
            fee_items_by_member[mid].append(item)

    reminders = []
    letter_paths = []

    for member_id in sorted(fee_items_by_member.keys()):
        member = member_lookup.get(member_id)
        if not member:
            continue

        # Calculate total open amount (ALL open items, before reminder fees)
        all_items = all_items_by_member.get(member_id, [])
        total_open = sum(item.amount_open for item in all_items)

        # Check if member should be skipped
        if should_skip_reminder(member_id, reminder_blocks, total_open, active_mandate_members):
            continue

        # Find the due date for overdue calculation (R-60)
        # For members who joined after due_date: join_date + 30 days
        join_date = member.joined
        if join_date and join_date > config.due_date:
            try:
                join_dt = datetime.strptime(join_date, "%Y-%m-%d")
                due_date = join_dt + timedelta(days=30)
                due_date_str = due_date.strftime("%Y-%m-%d")
            except (ValueError, TypeError):
                due_date_str = config.due_date
        else:
            due_date_str = config.due_date

        # Calculate overdue days
        try:
            today_dt = datetime.strptime(config.today, "%Y-%m-%d")
            due_dt = datetime.strptime(due_date_str, "%Y-%m-%d")
            overdue_days = (today_dt - due_dt).days
        except (ValueError, TypeError):
            overdue_days = 0

        if overdue_days <= 0:
            continue

        # Get previous level
        prev_level = prev_levels.get(member_id, 0)

        # Compute new level
        new_level = compute_reminder_level(overdue_days, prev_level)

        # R-61: If resulting level is not higher than previous, no reminder sent
        if new_level <= prev_level:
            continue

        # Get reminder fee for this level
        reminder_fees = config.reminder_fees
        fee = float(reminder_fees.get(str(new_level), 0))

        # Create reminder record
        reminders.append(ReminderRecord(
            member_id=member_id,
            year=config.year,
            level=new_level,
            open_amount=round(total_open, 2),
            fee=round(fee, 2),
        ))

        # Add reminder_fee open item
        if fee > 0:
            open_items.append(OpenItem(
                member_id=member_id,
                year=config.year,
                kind='reminder_fee',
                date=config.today,
                amount_original=fee,
                amount_open=fee,
            ))

        # Create letter path
        letter_path = os.path.join('letters', f'{member_id}.txt')
        letter_paths.append(letter_path)

    # Sort reminders by member_id for consistent output
    reminders.sort(key=lambda r: r.member_id)

    return reminders, letter_paths


def write_reminders(
    reminders: List[ReminderRecord],
    output_dir: str,
) -> None:
    """Write reminders.csv to output_dir.

    Args:
        reminders: List of ReminderRecord objects.
        output_dir: Path to the output directory.
    """
    output_path = os.path.join(output_dir, "reminders.csv")
    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["member_id", "year", "level", "open_amount", "fee"])
        for r in reminders:
            writer.writerow([
                r.member_id,
                r.year,
                r.level,
                f"{r.open_amount:.2f}",
                f"{r.fee:.2f}",
            ])


def write_reminder_letter(
    member: Member,
    reminder: ReminderRecord,
    open_items: List[OpenItem],
    output_dir: str,
) -> None:
    """Write a reminder letter to letters/<member_id>.txt.

    Args:
        member: The Member object.
        reminder: The ReminderRecord.
        open_items: List of OpenItem objects.
        output_dir: Path to the output directory.
    """
    letters_dir = os.path.join(output_dir, "letters")
    os.makedirs(letters_dir, exist_ok=True)

    # Get open items for this member, sorted by R-30
    member_items = [item for item in open_items if item.member_id == member.member_id]
    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}
    member_items.sort(key=lambda x: (x.year, kind_order.get(x.kind, 99), x.date))

    # Build letter content
    lines = []
    lines.append(f"{member.first_name} {member.last_name}")
    lines.append(member.street)
    lines.append(f"{member.zip} {member.city}")
    lines.append("")
    lines.append(f"Reminder {reminder.level} for the membership fee {reminder.year}")
    lines.append("")
    lines.append(f"Dear {member.first_name} {member.last_name},")
    lines.append("")
    lines.append("according to our records the following amounts are still open:")

    for item in member_items:
        if item.amount_open > 0:
            lines.append(f"  {item.year} {item.kind} {item.amount_open:.2f}")


    total = reminder.open_amount + reminder.fee
    lines.append("")
    lines.append(f"Total: {total:.2f}")
    lines.append("")

    # Level-specific message
    messages = {
        1: "Please pay within 30 days.",
        2: "Please pay within 14 days.",
        3: "This is our final notice. Please pay within 10 days.",
    }
    lines.append(messages.get(reminder.level, ""))
    lines.append("")
    lines.append("SC Example, treasurer")
    lines.append("")  # Ending newline

    letter_path = os.path.join(letters_dir, f"{member.member_id}.txt")
    with open(letter_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def write_all_reminder_letters(
    members: List[Member],
    reminders: List[ReminderRecord],
    open_items: List[OpenItem],
    output_dir: str,
) -> List[str]:
    """Write all reminder letters.

    Args:
        members: List of Member objects.
        reminders: List of ReminderRecord objects.
        open_items: List of OpenItem objects.
        output_dir: Path to the output directory.

    Returns:
        List of letter paths written.
    """
    member_lookup = {m.member_id: m for m in members}
    letter_paths = []

    for reminder in reminders:
        member = member_lookup.get(reminder.member_id)
        if member:
            write_reminder_letter(member, reminder, open_items, output_dir)
            letter_paths.append(os.path.join('letters', f'{reminder.member_id}.txt'))

    return letter_paths
