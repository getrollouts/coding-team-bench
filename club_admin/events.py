"""Module T06: Event management.

Implements:
- process_events: Section 10, R-70, R-71, R-72
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from club_admin.models import Event, EventParticipant, EventSummary, Registration


def round_amount(val: float) -> float:
    """Round to 2 decimals using half-up rounding."""
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _is_under_12(birth_date: str, event_date: str) -> bool:
    """Check if a person is under 12 on the event date."""
    try:
        bd = date.fromisoformat(birth_date)
        ed = date.fromisoformat(event_date)
        birthday_in_event_year = bd.replace(year=ed.year)
        if birthday_in_event_year > ed:
            age = ed.year - bd.year - 1
        else:
            age = ed.year - bd.year
        return age < 12
    except (ValueError, TypeError):
        return False


def _calculate_fee(event, reg, member_status, member_birth_date, event_date):
    """Calculate the fee for a registration according to R-71.
    
    R-71 states:
    - Members pay fee_member, guests fee_guest
    - Children under 12 on the event date (members, or guests with a guest_birth_date) pay 0
    - Honorary members pay fee_member
    
    The under-12 rule applies to ALL members and guests, including honorary members.
    So we check under-12 first, then honorary, then regular.
    """
    if reg.member_id:
        # Children under 12 pay 0 regardless of status (including honorary)
        if member_birth_date and _is_under_12(member_birth_date, event_date):
            return 0.0
        # Honorary members pay fee_member
        if member_status == "honorary":
            return round_amount(event.fee_member)
        # Regular members pay fee_member
        return round_amount(event.fee_member)
    else:
        # Guests
        if reg.guest_birth_date and _is_under_12(reg.guest_birth_date, event_date):
            return 0.0
        return round_amount(event.fee_guest)


def _sort_key_id(reg_id: str):
    """Sort key for IDs following R-03: numeric IDs as numbers, others as text."""
    if reg_id.isdigit():
        return (0, int(reg_id), "")
    return (1, 0, reg_id)


def process_events(events, registrations, members, today):
    """Process event registrations according to R-70, R-71, R-72."""
    member_lookup = {}
    for m in members:
        member_lookup[m.member_id] = (m.status, m.birth_date)

    event_registrations = {}
    for reg in registrations:
        if reg.event_id not in event_registrations:
            event_registrations[reg.event_id] = []
        event_registrations[reg.event_id].append(reg)

    all_participants = []
    all_summaries = []

    for event in sorted(events, key=lambda e: _sort_key_id(e.event_id)):
        event_id = event.event_id
        event_date = event.date
        capacity = event.capacity
        deadline = event.deadline

        regs = event_registrations.get(event_id, [])

        # Create a list of events to process: each registration creates
        # a registration event at registered_at, and if cancelled_at is set
        # and <= today, a cancellation event at cancelled_at
        processing_events = []
        for reg in regs:
            reg_id = reg.reg_id
            processing_events.append({
                'type': 'register',
                'time': reg.registered_at or '',
                'reg_id': reg_id,
                'reg': reg,
            })
            if reg.cancelled_at and reg.cancelled_at <= today:
                processing_events.append({
                    'type': 'cancel',
                    'time': reg.cancelled_at,
                    'reg_id': reg_id,
                    'reg': reg,
                })

        # Sort by time, then type (register before cancel), then reg_id (R-03)
        def sort_key(e):
            is_cancel = 1 if e['type'] == 'cancel' else 0
            return (e['time'], is_cancel, _sort_key_id(e['reg_id']))

        processing_events.sort(key=sort_key)

        reg_status = {}  # reg_id -> status
        places_taken = 0
        # Waitlist is an ordered list of reg_ids
        waitlist = []

        for pe in processing_events:
            reg_id = pe['reg_id']
            reg = pe['reg']
            cancel_time = reg.cancelled_at if pe['type'] == 'cancel' else ''

            if pe['type'] == 'cancel':
                if reg_id in reg_status:
                    prev_status = reg_status[reg_id]
                    if prev_status == "place":
                        places_taken -= 1
                        # First on waitlist gets the place
                        if waitlist:
                            first_waitlist = waitlist.pop(0)
                            reg_status[first_waitlist] = "place"
                            places_taken += 1
                    elif prev_status == "waitlist":
                        waitlist.remove(reg_id)
                    # cancelled_at on or before deadline = cancelled
                    # after deadline = cancelled_late
                    if cancel_time <= deadline:
                        reg_status[reg_id] = "cancelled"
                    else:
                        reg_status[reg_id] = "cancelled_late"
                else:
                    reg_status[reg_id] = "cancelled"
            else:  # register
                # Only process registration if we haven't already assigned a status
                # (i.e., the registration wasn't already moved to place by a prior cancellation)
                if reg_id not in reg_status:
                    if places_taken < capacity:
                        reg_status[reg_id] = "place"
                        places_taken += 1
                    else:
                        reg_status[reg_id] = "waitlist"
                        waitlist.append(reg_id)

        # Now calculate fees and build participants
        for reg in regs:
            reg_id = reg.reg_id
            status = reg_status.get(reg_id, "waitlist")

            # R-72: Only charge if event_date <= today AND status is place or cancelled_late
            fee = 0.0
            if event_date <= today and status in ("place", "cancelled_late"):
                member_info = member_lookup.get(reg.member_id, ("regular", ""))
                member_status = member_info[0] if reg.member_id else ""
                member_birth = member_info[1] if reg.member_id else ""
                fee = _calculate_fee(event, reg, member_status, member_birth, event_date)

            participant = EventParticipant(
                event_id=event_id,
                reg_id=reg_id,
                member_id=reg.member_id,
                guest_name=reg.guest_name,
                status=status,
                fee=fee,
                event_date=event_date,
            )
            all_participants.append(participant)

        # Calculate income
        income_members = 0.0
        income_guests = 0.0
        for reg in regs:
            reg_id = reg.reg_id
            status = reg_status.get(reg_id, "waitlist")
            fee = 0.0
            if event_date <= today and status in ("place", "cancelled_late"):
                member_info = member_lookup.get(reg.member_id, ("regular", ""))
                member_status = member_info[0] if reg.member_id else ""
                member_birth = member_info[1] if reg.member_id else ""
                fee = _calculate_fee(event, reg, member_status, member_birth, event_date)
            if reg.member_id:
                if status in ("place", "cancelled_late"):
                    income_members += fee
            else:
                if status in ("place", "cancelled_late"):
                    income_guests += fee

        summary = EventSummary(
            event_id=event_id,
            name=event.name,
            date=event.date,
            capacity=capacity,
            places_taken=places_taken,
            waitlist=len(waitlist),
            income_members=round_amount(income_members),
            income_guests=round_amount(income_guests),
        )
        all_summaries.append(summary)

    reg_by_id = {r.reg_id: r for r in registrations}
    all_participants.sort(key=lambda p: (
        p.event_id,
        reg_by_id[p.reg_id].registered_at if p.reg_id in reg_by_id else "",
        _sort_key_id(p.reg_id),
    ))

    all_summaries.sort(key=lambda s: _sort_key_id(s.event_id))

    return all_participants, all_summaries
