"""T11: Events: registration processing, capacity, waiting list, and fees.

Implements:
- R-70: Places
- R-71: Price
- R-72: Charging
- F-60: event_participants.csv
- F-61: events_summary.csv
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

from club_admin.datatypes import EventParticipant, EventSummary
from club_admin.io import write_csv_file


def _round2(value: float) -> float:
    """Round a float to 2 decimal places using half-up rounding."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def _get_members_df(members_data) -> pd.DataFrame:
    """Convert members data (list of Member or DataFrame) to a DataFrame."""
    if isinstance(members_data, pd.DataFrame):
        return members_data
    if isinstance(members_data, list):
        if not members_data:
            return pd.DataFrame(columns=['member_id', 'birth_date', 'status'])
        records = []
        for m in members_data:
            records.append({
                'member_id': m.member_id,
                'birth_date': m.birth_date,
                'status': m.status,
            })
        return pd.DataFrame(records)
    return pd.DataFrame(columns=['member_id', 'birth_date', 'status'])


def _compute_fee(member_id, guest_name, guest_birth_date,
                 event_date, fee_member, fee_guest, members_df):
    """Compute the fee for a registration per R-71.
    
    R-71: Members pay fee_member, guests fee_guest. Children under 12 on the
    event date pay 0. Honorary members pay fee_member. Passive members pay fee_member (same as regular members).
    """
    is_nan = isinstance(member_id, float) and (member_id != member_id)  # NaN check
    if member_id and not is_nan:
        member_row = members_df[members_df['member_id'] == member_id]
        if member_row.empty:
            return 0.0
        status = member_row.iloc[0]['status']
        birth_date = member_row.iloc[0]['birth_date']

        if status == 'honorary':
            return fee_member

        if birth_date:
            try:
                birth = date.fromisoformat(birth_date)
                event = date.fromisoformat(event_date)
                age_days = (event - birth).days
                if age_days < 12 * 365:
                    return 0.0
            except (ValueError, TypeError):
                pass

        return fee_member
    else:
        if guest_birth_date:
            try:
                birth = date.fromisoformat(guest_birth_date)
                event = date.fromisoformat(event_date)
                age_days = (event - birth).days
                if age_days < 12 * 365:
                    return 0.0
            except (ValueError, TypeError):
                pass

        return fee_guest


def process_events(data):
    """Process events per R-70 to R-72."""
    events_df = data.get('events')
    registrations_df = data.get('registrations')
    members_data = data.get('members_current')

    if events_df is None or (isinstance(events_df, pd.DataFrame) and events_df.empty):
        data['event_participants'] = []
        data['events_summary'] = []
        return [], []

    if registrations_df is None or (isinstance(registrations_df, pd.DataFrame) and registrations_df.empty):
        data['event_participants'] = []
        data['events_summary'] = []
        return [], []

    members_df = _get_members_df(members_data)
    today = data.get('config', {}).get('today', '2026-12-15')

    all_participants = []
    all_summaries = []

    if isinstance(events_df, pd.DataFrame):
        events_list = list(events_df.iterrows())
    else:
        events_list = events_df

    for _, event_row in events_list:
        if isinstance(event_row, pd.Series):
            event_id = event_row['event_id']
            name = event_row['name']
            event_date = event_row['date']
            capacity = int(event_row['capacity'])
            fee_member = float(event_row['fee_member'])
            fee_guest = float(event_row['fee_guest'])
            deadline = event_row['deadline']
        else:
            event_id, name, event_date, capacity, fee_member, fee_guest, deadline = event_row

        if isinstance(registrations_df, pd.DataFrame):
            event_regs = registrations_df[registrations_df['event_id'] == event_id].copy()
        else:
            event_regs = [r for r in registrations_df if r.get('event_id') == event_id]

        if isinstance(event_regs, pd.DataFrame):
            reg_rows = list(event_regs.iterrows())
        else:
            reg_rows = event_regs

        reg_events = []

        for _, reg in reg_rows:
            if isinstance(reg, pd.Series):
                reg_id = reg['reg_id']
                member_id = reg['member_id']
                guest_name = reg['guest_name'] if pd.notna(reg['guest_name']) else ''
                guest_birth_date = reg['guest_birth_date'] if pd.notna(reg['guest_birth_date']) else ''
                registered_at = reg['registered_at']
                cancelled_at = reg['cancelled_at'] if pd.notna(reg['cancelled_at']) else ''
            else:
                reg_id = reg.get('reg_id', '')
                member_id = reg.get('member_id', '')
                guest_name = reg.get('guest_name', '') or ''
                guest_birth_date = reg.get('guest_birth_date', '') or ''
                registered_at = reg.get('registered_at', '')
                cancelled_at = reg.get('cancelled_at', '') or ''

            reg_events.append({
                'type': 'register',
                'time': registered_at,
                'reg_id': reg_id,
                'member_id': member_id,
                'guest_name': guest_name,
                'guest_birth_date': guest_birth_date,
            })

            if cancelled_at and cancelled_at <= today:
                reg_events.append({
                    'type': 'cancel',
                    'time': cancelled_at,
                    'reg_id': reg_id,
                    'member_id': member_id,
                    'guest_name': guest_name,
                    'guest_birth_date': guest_birth_date,
                })

        reg_events.sort(key=lambda x: (x['time'], 0 if x['type'] == 'register' else 1, x['reg_id']))

        places = []
        waitlist = []
        reg_info = {}

        for evt in reg_events:
            reg_id = evt['reg_id']
            reg_type = evt['type']
            member_id = evt['member_id']
            guest_name = evt['guest_name']
            guest_birth_date = evt['guest_birth_date']

            if reg_type == 'register':
                if len(places) < capacity:
                    places.append(reg_id)
                    reg_info[reg_id] = {
                        'member_id': member_id,
                        'guest_name': guest_name,
                        'guest_birth_date': guest_birth_date,
                        'status': 'place',
                        'registered_at': evt['time'],
                    }
                else:
                    waitlist.append(reg_id)
                    reg_info[reg_id] = {
                        'member_id': member_id,
                        'guest_name': guest_name,
                        'guest_birth_date': guest_birth_date,
                        'status': 'waitlist',
                        'registered_at': evt['time'],
                    }
            elif reg_type == 'cancel':
                if reg_id in places:
                    places.remove(reg_id)
                    if evt['time'] <= deadline:
                        reg_info[reg_id]['status'] = 'cancelled'
                    else:
                        reg_info[reg_id]['status'] = 'cancelled_late'
                    if waitlist:
                        new_place_id = waitlist.pop(0)
                        places.append(new_place_id)
                        reg_info[new_place_id]['status'] = 'place'
                elif reg_id in waitlist:
                    waitlist.remove(reg_id)
                    reg_info[reg_id]['status'] = 'cancelled'

        event_participants = []
        income_members = 0.0
        income_guests = 0.0

        for reg_id, info in reg_info.items():
            status = info['status']
            member_id = info['member_id']
            guest_name = info['guest_name']
            guest_birth_date = info['guest_birth_date']
            registered_at = info['registered_at']

            fee = 0.0
            if event_date <= today and not pd.isna(member_id) and status in ('place', 'cancelled_late'):
                fee = _compute_fee(
                    member_id, guest_name, guest_birth_date,
                    event_date, fee_member, fee_guest, members_df
                )
                fee = _round2(fee)
                if fee > 0:
                    income_members += fee
            elif event_date <= today and pd.isna(member_id) and status in ('place', 'cancelled_late'):
                fee = _compute_fee(
                    member_id, guest_name, guest_birth_date,
                    event_date, fee_member, fee_guest, members_df
                )
                fee = _round2(fee)
                if fee > 0:
                    income_guests += fee

            event_participants.append({
                'event_id': event_id,
                'reg_id': reg_id,
                'member_id': member_id,
                'guest_name': guest_name,
                'status': status,
                'fee': fee,
                'registered_at': registered_at,
            })

        event_participants.sort(key=lambda x: (x['event_id'], x['registered_at'], x['reg_id']))

        places_taken = len(places)
        waitlist_count = len(waitlist)
        income_members = _round2(income_members)
        income_guests = _round2(income_guests)

        all_summaries.append({
            'event_id': event_id,
            'name': name,
            'date': event_date,
            'capacity': capacity,
            'places_taken': places_taken,
            'waitlist': waitlist_count,
            'income_members': income_members,
            'income_guests': income_guests,
        })

        all_participants.extend(event_participants)

    all_summaries.sort(key=lambda x: x['event_id'])

    event_participants_dc = [
        EventParticipant(
            event_id=p['event_id'],
            reg_id=p['reg_id'],
            member_id=p['member_id'],
            guest_name=p['guest_name'],
            status=p['status'],
            fee=p['fee'],
        )
        for p in all_participants
    ]

    event_summaries_dc = [
        EventSummary(
            event_id=s['event_id'],
            name=s['name'],
            date=s['date'],
            capacity=s['capacity'],
            places_taken=s['places_taken'],
            waitlist=s['waitlist'],
            income_members=s['income_members'],
            income_guests=s['income_guests'],
        )
        for s in all_summaries
    ]

    data['event_participants'] = event_participants_dc
    data['events_summary'] = event_summaries_dc

    return event_participants_dc, event_summaries_dc


def write_event_participants(data):
    """Write event_participants.csv (F-60)."""
    participants = data.get('event_participants', [])
    if not participants:
        df = pd.DataFrame(columns=['event_id', 'reg_id', 'member_id', 'guest_name',
                                   'status', 'fee'])
    else:
        df = pd.DataFrame([
            {'event_id': p.event_id, 'reg_id': p.reg_id, 'member_id': p.member_id,
             'guest_name': p.guest_name, 'status': p.status, 'fee': f"{p.fee:.2f}"}
            for p in participants
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'event_participants.csv', df)


def create_event_open_items(data):
    """Create open items for events from event_participants.
    
    This is called before payments processing to add event fee items
    to the open_items list.
    """
    participants = data.get('event_participants', [])
    if not participants:
        return []

    from club_admin.datatypes import OpenItem

    # Build event lookup for dates
    events_df = data.get('events', pd.DataFrame())
    event_dates = {}
    if isinstance(events_df, pd.DataFrame) and not events_df.empty:
        for _, row in events_df.iterrows():
            event_dates[row['event_id']] = row['date']

    event_items = []
    for p in participants:
        if p.status in ('place', 'cancelled_late') and p.fee > 0:
            # Skip if member_id is NaN or empty
            if not p.member_id or str(p.member_id).strip() == '' or str(p.member_id) == 'nan':
                continue
            event_date = event_dates.get(p.event_id, p.event_id)
            event_year = int(event_date[:4]) if len(event_date) >= 4 else 2026
            event_items.append(OpenItem(
                member_id=p.member_id,
                year=event_year,
                kind='event',
                date=event_date,
                amount_original=p.fee,
                amount_open=p.fee,
                event_id=p.event_id,
            ))

    return event_items


def write_events_summary(data):
    """Write events_summary.csv (F-61)."""
    summaries = data.get('events_summary', [])
    if not summaries:
        df = pd.DataFrame(columns=['event_id', 'name', 'date', 'capacity',
                                   'places_taken', 'waitlist', 'income_members',
                                   'income_guests'])
    else:
        df = pd.DataFrame([
            {'event_id': s.event_id, 'name': s.name, 'date': s.date,
             'capacity': s.capacity, 'places_taken': s.places_taken,
             'waitlist': s.waitlist, 'income_members': f"{s.income_members:.2f}",
             'income_guests': f"{s.income_guests:.2f}"}
            for s in summaries
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'events_summary.csv', df)
