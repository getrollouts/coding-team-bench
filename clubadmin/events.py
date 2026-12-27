"""Event management module (T14)."""
from typing import List, Dict, Any, Union

from clubadmin.data_types import EventParticipant, EventSummary, Registration


def _is_under_12(birth_date: str, event_date: str) -> bool:
    """Check if a person born on birth_date is under 12 on event_date."""
    if not birth_date:
        return False
    by, bm, bd = birth_date.split("-")
    ey, em, ed = event_date.split("-")
    age_years = int(ey) - int(by)
    if int(em) < int(bm) or (int(em) == int(bm) and int(ed) < int(bd)):
        age_years -= 1
    return age_years < 12


def _get_member_field(m, field: str) -> str:
    """Get a field from a member (dict or dataclass)."""
    if isinstance(m, dict):
        return m.get(field, "")
    return getattr(m, field, "")


def _get_reg_field(r, field: str) -> str:
    """Get a field from a registration (dict or dataclass)."""
    if isinstance(r, dict):
        return r.get(field, "")
    return getattr(r, field, "")


def _is_member(m) -> bool:
    """Check if this is a member (has member_id)."""
    if isinstance(m, dict):
        return bool(m.get("member_id"))
    return bool(getattr(m, "member_id", ""))


def _get_event_field(e, field: str) -> str:
    """Get a field from an event (dict or dataclass)."""
    if isinstance(e, dict):
        return e.get(field, "")
    return getattr(e, field, "")


def process_events(
    events: List[Union[Dict[str, Any], Any]],
    registrations: List[Union[Dict[str, Any], Any]],
    members: List[Any],
    config: Dict[str, Any],
    today: str,
) -> tuple:
    """Process event registrations and generate participant/event data.

    Args:
        events: The event list.
        registrations: The registration list.
        members: The current member list.
        config: The application configuration.
        today: The reference date.

    Returns:
        A tuple of (participants, summaries, event_items).
    """
    # Build members lookup - handle both dict and dataclass members
    members_dict = {}
    for m in members:
        mid = _get_member_field(m, "member_id")
        members_dict[mid] = m

    all_participants = []
    all_summaries = []
    all_event_items = []

    for event in events:
        event_id = _get_event_field(event, "event_id")
        event_date = _get_event_field(event, "date")
        capacity = int(_get_event_field(event, "capacity"))
        deadline = _get_event_field(event, "deadline")
        fee_member_val = _get_event_field(event, "fee_member")
        fee_guest_val = _get_event_field(event, "fee_guest")
        name_val = _get_event_field(event, "name")

        is_charged = event_date <= today

        # Get all registrations for this event
        event_regs = [r for r in registrations if _get_reg_field(r, "event_id") == event_id]

        # Sort by registered_at, then by (is_cancellation flag, reg_id)
        # At same time: registrations before cancellations, then by reg_id
        def sort_key(r):
            registered_at = _get_reg_field(r, "registered_at")
            cancelled_at = _get_reg_field(r, "cancelled_at")
            reg_id = _get_reg_field(r, "reg_id")
            is_cancel = 1 if cancelled_at else 0
            return (registered_at, is_cancel, reg_id)

        sorted_regs = sorted(event_regs, key=sort_key)

        # Process registrations and cancellations
        # Only process cancellations that have occurred by today
        places = []  # List of reg_ids with places (in order they got place)
        waitlist = []  # List of reg_ids on waitlist (in order they joined)
        reg_status = {}  # reg_id -> status

        for reg in sorted_regs:
            reg_id = _get_reg_field(reg, "reg_id")
            cancelled_at = _get_reg_field(reg, "cancelled_at")

            # Skip future cancellations (cancelled_at > today)
            if cancelled_at and cancelled_at > today:
                cancelled_at = ""  # Treat as not cancelled yet

            if cancelled_at:
                # This is a cancellation
                if reg_id in reg_status:
                    prev_status = reg_status[reg_id]
                    # Determine if cancelled or cancelled_late
                    if cancelled_at <= deadline:
                        cancel_type = "cancelled"
                    else:
                        cancel_type = "cancelled_late"

                    if prev_status == "place":
                        # Free the place - remove from places list
                        if reg_id in places:
                            places.remove(reg_id)
                        # First on waitlist gets the place
                        if waitlist:
                            next_on_waitlist = waitlist.pop(0)
                            places.append(next_on_waitlist)
                            reg_status[next_on_waitlist] = "place"
                        reg_status[reg_id] = cancel_type
                    elif prev_status == "waitlist":
                        # Remove from waitlist
                        if reg_id in waitlist:
                            waitlist.remove(reg_id)
                        reg_status[reg_id] = "cancelled"
                    else:
                        # Already cancelled or cancelled_late - update status
                        reg_status[reg_id] = cancel_type
                else:
                    # Cancellation without prior registration
                    if cancelled_at <= deadline:
                        reg_status[reg_id] = "cancelled"
                    else:
                        reg_status[reg_id] = "cancelled_late"
            else:
                # New registration
                if len(places) < capacity:
                    places.append(reg_id)
                    reg_status[reg_id] = "place"
                else:
                    waitlist.append(reg_id)
                    reg_status[reg_id] = "waitlist"

        # Now compute fees and build participants
        event_participants = []
        income_members = 0.0
        income_guests = 0.0

        for reg in sorted_regs:
            reg_id = _get_reg_field(reg, "reg_id")
            status = reg_status.get(reg_id, "waitlist")
            member_id = _get_reg_field(reg, "member_id")
            guest_name = _get_reg_field(reg, "guest_name")
            guest_birth_date = _get_reg_field(reg, "guest_birth_date")

            # Compute fee
            fee = 0.0
            if is_charged:
                if member_id:
                    # Member: charge only if place or cancelled_late
                    if status in ("place", "cancelled_late"):
                        member = members_dict.get(member_id)
                        if member:
                            if _get_member_field(member, "status") == "honorary":
                                fee = float(fee_member_val)
                            elif _is_under_12(_get_member_field(member, "birth_date"), event_date):
                                fee = 0.0
                            else:
                                fee = float(fee_member_val)
                        else:
                            fee = float(fee_member_val)
                        if fee > 0:
                            income_members += fee
                            all_event_items.append({
                                "member_id": member_id,
                                "event_id": event_id,
                                "event_date": event_date,
                                "amount": fee,
                            })
                else:
                    # Guest: charge only if place
                    if status == "place":
                        if guest_birth_date and _is_under_12(guest_birth_date, event_date):
                            fee = 0.0
                        else:
                            fee = float(fee_guest_val)
                        if fee > 0:
                            income_guests += fee

            event_participants.append(EventParticipant(
                event_id=event_id,
                reg_id=reg_id,
                member_id=member_id,
                guest_name=guest_name,
                status=status,
                fee=fee,
            ))

        # Sort participants by event_id, then registered_at, then reg_id
        reg_to_reg = {_get_reg_field(r, "reg_id"): r for r in sorted_regs}

        def participant_sort_key(p):
            reg = reg_to_reg.get(p.reg_id, {})
            registered_at = _get_reg_field(reg, "registered_at")
            reg_id = _get_reg_field(reg, "reg_id")
            return (p.event_id, registered_at, reg_id)

        event_participants.sort(key=participant_sort_key)
        all_participants.extend(event_participants)

        # Compute summary
        places_taken = len(places)
        waitlist_count = len(waitlist)

        all_summaries.append(EventSummary(
            event_id=event_id,
            name=name_val,
            date=event_date,
            capacity=capacity,
            places_taken=places_taken,
            waitlist=waitlist_count,
            income_members=round(income_members, 2),
            income_guests=round(income_guests, 2),
        ))

    # Sort all participants globally by event_id, then registered_at, then reg_id
    all_participants.sort(key=participant_sort_key)

    return all_participants, all_summaries, all_event_items


def _participant_sort_key(p):
    """Sort key for participants (used at module level)."""
    return (p.event_id, p.reg_id)  # Simplified - registered_at is in reg_id order
