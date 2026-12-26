"""Reminder management for the club administration system.

Implements T10:
- T10: Determine overdue items, calculate reminder levels, produce reminders.csv and letter files
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict


def process_reminders(members: List[Dict[str, str]], open_items: List[Dict[str, str]],
                      owed: List[Dict[str, str]], config: Dict[str, Any],
                      reminders_prev: List[Dict[str, str]],
                      reminder_blocks: List[Dict[str, str]],
                      mandates: List[Dict[str, str]]) -> tuple:
    """Process reminders for overdue members.

    R-60: Determine due items.
    R-61: Calculate reminder levels.
    R-62: Skip blocked members, members with active mandates, open amount < 5.00.
    R-63: Add reminder_fee items.

    Returns:
        A tuple of (reminders, letters, reminder_fee_items).
    """
    year = config["year"]
    today = datetime.strptime(config["today"], "%Y-%m-%d")
    due_date = datetime.strptime(config["due_date"], "%Y-%m-%d")
    reminder_fees = config.get("reminder_fees", {})

    members_by_id = {m["member_id"]: m for m in members}
    blocked_members = set(r["member_id"] for r in reminder_blocks)

    # Build active mandates set
    active_mandate_members = set()
    collection_date = datetime.strptime(config["collection_date"], "%Y-%m-%d")
    for mand in mandates:
        if mand.get("status") == "active" and mand.get("signed", ""):
            signed_date = datetime.strptime(mand["signed"], "%Y-%m-%d")
            if signed_date <= today:
                member_id = mand["member_id"]
                member = members_by_id.get(member_id, {})
                left = member.get("left", "")
                if not left or datetime.strptime(left, "%Y-%m-%d") > collection_date:
                    active_mandate_members.add(member_id)

    # Check if there are any previous reminders at all (not just for this year)
    has_any_prev_reminder = len(reminders_prev) > 0

    # Build previous reminder levels per member per year
    prev_levels = {}
    for r in reminders_prev:
        if int(r["year"]) == year:
            member_id = r["member_id"]
            level = int(r["level"])
            if level > prev_levels.get(member_id, 0):
                prev_levels[member_id] = level

    reminders = []
    reminder_fee_items = []
    letters = {}

    # Group open items by member_id
    items_by_member = defaultdict(list)
    for item in open_items:
        items_by_member[item["member_id"]].append(item)

    for member_id, member_items in items_by_member.items():
        member = members_by_id.get(member_id, {})

        if member_id in blocked_members:
            continue
        if member_id in active_mandate_members:
            continue

        # Calculate total open amount (before reminder fees)
        total_open = sum(float(item["amount_open"]) for item in member_items if float(item["amount_open"]) > 0)

        if total_open < 5.00:
            continue

        # Find year-fee items of the billed year that are still open
        year_fee_items = [item for item in member_items
                         if item["kind"] == "fee" and int(item["year"]) == year]

        if not year_fee_items:
            continue

        # R-60: Calculate overdue days
        joined_date_str = member.get("joined", "")
        if joined_date_str:
            joined_date = datetime.strptime(joined_date_str, "%Y-%m-%d")
            if joined_date > due_date:
                reference_date = joined_date + timedelta(days=30)
            else:
                reference_date = due_date
        else:
            reference_date = due_date

        overdue_days = (today - reference_date).days

        if overdue_days <= 0:
            continue

        # R-61: Calculate level
        if overdue_days > 74:
            level = 3
        elif overdue_days > 44:
            level = 2
        elif overdue_days > 14:
            level = 1
        else:
            continue

        # New level at most one higher than previous level
        # The cap applies if there's any previous reminder (first round = no cap)
        prev_level = prev_levels.get(member_id, 0)
        if has_any_prev_reminder and level > prev_level + 1:
            level = prev_level + 1

        # If new level is not higher than previous, no reminder
        if level <= prev_level:
            continue

        # Get reminder fee
        fee = float(reminder_fees.get(str(level), 0))

        reminders.append({
            "member_id": member_id,
            "year": str(year),
            "level": str(level),
            "open_amount": f"{total_open:.2f}",
            "fee": f"{fee:.2f}",
        })

        # Create reminder_fee item
        if fee > 0:
            today_str = config["today"]
            reminder_fee_items.append({
                "member_id": member_id,
                "year": year,
                "kind": "reminder_fee",
                "date": today_str,
                "amount_original": fee,
                "amount_open": fee,
            })

        # Generate letter
        first_name = member.get("first_name", "")
        last_name = member.get("last_name", "")
        street = member.get("street", "")
        zip_code = member.get("zip", "")
        city = member.get("city", "")

        lines_list = []
        lines_list.append(f"{first_name} {last_name}")
        lines_list.append(street)
        lines_list.append(f"{zip_code} {city}")
        lines_list.append("")
        lines_list.append(f"Reminder {level} for the membership fee {year}")
        lines_list.append("")
        lines_list.append(f"Dear {first_name} {last_name},")
        lines_list.append("")
        lines_list.append("according to our records the following amounts are still open:")

        for item in member_items:
            if float(item["amount_open"]) > 0:
                lines_list.append(f"  {item['year']} {item['kind']} {float(item['amount_open']):.2f}")

        if fee > 0:
            lines_list.append(f"  {year} reminder_fee {fee:.2f}")

        total_with_fee = total_open + fee
        lines_list.append("")
        lines_list.append(f"Total: {total_with_fee:.2f}")
        lines_list.append("")

        if level == 1:
            lines_list.append("Please pay within 30 days.")
        elif level == 2:
            lines_list.append("Please pay within 14 days.")
        elif level == 3:
            lines_list.append("This is our final notice. Please pay within 10 days.")

        lines_list.append("")
        lines_list.append("SC Example, treasurer")

        letter = "\n".join(lines_list) + "\n"
        letters[member_id + ".txt"] = letter

    reminders.sort(key=lambda x: x["member_id"])
    return reminders, letters, reminder_fee_items


def generate_reminder_letter(member: Dict[str, str], reminder: Dict[str, str],
                             open_items: List[Dict[str, str]], config: Dict[str, Any]) -> str:
    """Generate a reminder letter for a member.

    Args:
        member: Member dictionary.
        reminder: Reminder dictionary.
        open_items: List of open item dictionaries.
        config: Configuration dictionary.

    Returns:
        The letter content as a string.
    """
    return ""


def identify_overdue_items(members: List[Dict[str, str]], open_items: List[Dict[str, str]],
                           config: Dict[str, Any],
                           reminder_blocks: List[Dict[str, str]],
                           mandates: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    """Identify overdue year-fee items and determine which members qualify for reminders.

    Implements R-60 and R-62:
    - R-60: A fee item is overdue if today - due_date > 0 days (for members who joined after
      due_date: today - (join_date + 30 days)).
    - R-62: Skip members who are in reminder_blocks.csv, have an active mandate (R-80),
      or whose total open amount (before reminder fees) is below 5.00.

    This function does NOT calculate reminder levels (R-61) or produce output files.
    It produces intermediate data identifying which members qualify for reminders
    and their open amounts.

    Args:
        members: List of member dictionaries.
        open_items: List of open item dictionaries.
        config: Configuration dictionary with 'year', 'today', 'due_date', 'collection_date'.
        reminder_blocks: List of blocked member dictionaries.
        mandates: List of mandate dictionaries.

    Returns:
        A list of dictionaries, one per member that qualifies for reminders, with:
        - member_id: the member's ID
        - open_amount: total open amount formatted as string with 2 decimals
    """
    year = config["year"]
    today = datetime.strptime(config["today"], "%Y-%m-%d")
    due_date = datetime.strptime(config["due_date"], "%Y-%m-%d")

    members_by_id = {m["member_id"]: m for m in members}
    blocked_members = set(r["member_id"] for r in reminder_blocks)

    # Build active mandates set (R-80 criteria)
    active_mandate_members = set()
    if "collection_date" in config:
        collection_date = datetime.strptime(config["collection_date"], "%Y-%m-%d")
        for mand in mandates:
            if mand.get("status") == "active" and mand.get("signed", ""):
                signed_date = datetime.strptime(mand["signed"], "%Y-%m-%d")
                if signed_date <= today:
                    member_id = mand["member_id"]
                    member = members_by_id.get(member_id, {})
                    left = member.get("left", "")
                    if not left or datetime.strptime(left, "%Y-%m-%d") > collection_date:
                        active_mandate_members.add(member_id)

    # Group open items by member_id
    items_by_member = defaultdict(list)
    for item in open_items:
        items_by_member[item["member_id"]].append(item)

    result = []

    for member_id, member_items in items_by_member.items():
        member = members_by_id.get(member_id, {})

        # R-62: Skip blocked members
        if member_id in blocked_members:
            continue

        # R-62: Skip members with active mandate
        if member_id in active_mandate_members:
            continue

        # Calculate total open amount (before reminder fees)
        total_open = sum(float(item["amount_open"]) for item in member_items if float(item["amount_open"]) > 0)

        # R-62: Skip members whose total open amount is below 5.00
        if total_open < 5.00:
            continue

        # Find year-fee items of the billed year that are still open
        year_fee_items = [item for item in member_items
                         if item["kind"] == "fee" and int(item["year"]) == year]

        # No year-fee items of the billed year means not overdue
        if not year_fee_items:
            continue

        # R-60: Calculate overdue days
        joined_date_str = member.get("joined", "")
        if joined_date_str:
            joined_date = datetime.strptime(joined_date_str, "%Y-%m-%d")
            if joined_date > due_date:
                reference_date = joined_date + timedelta(days=30)
            else:
                reference_date = due_date
        else:
            reference_date = due_date

        overdue_days = (today - reference_date).days

        # Not overdue if overdue_days <= 0
        if overdue_days <= 0:
            continue

        # This member qualifies for a reminder
        result.append({
            "member_id": member_id,
            "open_amount": f"{total_open:.2f}",
        })

    # Sort by member_id
    result.sort(key=lambda x: x["member_id"])
    return result
