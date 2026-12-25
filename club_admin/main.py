"""Main entry point for the club administration program.

Usage:
    python main.py batch <input_dir> <output_dir>
    python main.py serve <input_dir> <port>
"""
from __future__ import annotations

import csv
import json
import os
import sys
import traceback
from datetime import datetime

import pandas as pd

from club_admin.io import (
    check_required_files,
    read_bank_camt,
    read_bank_csv,
    read_collections_prev,
    read_config,
    read_credits_prev,
    read_discounts,
    read_events,
    read_expenses,
    read_member_changes,
    read_members,
    read_mandates,
    read_open_items_prev,
    read_opening_balances,
    read_privacy_requests,
    read_registrations,
    read_reminder_blocks,
    read_reminders_prev,
    write_csv_file,
    write_json_file,
    write_text_file,
)
from club_admin.models import (
    Allocation,
    Donation,
    AuditEntry,
    BankLine,
    Collection,
    Credit,
    CreditPrev,
    Discount,
    Duplicate,
    EventParticipant,
    EventSummary,
    Fee,
    JournalEntry,
    Member,
    OpenItem,
    OpeningBalance,
    PrivacyLogEntry,
    PrivacyRequest,
    RejectedChange,
    Reminder,
)


def df_from_records(records: list, columns: list[str] | None = None) -> pd.DataFrame:
    """Create a DataFrame from a list of records."""
    if not records:
        return pd.DataFrame(columns=columns or [])
    if columns:
        data = []
        for r in records:
            row = {}
            for col in columns:
                val = getattr(r, col, None) if hasattr(r, col) else None
                row[col] = val
            data.append(row)
        return pd.DataFrame(data, columns=columns)
    return pd.DataFrame(records)


def fmt_amount(val) -> str:
    """Format an amount to 2 decimal places."""
    if val is None or val == "":
        return ""
    return f"{float(val):.2f}"


def fmt_date(val) -> str:
    """Format a date value."""
    if val is None or val == "":
        return ""
    return str(val)


def fmt_int(val) -> str:
    """Format an integer value."""
    if val is None or val == "":
        return ""
    return str(int(val))


def fmt_float(val) -> str:
    """Format a float value."""
    if val is None or val == "":
        return ""
    return str(float(val))


def round_amount(val: float) -> float:
    """Round to 2 decimals using half-up rounding."""
    from decimal import Decimal, ROUND_HALF_UP
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def write_member_csv(path: str, members: list[Member]) -> None:
    """Write members_current.csv."""
    columns = ["member_id", "first_name", "last_name", "birth_date", "street",
               "zip", "city", "email", "iban", "family_id", "status", "joined", "left"]
    data = []
    for m in members:
        data.append([getattr(m, c, "") for c in columns])
    df = pd.DataFrame(data, columns=columns)
    write_csv_file(path, df)


def write_rejected_changes(path: str, rejected: list[RejectedChange]) -> None:
    """Write rejected_changes.csv."""
    columns = ["change_id", "member_id", "field", "reason"]
    df = df_from_records(rejected, columns)
    write_csv_file(path, df)


def write_audit(path: str, audit: list[AuditEntry]) -> None:
    """Write audit.csv."""
    columns = ["date", "change_id", "member_id", "field", "old_value", "new_value"]
    df = df_from_records(audit, columns)
    write_csv_file(path, df)


def write_duplicates(path: str, duplicates: list[Duplicate]) -> None:
    """Write duplicates.csv."""
    columns = ["member_id_a", "member_id_b", "reason"]
    df = df_from_records(duplicates, columns)
    write_csv_file(path, df)


def write_fees(path: str, fees: list[Fee]) -> None:
    """Write fees.csv."""
    columns = ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2",
               "discount", "family_reduction", "fee"]
    data = []
    for f in fees:
        data.append([
            f.member_id,
            fmt_int(f.year),
            f.class_h1,
            f.class_h2,
            fmt_amount(f.fee_h1),
            fmt_amount(f.fee_h2),
            fmt_amount(f.discount),
            fmt_amount(f.family_reduction),
            fmt_amount(f.fee),
        ])
    df = pd.DataFrame(data, columns=columns)
    write_csv_file(path, df)


def write_open_items(path: str, items: list[OpenItem]) -> None:
    """Write open_items.csv."""
    columns = ["member_id", "year", "kind", "date", "amount_original", "amount_open"]
    data = []
    for item in items:
        data.append([
            item.member_id,
            fmt_int(item.year),
            item.kind,
            fmt_date(item.date),
            fmt_amount(item.amount_original),
            fmt_amount(item.amount_open),
        ])
    df = pd.DataFrame(data, columns=columns)
    # Sort by member_id, year, kind (R-30 order), date
    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}
    df["_kind_sort"] = df["kind"].map(kind_order).fillna(99).astype(int)
    df = df.sort_values(["member_id", "year", "_kind_sort", "date"]).reset_index(drop=True)
    df = df.drop(columns=["_kind_sort"])
    write_csv_file(path, df)


def write_allocations(path: str, allocs: list[Allocation]) -> None:
    """Write allocations.csv."""
    columns = ["booking_id", "date", "member_id", "rule", "item_year", "item_kind", "amount"]
    # Combine allocations with same key (booking_id, date, member_id, rule, item_year, item_kind)
    combined = {}
    for a in allocs:
        key = (a.booking_id, a.date, a.member_id, a.rule, a.item_year, a.item_kind)
        if key in combined:
            combined[key] += a.amount
        else:
            combined[key] = a.amount
    # Sort by date, booking_id, member_id, item_year, item_kind (R-30 order, credit last), rule
    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3, "credit": 99}
    data = []
    for (booking_id, date, member_id, rule, item_year, item_kind), amount in combined.items():
        data.append([
            booking_id,
            fmt_date(date),
            member_id,
            rule,
            str(int(item_year)),
            item_kind,
            fmt_amount(amount),
        ])
    df = pd.DataFrame(data, columns=columns)
    df["_kind_sort"] = df["item_kind"].map(kind_order).fillna(99).astype(int)
    df = df.sort_values(["date", "booking_id", "member_id", "item_year", "_kind_sort", "rule"]).reset_index(drop=True)
    df = df.drop(columns=["_kind_sort"])
    write_csv_file(path, df)


def write_credits(path: str, credits: list[Credit]) -> None:
    """Write credits.csv."""
    columns = ["member_id", "amount"]
    data = []
    for c in credits:
        data.append([c.member_id, fmt_amount(c.amount)])
    # Sort by member_id
    df = pd.DataFrame(data, columns=columns)
    df = df.sort_values("member_id").reset_index(drop=True)
    write_csv_file(path, df)


def write_owed(path: str, owed: dict[str, float]) -> None:
    """Write owed.csv."""
    columns = ["member_id", "amount"]
    data = [[mid, fmt_amount(amt)] for mid, amt in sorted(owed.items())]
    df = pd.DataFrame(data, columns=columns)
    write_csv_file(path, df)


def write_reminders(path: str, reminders: list[Reminder]) -> None:
    """Write reminders.csv."""
    columns = ["member_id", "year", "level", "open_amount", "fee"]
    data = []
    for r in reminders:
        data.append([
            r.member_id,
            fmt_int(r.year),
            fmt_int(r.level),
            fmt_amount(r.open_amount),
            fmt_amount(r.fee),
        ])
    df = pd.DataFrame(data, columns=columns)
    write_csv_file(path, df)


def write_journal(path: str, entries: list[JournalEntry]) -> None:
    """Write journal.csv."""
    columns = ["entry_id", "date", "debit", "credit", "amount", "text"]
    data = []
    for e in entries:
        data.append([
            fmt_int(e.entry_id),
            fmt_date(e.date),
            e.debit,
            e.credit,
            fmt_amount(e.amount),
            e.text,
        ])
    df = pd.DataFrame(data, columns=columns)
    write_csv_file(path, df)


def write_trial_balance(path: str, tb: list) -> None:
    """Write trial_balance.csv."""
    columns = ["account", "debit", "credit", "balance"]
    data = []
    for t in tb:
        data.append([
            t.account,
            fmt_amount(t.debit),
            fmt_amount(t.credit),
            fmt_amount(t.balance),
        ])
    df = pd.DataFrame(data, columns=columns)
    write_csv_file(path, df)


def write_closing(path: str, closing: dict) -> None:
    """Write closing.json."""
    write_json_file(path, closing)


def write_event_participants(path: str, participants: list[EventParticipant]) -> None:
    """Write event_participants.csv."""
    columns = ["event_id", "reg_id", "member_id", "guest_name", "status", "fee"]
    data = []
    for p in participants:
        data.append([
            p.event_id,
            p.reg_id,
            p.member_id,
            p.guest_name,
            p.status,
            fmt_amount(p.fee),
        ])
    df = pd.DataFrame(data, columns=columns)
    write_csv_file(path, df)


def write_events_summary(path: str, summaries: list[EventSummary]) -> None:
    """Write events_summary.csv."""
    columns = ["event_id", "name", "date", "capacity", "places_taken",
               "waitlist", "income_members", "income_guests"]
    data = []
    for s in summaries:
        data.append([
            s.event_id,
            s.name,
            s.date,
            fmt_int(s.capacity),
            fmt_int(s.places_taken),
            fmt_int(s.waitlist),
            fmt_amount(s.income_members),
            fmt_amount(s.income_guests),
        ])
    df = pd.DataFrame(data, columns=columns)
    write_csv_file(path, df)


def write_collections(path: str, collections: list[Collection]) -> None:
    """Write collections.csv."""
    columns = ["mandate_id", "member_id", "sequence", "amount"]
    data = []
    for c in collections:
        data.append([
            c.mandate_id,
            c.member_id,
            c.sequence,
            fmt_amount(c.amount),
        ])
    df = pd.DataFrame(data, columns=columns)
    write_csv_file(path, df)


def write_pain008(path: str, xml_content: str) -> None:
    """Write pain008.xml."""
    if xml_content is not None:
        write_text_file(path, xml_content)


def write_report(path: str, report: dict) -> None:
    """Write report.json."""
    write_json_file(path, report)


def write_privacy_log(path: str, log: list[PrivacyLogEntry]) -> None:
    """Write privacy_log.csv."""
    columns = ["request_id", "date", "member_id", "type", "result"]
    df = df_from_records(log, columns)
    write_csv_file(path, df)


def write_unmatched(path: str, unmatched: list[BankLine]) -> None:
    """Write unmatched.csv."""
    columns = ["booking_id", "date", "amount", "sender", "reference", "reason"]
    data = []
    for u in unmatched:
        data.append([
            u.booking_id,
            fmt_date(u.date),
            fmt_amount(u.amount),
            u.sender,
            u.reference,
            u.reason if hasattr(u, 'reason') else "no_match",
        ])
    df = pd.DataFrame(data, columns=columns)
    write_csv_file(path, df)


def write_donations(path: str, donations: list) -> None:
    """Write donations.csv (F-25)."""
    columns = ["booking_id", "date", "amount", "sender"]
    data = []
    for d in donations:
        data.append([
            d.booking_id,
            fmt_date(d.date),
            fmt_amount(d.amount),
            d.sender,
        ])
    df = pd.DataFrame(data, columns=columns)
    write_csv_file(path, df)


def write_letter(path: str, letter: str) -> None:
    """Write a reminder letter."""
    write_text_file(path, letter)


def run_batch(input_dir: str, output_dir: str) -> None:
    """Run the batch processing pipeline."""
    os.makedirs(output_dir, exist_ok=True)

    # Check required files
    check_required_files(input_dir)

    # Read all input files
    config = read_config(input_dir)
    members_input = read_members(input_dir)
    changes = read_member_changes(input_dir)
    open_items_prev = read_open_items_prev(input_dir)
    credits_prev = read_credits_prev(input_dir)
    discounts = read_discounts(input_dir)
    bank_csv_lines = read_bank_csv(input_dir)
    bank_camt_lines = read_bank_camt(input_dir)
    expenses = read_expenses(input_dir)
    opening_balances = read_opening_balances(input_dir)
    reminders_prev = read_reminders_prev(input_dir)
    reminder_blocks = read_reminder_blocks(input_dir)
    mandates = read_mandates(input_dir)
    collections_prev = read_collections_prev(input_dir)
    events = read_events(input_dir)
    registrations = read_registrations(input_dir)
    privacy_requests = read_privacy_requests(input_dir)

    # Storage for all processed data (used by later steps and HTTP)
    processed = {
        "config": config,
        "members": [],
        "rejected_changes": [],
        "audit": [],
        "duplicates": [],
        "fees": [],
        "open_items": [],
        "credits": [],
        "allocations": [],
        "unmatched": [],
        "reminders": [],
        "event_participants": [],
        "events_summary": [],
        "collections": [],
        "journal": [],
        "trial_balance": [],
        "closing": {},
        "report": {},
        "privacy_log": [],
        "letters": {},
        "pain008": None,
        "owed": {},
        "returned_members": set(),
    }
    processed["changes"] = changes

    # Step 1: Apply member changes (T02)
    try:
        from club_admin.members import apply_member_changes
        members_out, rejected, audit = apply_member_changes(members_input, changes, config.today)
        processed["members"] = members_out
        processed["rejected_changes"] = rejected
        processed["audit"] = audit
        write_member_csv(os.path.join(output_dir, "members_current.csv"), members_out)
        write_rejected_changes(os.path.join(output_dir, "rejected_changes.csv"), rejected)
        write_audit(os.path.join(output_dir, "audit.csv"), audit)
        print("Step 1 (members): OK")
    except NotImplementedError:
        print("WARNING: Step 1 (members) not yet implemented", file=sys.stderr)
        processed["members"] = []
        processed["rejected_changes"] = []
        processed["audit"] = []
        write_member_csv(os.path.join(output_dir, "members_current.csv"), [])
        write_rejected_changes(os.path.join(output_dir, "rejected_changes.csv"), [])
        write_audit(os.path.join(output_dir, "audit.csv"), [])
    except Exception as e:
        print(f"WARNING: Step 1 (members) failed: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        processed["members"] = []
        processed["rejected_changes"] = []
        processed["audit"] = []
        write_member_csv(os.path.join(output_dir, "members_current.csv"), [])
        write_rejected_changes(os.path.join(output_dir, "rejected_changes.csv"), [])
        write_audit(os.path.join(output_dir, "audit.csv"), [])

    # Step 2: Detect duplicates (T03)
    try:
        from club_admin.members import detect_duplicates
        dups = detect_duplicates(processed["members"])
        processed["duplicates"] = dups
        write_duplicates(os.path.join(output_dir, "duplicates.csv"), dups)
        print("Step 2 (duplicates): OK")
    except NotImplementedError:
        print("WARNING: Step 2 (duplicates) not yet implemented", file=sys.stderr)
        processed["duplicates"] = []
        write_duplicates(os.path.join(output_dir, "duplicates.csv"), [])
    except Exception as e:
        print(f"WARNING: Step 2 (duplicates) failed: {e}", file=sys.stderr)
        processed["duplicates"] = []
        write_duplicates(os.path.join(output_dir, "duplicates.csv"), [])

    # Step 3: Process events (T06)
    try:
        from club_admin.events import process_events
        participants, summaries = process_events(events, registrations, processed["members"], config.today)
        processed["event_participants"] = participants
        processed["events_summary"] = summaries
        write_event_participants(os.path.join(output_dir, "event_participants.csv"), participants)
        write_events_summary(os.path.join(output_dir, "events_summary.csv"), summaries)
        print("Step 3 (events): OK")
    except NotImplementedError:
        print("WARNING: Step 3 (events) not yet implemented", file=sys.stderr)
        processed["event_participants"] = []
        processed["events_summary"] = []
        write_event_participants(os.path.join(output_dir, "event_participants.csv"), [])
        write_events_summary(os.path.join(output_dir, "events_summary.csv"), [])
    except Exception as e:
        print(f"WARNING: Step 3 (events) failed: {e}", file=sys.stderr)
        processed["event_participants"] = []
        processed["events_summary"] = []
        write_event_participants(os.path.join(output_dir, "event_participants.csv"), [])
        write_events_summary(os.path.join(output_dir, "events_summary.csv"), [])

    # Step 4: Compute fees (T05)
    try:
        from club_admin.fees import compute_fees
        fees = compute_fees(processed["members"], config, discounts, processed["changes"], members_input)
        processed["fees"] = fees
        write_fees(os.path.join(output_dir, "fees.csv"), fees)
        print("Step 4 (fees): OK")
    except NotImplementedError:
        print("WARNING: Step 4 (fees) not yet implemented", file=sys.stderr)
        processed["fees"] = []
        write_fees(os.path.join(output_dir, "fees.csv"), [])
    except Exception as e:
        print(f"WARNING: Step 4 (fees) failed: {e}", file=sys.stderr)
        processed["fees"] = []
        write_fees(os.path.join(output_dir, "fees.csv"), [])

    # Step 5: Compute open items (T07)
    try:
        from club_admin.openitems import compute_open_items
        open_items, credits, r47_allocations = compute_open_items(
            processed["fees"], open_items_prev, credits_prev,
            events, processed["event_participants"], config.year,
            processed["members"]
        )
        processed["open_items"] = open_items
        processed["credits"] = credits
        print("Step 5 (open items): OK")
    except NotImplementedError:
        print("WARNING: Step 5 (open items) not yet implemented", file=sys.stderr)
        processed["open_items"] = []
        processed["credits"] = []
        processed["owed"] = {}
        write_open_items(os.path.join(output_dir, "open_items.csv"), [])
        write_credits(os.path.join(output_dir, "credits.csv"), [])
        write_owed(os.path.join(output_dir, "owed.csv"), {})
    except Exception as e:
        print(f"WARNING: Step 5 (open items) failed: {e}", file=sys.stderr)
        processed["open_items"] = []
        processed["credits"] = []
        processed["owed"] = {}
        write_open_items(os.path.join(output_dir, "open_items.csv"), [])
        write_credits(os.path.join(output_dir, "credits.csv"), [])
        write_owed(os.path.join(output_dir, "owed.csv"), {})

    # Step 6: Process payments (T08)
    all_bank_lines = bank_csv_lines + bank_camt_lines
    try:
        from club_admin.payments import process_payments
        allocations, unmatched, donations_list, all_donations_list = process_payments(
            all_bank_lines, processed["open_items"], processed["members"], config
        )
        # Write donations.csv (F-25) - donations_list is filtered (returned donations removed)
        write_donations(os.path.join(output_dir, "donations.csv"), donations_list)
        # Store ALL donations (including returned ones) for bookkeeping
        processed["donations"] = all_donations_list
        
        # Add R-47 allocations from compute_open_items (credits used before bank lines)
        from club_admin.models import Allocation as AllocModel
        r47_allocations_list = []
        for r47 in r47_allocations:
            r47_allocations_list.append(AllocModel(
                booking_id="",
                date=f"{config.year}-01-01",
                member_id=r47["member_id"],
                rule="R-47",
                item_year=r47["item_year"],
                item_kind=r47["item_kind"],
                amount=r47["amount"],
            ))
        # R-47 credits were already applied in compute_open_items (Step 5)
        # No second application needed - credits are consumed
        processed["allocations"] = r47_allocations_list + allocations
        write_allocations(os.path.join(output_dir, "allocations.csv"), processed["allocations"])
        processed["unmatched"] = unmatched
        write_unmatched(os.path.join(output_dir, "unmatched.csv"), unmatched)
        # credits.csv: show remaining credits from credits_prev that were NOT applied,
        # plus credits from bank overpayments (item_kind == "credit")
        from collections import defaultdict
        credit_totals = defaultdict(float)
        # Add remaining credits from Step 5 (credits_prev not applied to any items)
        for c in credits:
            credit_totals[c.member_id] += c.amount
        # Add credits from bank overpayments
        for alloc in allocations:
            if alloc.item_kind == "credit" and alloc.amount > 0:
                credit_totals[alloc.member_id] += alloc.amount
        final_credits = [Credit(member_id=mid, amount=round_amount(amt)) for mid, amt in credit_totals.items() if amt > 0]
        processed["credits"] = final_credits
        write_credits(os.path.join(output_dir, "credits.csv"), final_credits)
        # Write open_items after R-47 (before reminders add reminder_fee items)
        filtered_open_items = [item for item in processed["open_items"] if item.amount_open > 0]
        write_open_items(os.path.join(output_dir, "open_items.csv"), filtered_open_items)
        print("Step 6 (payments): OK")
    except NotImplementedError:
        print("WARNING: Step 6 (payments) not yet implemented", file=sys.stderr)
        processed["allocations"] = []
        processed["unmatched"] = []
        write_allocations(os.path.join(output_dir, "allocations.csv"), [])
        write_unmatched(os.path.join(output_dir, "unmatched.csv"), [])
    except Exception as e:
        print(f"WARNING: Step 6 (payments) failed: {e}", file=sys.stderr)
        processed["allocations"] = []
        processed["unmatched"] = []
        write_allocations(os.path.join(output_dir, "allocations.csv"), [])
        write_unmatched(os.path.join(output_dir, "unmatched.csv"), [])


    # Step 7: Reminders (T09)
    try:
        from club_admin.reminders import send_reminders
        reminders, new_items = send_reminders(
            processed["open_items"], config, reminders_prev,
            reminder_blocks, mandates, processed["members"], config.year
        )
        processed["reminders"] = reminders
        # Add new reminder_fee items to open_items
        processed["open_items"].extend(new_items)
        # Write open_items after reminders (filter out items with amount_open=0)
        filtered_open_items = [item for item in processed["open_items"] if item.amount_open > 0]
        write_open_items(os.path.join(output_dir, "open_items.csv"), filtered_open_items)
        write_reminders(os.path.join(output_dir, "reminders.csv"), reminders)
        # Compute owed from open items (after reminders)
        owed: dict[str, float] = {}
        for item in processed["open_items"]:
            if item.amount_open > 0:
                owed[item.member_id] = owed.get(item.member_id, 0) + item.amount_open
        processed["owed"] = owed
        write_owed(os.path.join(output_dir, "owed.csv"), owed)
        # Write letters
        letter_dir = os.path.join(output_dir, "letters")
        os.makedirs(letter_dir, exist_ok=True)
        for r in reminders:
            member_id = r.member_id
            letter_text = generate_letter_text(
                member_id, r, processed["members"], config, processed["open_items"]
            )
            write_letter(os.path.join(letter_dir, f"{member_id}.txt"), letter_text)
            processed["letters"][member_id] = letter_text
        print("Step 7 (reminders): OK")
    except NotImplementedError:
        print("WARNING: Step 7 (reminders) not yet implemented", file=sys.stderr)
        processed["reminders"] = []
        write_reminders(os.path.join(output_dir, "reminders.csv"), [])
    except Exception as e:
        print(f"WARNING: Step 7 (reminders) failed: {e}", file=sys.stderr)
        processed["reminders"] = []
        write_reminders(os.path.join(output_dir, "reminders.csv"), [])

    # Step 8: Direct debit (T10)
    try:
        from club_admin.directdebit import collect_direct_debit
        collections, xml_content = collect_direct_debit(
            mandates, collections_prev, processed["owed"],
            processed.get("returned_members", set()), config, processed["members"]
        )
        processed["collections"] = collections
        processed["pain008"] = xml_content
        write_collections(os.path.join(output_dir, "collections.csv"), collections)
        if xml_content is not None:
            write_pain008(os.path.join(output_dir, "pain008.xml"), xml_content)
        print("Step 8 (direct debit): OK")
    except NotImplementedError:
        print("WARNING: Step 8 (direct debit) not yet implemented", file=sys.stderr)
        processed["collections"] = []
        processed["pain008"] = None
        write_collections(os.path.join(output_dir, "collections.csv"), [])
    except Exception as e:
        print(f"WARNING: Step 8 (direct debit) failed: {e}", file=sys.stderr)
        processed["collections"] = []
        processed["pain008"] = None
        write_collections(os.path.join(output_dir, "collections.csv"), [])

    # Step 9: Bookkeeping (T11)
    try:
        from club_admin.bookkeeping import create_bookkeeping
        journal, trial_bal, closing = create_bookkeeping(
            config, processed["open_items"], processed["allocations"],
            processed["reminders"], expenses, opening_balances,
            processed["event_participants"], processed["unmatched"],
            processed["credits"], processed["collections"],
            [b for b in all_bank_lines if b.is_return or b.amount < 0],
            processed.get("donations", [])
        )
        processed["journal"] = journal
        processed["trial_balance"] = trial_bal
        processed["closing"] = closing
        write_journal(os.path.join(output_dir, "journal.csv"), journal)
        write_trial_balance(os.path.join(output_dir, "trial_balance.csv"), trial_bal)
        write_closing(os.path.join(output_dir, "closing.json"), closing)
        print("Step 9 (bookkeeping): OK")
    except NotImplementedError:
        print("WARNING: Step 9 (bookkeeping) not yet implemented", file=sys.stderr)
        processed["journal"] = []
        processed["trial_balance"] = []
        processed["closing"] = {}
        write_journal(os.path.join(output_dir, "journal.csv"), [])
        write_trial_balance(os.path.join(output_dir, "trial_balance.csv"), [])
        write_closing(os.path.join(output_dir, "closing.json"), {})
    except Exception as e:
        print(f"WARNING: Step 9 (bookkeeping) failed: {e}", file=sys.stderr)
        processed["journal"] = []
        processed["trial_balance"] = []
        processed["closing"] = {}
        write_journal(os.path.join(output_dir, "journal.csv"), [])
        write_trial_balance(os.path.join(output_dir, "trial_balance.csv"), [])
        write_closing(os.path.join(output_dir, "closing.json"), {})

    # Step 10: Report (T12)
    try:
        from club_admin.report import create_report
        report = create_report(
            config, processed["members"], processed["fees"],
            processed["allocations"], processed["open_items"],
            processed["journal"]
        )
        processed["report"] = report
        write_report(os.path.join(output_dir, "report.json"), report)
        print("Step 10 (report): OK")
    except NotImplementedError:
        print("WARNING: Step 10 (report) not yet implemented", file=sys.stderr)
        processed["report"] = {}
        write_report(os.path.join(output_dir, "report.json"), {})
    except Exception as e:
        print(f"WARNING: Step 10 (report) failed: {e}", file=sys.stderr)
        processed["report"] = {}
        write_report(os.path.join(output_dir, "report.json"), {})

    # Step 11: Privacy requests (T13)
    try:
        from club_admin.privacy import handle_privacy_requests, get_privacy_data
        priv_log, updated_members, deletion_audit = handle_privacy_requests(
            privacy_requests, processed["members"], processed["audit"],
            processed["fees"], processed["allocations"],
            processed["open_items"], processed["credits"],
            processed["reminders"], processed["event_participants"]
        )
        # Combine audit: applied changes first, then deletions
        combined_audit = processed["audit"] + deletion_audit
        write_audit(os.path.join(output_dir, "audit.csv"), combined_audit)
        processed["privacy_log"] = priv_log
        write_privacy_log(os.path.join(output_dir, "privacy_log.csv"), priv_log)
        # Re-write members with privacy updates
        write_member_csv(os.path.join(output_dir, "members_current.csv"), updated_members)
        # Write privacy files for access requests
        privacy_dir = os.path.join(output_dir, "privacy")
        os.makedirs(privacy_dir, exist_ok=True)
        for member_id, data in get_privacy_data().items():
            write_json_file(os.path.join(privacy_dir, f"{member_id}.json"), data)
        print("Step 11 (privacy): OK")
    except NotImplementedError:
        print("WARNING: Step 11 (privacy) not yet implemented", file=sys.stderr)
        processed["privacy_log"] = []
        write_privacy_log(os.path.join(output_dir, "privacy_log.csv"), [])
        write_audit(os.path.join(output_dir, "audit.csv"), processed["audit"])
        os.makedirs(os.path.join(output_dir, "privacy"), exist_ok=True)
    except Exception as e:
        print(f"WARNING: Step 11 (privacy) failed: {e}", file=sys.stderr)
        processed["privacy_log"] = []
        write_privacy_log(os.path.join(output_dir, "privacy_log.csv"), [])
        write_audit(os.path.join(output_dir, "audit.csv"), processed["audit"])
        os.makedirs(os.path.join(output_dir, "privacy"), exist_ok=True)


def generate_letter_text(member_id: str, reminder: Reminder, members: list[Member], config, open_items: list = None) -> str:
    """Generate a reminder letter text."""
    member = None
    for m in members:
        if m.member_id == member_id:
            member = m
            break
    if member is None:
        member = Member(
            member_id=member_id, first_name="", last_name="",
            birth_date="", street="", zip="", city="", email="",
            iban="", family_id="", status="", joined="", left=""
        )

    lines = [
        f"{member.first_name} {member.last_name}",
        f"{member.street}",
        f"{member.zip} {member.city}",
        "",
        f"Reminder {reminder.level} for the membership fee {reminder.year}",
        "",
        f"Dear {member.first_name} {member.last_name},",
        "",
        "according to our records the following amounts are still open:",
    ]

    # Add open items for this member
    if open_items:
        member_items = [item for item in open_items if item.member_id == member_id and item.amount_open > 0]
        # Sort by R-30: older year first, then fee, event, return_fee, reminder_fee, then by date
        kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}
        member_items.sort(key=lambda item: (item.year, kind_order.get(item.kind, 99), item.date))
        for item in member_items:
            lines.append(f"  {item.year} {item.kind} {fmt_amount(item.amount_open)}")

    # Only add the reminder_fee line if fee > 0 and it's not already in the open items
    if reminder.fee > 0:
        has_reminder_fee_item = any(
            item.kind == 'reminder_fee' and item.year == reminder.year
            for item in (open_items or [])
            if item.member_id == member_id
        )
        if not has_reminder_fee_item:
            lines.append(f"  {reminder.year} reminder_fee {fmt_amount(reminder.fee)}")

    total = reminder.open_amount + reminder.fee
    lines.append("")
    lines.append(f"Total: {fmt_amount(total)}")
    lines.append("")

    if reminder.level == 1:
        lines.append("Please pay within 30 days.")
    elif reminder.level == 2:
        lines.append("Please pay within 14 days.")
    elif reminder.level == 3:
        lines.append("This is our final notice. Please pay within 10 days.")

    lines.append("")
    lines.append(f"{config.creditor['name']}, treasurer")
    lines.append("")

    return "\n".join(lines)


def run_serve(input_dir: str, port: int) -> None:
    """Run in serve mode."""
    from club_admin.serve import start_server
    run_batch(input_dir, "/tmp/club_admin_serve")
    start_server(input_dir, port)


def main() -> None:
    """Main entry point."""
    if len(sys.argv) < 3:
        print("Usage: python main.py batch <input_dir> <output_dir>", file=sys.stderr)
        print("       python main.py serve <input_dir> <port>", file=sys.stderr)
        sys.exit(1)

    mode = sys.argv[1]
    if mode == "batch":
        if len(sys.argv) < 4:
            print("Usage: python main.py batch <input_dir> <output_dir>", file=sys.stderr)
            sys.exit(1)
        input_dir = sys.argv[2]
        output_dir = sys.argv[3]
        run_batch(input_dir, output_dir)
    elif mode == "serve":
        if len(sys.argv) < 4:
            print("Usage: python main.py serve <input_dir> <port>", file=sys.stderr)
            sys.exit(1)
        input_dir = sys.argv[2]
        port = int(sys.argv[3])
        run_serve(input_dir, port)
    else:
        print(f"Unknown mode: {mode}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
