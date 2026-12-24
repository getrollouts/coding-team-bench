"""Open items management (F-24)."""
import csv
import os
from typing import List, Dict, Optional
from clubadmin.data_types import Member, Config, FeeRecord, OpenItem


def _compute_event_fee(member: Member, event: Dict[str, str], today: str) -> float:
    """Compute the event fee for a member (R-71, R-72).

    Args:
        member: The Member object.
        event: Event dict with fee_member, fee_guest, date, etc.
        today: Today's date string.

    Returns:
        The fee amount (0.00 if not charged or fee is 0).
    """
    event_date = event["date"]
    fee_member = float(event.get("fee_member", 0) or 0)
    fee_guest = float(event.get("fee_guest", 0) or 0)

    # R-72: Only events with date <= today are charged
    if event_date > today:
        return 0.0

    # R-71: Children under 12 on event date pay 0
    if member.birth_date:
        from datetime import datetime
        try:
            birth = datetime.strptime(member.birth_date, "%Y-%m-%d")
            evt = datetime.strptime(event_date, "%Y-%m-%d")
            age = (evt - birth).days // 365
            if age < 12:
                return 0.0
        except (ValueError, TypeError):
            pass

    # Honorary members pay fee_member
    if member.status == "honorary":
        return fee_member

    return fee_member


def _process_event_registrations(
    members: List[Member],
    events: List[Dict[str, str]],
    registrations: List[Dict[str, str]],
    config: Config,
) -> List[OpenItem]:
    """Process event registrations and create event items (R-70 to R-72).

    Args:
        members: List of Member objects.
        events: List of event dicts from events.csv.
        registrations: List of registration dicts from registrations.csv.
        config: Program configuration.

    Returns:
        List of OpenItem objects for event fees.
    """
    event_items = []
    today = config.today

    # Build member lookup
    member_lookup = {m.member_id: m for m in members}

    # Process registrations per event
    for event in events:
        event_id = event["event_id"]
        event_date = event["date"]
        capacity = int(event.get("capacity", 0) or 0)

        # Get registrations for this event
        event_regs = [r for r in registrations if r["event_id"] == event_id]

        # Sort by registered_at, then by reg_id
        # For same timestamp, registrations come before cancellations
        def reg_sort_key(r):
            registered_at = r.get("registered_at", "")
            cancelled_at = r.get("cancelled_at", "")
            reg_id = r.get("reg_id", "")
            is_cancelled = 0 if not cancelled_at else 1
            return (registered_at, is_cancelled, reg_id)

        event_regs.sort(key=reg_sort_key)

        # Process places and waitlist
        places = []
        waitlist = []
        reg_status = {}  # reg_id -> status

        for reg in event_regs:
            reg_id = reg["reg_id"]
            member_id = reg.get("member_id", "")
            cancelled_at = reg.get("cancelled_at", "")

            if cancelled_at:
                # This is a cancellation
                if reg_id in reg_status:
                    status = reg_status[reg_id]
                    if status == "place":
                        # Free a place
                        places.pop(places.index(reg_id))
                        # First on waitlist gets the place
                        if waitlist:
                            next_reg = waitlist.pop(0)
                            places.append(next_reg)
                            reg_status[next_reg] = "place"
                        reg_status[reg_id] = "cancelled"
                    elif status == "waitlist":
                        # Remove from waitlist
                        waitlist.remove(reg_id)
                        reg_status[reg_id] = "cancelled"
                    else:
                        reg_status[reg_id] = "cancelled"
                else:
                    reg_status[reg_id] = "cancelled"
            else:
                # This is a registration
                if len(places) < capacity:
                    places.append(reg_id)
                    reg_status[reg_id] = "place"
                else:
                    waitlist.append(reg_id)
                    reg_status[reg_id] = "waitlist"

        # Now create event items for members with place or cancelled_late
        for reg in event_regs:
            reg_id = reg["reg_id"]
            status = reg_status.get(reg_id, "waitlist")
            member_id = reg.get("member_id", "")

            # Skip guests (no member_id)
            if not member_id or member_id not in member_lookup:
                continue

            # Only charge for 'place' or 'cancelled_late'
            if status not in ("place", "cancelled_late"):
                continue

            member = member_lookup[member_id]
            fee = _compute_event_fee(member, event, today)

            if fee > 0:
                item_date = event_date
                item_year = int(item_date[:4])

                event_items.append(OpenItem(
                    member_id=member_id,
                    year=item_year,
                    kind="event",
                    date=item_date,
                    amount_original=fee,
                    amount_open=fee,
                    event_id=event_id,
                ))

    return event_items


def create_open_items(
    members: List[Member],
    config: Config,
    fee_records: List[FeeRecord],
    open_items_prev: List[Dict[str, str]],
    events: Optional[List[Dict[str, str]]] = None,
    registrations: Optional[List[Dict[str, str]]] = None,
) -> List[OpenItem]:
    """Create open items for all members.

    Args:
        members: List of Member objects.
        config: Program configuration.
        fee_records: List of FeeRecord objects from fee computation.
        open_items_prev: Previous year open items from input.
        events: List of event dicts from events.csv (optional).
        registrations: List of registration dicts from registrations.csv (optional).

    Returns:
        List of OpenItem objects.
    """
    open_items = []

    # Build a lookup for member join dates
    member_joined = {}
    for m in members:
        member_joined[m.member_id] = m.joined

    # 1. Add previous year open items from open_items_prev.csv
    #    These are dated 01-01 of their year
    for row in open_items_prev:
        member_id = row["member_id"]
        year = int(row["year"])
        kind = row["kind"]
        amount = float(row["amount"])

        item_date = f"{year}-01-01"

        open_items.append(OpenItem(
            member_id=member_id,
            year=year,
            kind=kind,
            date=item_date,
            amount_original=amount,
            amount_open=amount,
        ))

    # 2. Add fee items for the billed year (from F-10, if fee > 0)
    #    Dated 01-01 of the year or the join date if later
    billed_year = config.year
    for fr in fee_records:
        if fr.fee > 0:
            member_id = fr.member_id
            # Determine the date: 01-01 of the year or join date if later
            join_date = member_joined.get(member_id, "")
            if join_date and join_date > f"{billed_year}-01-01":
                item_date = join_date
            else:
                item_date = f"{billed_year}-01-01"

            open_items.append(OpenItem(
                member_id=member_id,
                year=billed_year,
                kind="fee",
                date=item_date,
                amount_original=fr.fee,
                amount_open=fr.fee,
            ))

    # 3. Add event items from registrations (R-72)
    if events and registrations:
        event_items = _process_event_registrations(
            members, events, registrations, config
        )
        open_items.extend(event_items)

    # 4. Sort items according to R-30 order within each member:
    #    - older year first
    #    - within a year: fee, event, return_fee, reminder_fee
    #    - then by date
    #    - then by event_id
    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}

    def sort_key(item):
        ko = kind_order.get(item.kind, 99)
        event_id = item.event_id if item.event_id is not None else ""
        return (item.member_id, item.year, ko, item.date, event_id)

    open_items.sort(key=sort_key)

    return open_items


def write_open_items(
    open_items: List[OpenItem],
    output_dir: str,
) -> None:
    """Write open_items.csv to output_dir.

    Args:
        open_items: List of OpenItem objects.
        output_dir: Path to the output directory.
    """
    # Sort items according to R-30 order
    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}
    def sort_key(item):
        ko = kind_order.get(item.kind, 99)
        event_id = item.event_id if item.event_id is not None else ""
        return (item.member_id, item.year, ko, item.date, event_id)
    open_items.sort(key=sort_key)
    
    output_path = os.path.join(output_dir, "open_items.csv")
    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["member_id", "year", "kind", "date",
                         "amount_original", "amount_open"])
        for item in open_items:
            # Only include items with amount_open > 0
            if item.amount_open > 0:
                writer.writerow([
                    item.member_id,
                    item.year,
                    item.kind,
                    item.date,
                    f"{item.amount_original:.2f}",
                    f"{item.amount_open:.2f}",
                ])
