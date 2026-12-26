"""Event processing for the club administration system.

Implements T13:
- T13: Process events and registrations, produce event_participants.csv, events_summary.csv
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, date
from decimal import Decimal, ROUND_HALF_UP


def round_amount(value: float) -> float:
    """Round a value to 2 decimal places using half-up rounding."""
    return float(Decimal(str(value)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def get_fee_class_for_member(member: Dict[str, str], event_date: str) -> str:
    """Determine the fee class for a member on a given event date.
    
    R-20: Fee class determination.
    - honorary if status is honorary
    - youth if younger than 18 on that day
    - student if status is student
    - pensioner if status is pensioner or 65 or older
    - adult otherwise
    
    Age changes on the birthday (a member born 2008-03-10 is 18 from 2026-03-10).
    """
    status = member.get('status', '')
    birth_date_str = member.get('birth_date', '')
    
    if status == 'honorary':
        return 'honorary'
    
    if birth_date_str:
        birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
        event_date_dt = datetime.strptime(event_date, '%Y-%m-%d').date()
        age = event_date_dt.year - birth_date.year
        if (event_date_dt.month, event_date_dt.day) < (birth_date.month, birth_date.day):
            age -= 1
        
        if age < 18:
            return 'youth'
    
    if status == 'student':
        return 'student'
    
    if status == 'pensioner':
        return 'pensioner'
    
    if birth_date_str:
        birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
        event_date_dt = datetime.strptime(event_date, '%Y-%m-%d').date()
        age = event_date_dt.year - birth_date.year
        if (event_date_dt.month, event_date_dt.day) < (birth_date.month, birth_date.day):
            age -= 1
        if age >= 65:
            return 'pensioner'
    
    return 'adult'


def compute_price(member: Dict[str, str], event: Dict[str, str], is_guest: bool,
                  guest_birth_date: str, event_date: str, fee_class: str) -> float:
    """Compute the price for a registration.
    
    R-71: 
    - Members pay fee_member
    - Guests pay fee_guest
    - Children under 12 on the event date pay 0
    - Honorary members pay fee_member
    """
    if is_guest:
        base_fee = float(event.get('fee_guest', 0))
        # Check if guest is under 12
        if guest_birth_date:
            guest_bd = datetime.strptime(guest_birth_date, '%Y-%m-%d').date()
            event_dt = datetime.strptime(event_date, '%Y-%m-%d').date()
            age = event_dt.year - guest_bd.year
            if (event_dt.month, event_dt.day) < (guest_bd.month, guest_bd.day):
                age -= 1
            if age < 12:
                return 0.0
        return base_fee
    else:
        base_fee = float(event.get('fee_member', 0))
        # Check if member is under 12
        birth_date_str = member.get('birth_date', '')
        if birth_date_str:
            birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
            event_dt = datetime.strptime(event_date, '%Y-%m-%d').date()
            age = event_dt.year - birth_date.year
            if (event_dt.month, event_dt.day) < (birth_date.month, birth_date.day):
                age -= 1
            if age < 12:
                return 0.0
        return base_fee


def process_events(members: List[Dict[str, str]], events: List[Dict[str, str]],
                   registrations: List[Dict[str, str]], config: Dict[str, Any]) -> tuple:
    """Process events and registrations.

    R-70: Process registrations and cancellations in time order.
    R-71: Determine prices.
    R-72: Charge events with date <= today.

    Args:
        members: List of current member dictionaries.
        events: List of event dictionaries.
        registrations: List of registration dictionaries.
        config: Configuration dictionary.

    Returns:
        A tuple of (participants, summaries, event_fee_items).
    """
    today = config.get('today', '')
    year = config.get('year', 2026)
    
    # Build a lookup for members by member_id
    members_by_id = {m['member_id']: m for m in members}
    
    # Build a lookup for events by event_id
    events_by_id = {e['event_id']: e for e in events}
    
    # Build a lookup for registrations by reg_id
    registrations_by_id = {r['reg_id']: r for r in registrations}
    
    # Build event data structures
    event_data = {}
    for event in events:
        eid = event['event_id']
        capacity = int(event.get('capacity', 0))
        event_data[eid] = {
            'event': event,
            'capacity': capacity,
            'places': {},  # reg_id -> True (active place)
            'waitlist': [],  # list of reg_ids in order
        }
    
    # Create a list of all actions (registrations and cancellations) to process
    # R-70: Process in time order; at same time, registrations before cancellations, then by reg_id
    actions = []
    for reg in registrations:
        reg_id = reg['reg_id']
        event_id = reg['event_id']
        registered_at = reg.get('registered_at', '')
        cancelled_at = reg.get('cancelled_at', '')
        
        # A registration is always an action at registered_at
        actions.append({
            'type': 'register',
            'reg_id': reg_id,
            'event_id': event_id,
            'time': registered_at,
            'cancel_time': cancelled_at,
        })
        
        # If there's a cancellation (cancelled_at not empty and date <= today), add a cancel action
        if cancelled_at and cancelled_at.strip():
            # Check if cancelled_at date <= today
            cancel_date = cancelled_at[:10]  # Extract date part
            if cancel_date <= today:
                actions.append({
                    'type': 'cancel',
                    'reg_id': reg_id,
                    'event_id': event_id,
                    'time': cancelled_at,
                    'cancel_time': cancelled_at,
                })
    
    # Sort actions: by time, then registration before cancellation, then by reg_id
    def action_sort_key(action):
        time_str = action['time']
        type_priority = 0 if action['type'] == 'register' else 1
        return (time_str, type_priority, action['reg_id'])
    
    actions.sort(key=action_sort_key)
    
    # Process all actions
    for action in actions:
        reg_id = action['reg_id']
        event_id = action['event_id']
        edata = event_data[event_id]
        
        if action['type'] == 'register':
            # Registration: allocate place or waitlist
            if len(edata['places']) < edata['capacity']:
                edata['places'][reg_id] = True
            else:
                edata['waitlist'].append(reg_id)
        
        elif action['type'] == 'cancel':
            # Check if this is a late cancellation
            cancel_date = action['cancel_time'][:10]
            event = edata['event']
            deadline = event.get('deadline', '')
            is_late = cancel_date > deadline
            
            # Check if the registration had a place
            if reg_id in edata['places']:
                del edata['places'][reg_id]
                # Free the place: first on waitlist gets it
                if edata['waitlist']:
                    next_reg_id = edata['waitlist'].pop(0)
                    edata['places'][next_reg_id] = True
            elif reg_id in edata['waitlist']:
                # Cancellation of a waitlist registration
                edata['waitlist'].remove(reg_id)
            # If already cancelled or not found, nothing to do
    
    # Now build the output
    participants = []
    summaries = []
    event_fee_items = []
    
    for event in events:
        eid = event['event_id']
        edata = event_data[eid]
        event_date = event.get('date', '')
        capacity = edata['capacity']
        
        # Count places and waitlist
        places_count = len(edata['places'])
        waitlist_count = len(edata['waitlist'])
        
        # Calculate income
        income_members = 0.0
        income_guests = 0.0
        
        # Process all registrations for this event
        event_registrations = [r for r in registrations if r['event_id'] == eid]
        
        for reg in event_registrations:
            reg_id = reg['reg_id']
            member_id = reg.get('member_id', '')
            guest_name = reg.get('guest_name', '')
            guest_birth_date = reg.get('guest_birth_date', '')
            registered_at = reg.get('registered_at', '')
            cancelled_at = reg.get('cancelled_at', '')
            
            is_guest = (not member_id or member_id.strip() == '')
            
            # Determine status
            if reg_id in edata['places']:
                status = 'place'
            elif reg_id in edata['waitlist']:
                status = 'waitlist'
            else:
                # Was cancelled (not in places or waitlist anymore)
                if cancelled_at and cancelled_at.strip():
                    cancel_date = cancelled_at[:10]
                    if cancel_date <= today:
                        deadline = event.get('deadline', '')
                        if cancel_date > deadline:
                            status = 'cancelled_late'
                        else:
                            status = 'cancelled'
                    else:
                        status = 'cancelled'  # future cancellation not processed
                else:
                    status = 'cancelled'  # shouldn't happen, but safe default
            
            # Compute price
            if is_guest:
                price = compute_price(None, event, True, guest_birth_date, event_date, '')
            else:
                if member_id and member_id in members_by_id:
                    member = members_by_id[member_id]
                    fee_class = get_fee_class_for_member(member, event_date)
                    price = compute_price(member, event, False, '', event_date, fee_class)
                else:
                    price = 0.0
            
            price = round_amount(price)
            
            # R-72: Only charge events with date <= today
            charged_price = 0.0
            if status in ('place', 'cancelled_late') and event_date <= today:
                if not is_guest:
                    if price > 0:
                        charged_price = price
                        income_members += price
                        # Create event fee item
                        event_fee_items.append({
                            'member_id': member_id,
                            'year': int(year),
                            'kind': 'event',
                            'date': event_date,
                            'amount_original': price,
                            'amount_open': price,
                            'event_id': eid,
                        })
                else:
                    if price > 0:
                        charged_price = price
                        income_guests += price
                        # Create event fee item for guest (for journal entry only, not added to open_items)
                        guest_num = len([p for p in participants if p.get('guest_name')])
                        guest_id = f"G{guest_num + 1:04d}"
                        event_fee_items.append({
                            'member_id': guest_id,
                            'year': int(year),
                            'kind': 'event',
                            'date': event_date,
                            'amount_original': price,
                            'amount_open': price,
                            'event_id': eid,
                            '_is_guest': True,
                            'reg_id': reg_id,
                        })
            
            participants.append({
                'event_id': eid,
                'reg_id': reg_id,
                'member_id': member_id,
                'guest_name': guest_name,
                'status': status,
                'fee': f"{charged_price:.2f}",
            })
        
        # Calculate summary income
        summaries.append({
            'event_id': eid,
            'name': event.get('name', ''),
            'date': event_date,
            'capacity': capacity,
            'places_taken': places_count,
            'waitlist': waitlist_count,
            'income_members': f"{income_members:.2f}",
            'income_guests': f"{income_guests:.2f}",
        })
    
    # Sort participants by event_id, then registered_at, then reg_id (F-60)
    def participant_sort_key(p):
        reg_id = p['reg_id']
        reg = registrations_by_id.get(reg_id, {})
        registered_at = reg.get('registered_at', '')
        return (p['event_id'], registered_at, reg_id)
    
    participants.sort(key=participant_sort_key)
    
    # Sort summaries by event_id (F-61)
    summaries.sort(key=lambda s: s['event_id'])
    
    return participants, summaries, event_fee_items
