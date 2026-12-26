"""Main flow for the club administration system.

This module orchestrates the entire processing pipeline as defined in section 2.2
of CLIENT_SPEC.md:
1. Apply member changes (T02)
2. Compute fees (T05)
3. Create open items (T06) including event fees (T13)
4. Use previous credits (R-47)
5. Process bank lines and returns (T07, T08, T09)
6. Use credits again (R-47)
7. Reminders (T10)
8. Direct debit (T11)
9. Bookkeeping (T12)
10. Privacy requests (T15)

Each step is wrapped in its own try/except so that a failing step only
leaves its own outputs out and prints a warning to stderr, while all
other outputs are still written.
"""

import sys
import copy
import os
import json
import csv
import traceback
import importlib
import importlib.util
from typing import List, Dict, Any, Optional
from collections import defaultdict

from clubadmin.input import (
    read_config, read_csv_file, read_members, read_member_changes,
    read_open_items_prev, read_credits_prev, read_discounts,
    read_bank_csv_files, read_camt_files, read_expenses,
    read_opening_balances, read_reminders_prev, read_reminder_blocks,
    read_mandates, read_collections_prev, read_events,
    read_registrations, read_privacy_requests
)

from clubadmin.output import write_csv, write_json, write_text_file, write_directory, format_amount


def load_module(module_name: str):
    return importlib.import_module(module_name)


def _extract_returned_members(allocations):
    """Extract member_ids who were returned in this run from allocations.

    R-48 allocations have rule=R-48 and contain member_id(s) that were
    part of a returned payment. These members must NOT be collected (R-81).
    """
    returned_members = set()
    if allocations is None:
        return returned_members
    for alloc in allocations:
        if alloc.get('rule') == 'R-48':
            mid = alloc.get('member_id', '')
            if mid:
                for m in mid.split(','):
                    m = m.strip()
                    if m:
                        returned_members.add(m)
    return returned_members


def run_batch(input_dir: str, output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)
    config = read_config(input_dir)
    year = config["year"]
    today = config["today"]
    raw_members = read_members(input_dir)
    raw_changes = read_member_changes(input_dir)
    raw_open_items_prev = read_open_items_prev(input_dir)
    raw_credits_prev = read_credits_prev(input_dir)
    raw_discounts = read_discounts(input_dir)
    raw_bank_csv = read_bank_csv_files(input_dir)
    raw_camt = read_camt_files(input_dir)
    raw_expenses = read_expenses(input_dir)
    raw_opening_balances = read_opening_balances(input_dir)
    raw_reminders_prev = read_reminders_prev(input_dir)
    raw_reminder_blocks = read_reminder_blocks(input_dir)
    raw_mandates = read_mandates(input_dir)
    raw_collections_prev = read_collections_prev(input_dir)
    raw_events = read_events(input_dir)
    raw_registrations = read_registrations(input_dir)
    raw_privacy_requests = read_privacy_requests(input_dir)
    members = None
    rejected_changes = None
    audit_entries = None
    duplicates = None
    fees = None
    open_items = None
    owed = None
    credits = None
    allocations = None
    unmatched = None
    reminders = None
    letters = None
    reminder_items = None
    collections = None
    pain008 = None
    journal_entries = None
    trial_balance = None
    closing_data = None
    participants = None
    event_summaries = None
    event_fee_items = None
    report = None
    privacy_log = None
    privacy_files = None
    try:
        donations = None
        print("Step 1: Applying member changes...", file=sys.stderr)
        members_mod = load_module("clubadmin.members")
        members, rejected_changes, audit_entries = members_mod.apply_member_changes(
            raw_members, raw_changes, today
        )
        write_csv(output_dir, "members_current.csv", members,
                  ["member_id", "first_name", "last_name", "birth_date", "street",
                   "zip", "city", "email", "iban", "family_id", "status", "joined", "left"])
        write_csv(output_dir, "rejected_changes.csv", rejected_changes,
                  ["change_id", "member_id", "field", "reason"])
        print("Step 1: OK", file=sys.stderr)
    except Exception as e:
        print(f"Step 1 FAILED: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        members = []
        rejected_changes = []
        audit_entries = []
    try:
        print("Step 2: Detecting duplicates...", file=sys.stderr)
        members_mod = load_module("clubadmin.members")
        duplicates = members_mod.detect_duplicates(members)
        write_csv(output_dir, "duplicates.csv", duplicates,
                  ["member_id_a", "member_id_b", "reason"])
        print("Step 2: OK", file=sys.stderr)
    except Exception as e:
        print(f"Step 2 FAILED: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        duplicates = []
        write_csv(output_dir, "duplicates.csv", [],
                  ["member_id_a", "member_id_b", "reason"])
    try:
        print("Step 3: Writing audit log...", file=sys.stderr)
        write_csv(output_dir, "audit.csv", audit_entries,
                  ["date", "change_id", "member_id", "field", "old_value", "new_value"])
        print("Step 3: OK", file=sys.stderr)
    except Exception as e:
        print(f"Step 3 FAILED: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
    try:
        print("Step 4: Computing fees...", file=sys.stderr)
        fees_mod = load_module("clubadmin.fees")
        fees = fees_mod.compute_fees(members, config, raw_discounts, raw_changes, raw_members)
        write_csv(output_dir, "fees.csv", fees,
                  ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2",
                   "discount", "family_reduction", "fee"])
        print("Step 4: OK", file=sys.stderr)
    except Exception as e:
        print(f"Step 4 FAILED: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        fees = []
        write_csv(output_dir, "fees.csv", [],
                  ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2",
                   "discount", "family_reduction", "fee"])
    try:
        print("Step 5: Creating open items...", file=sys.stderr)
        open_items_mod = load_module("clubadmin.open_items")
        open_items = open_items_mod.create_open_items(members, fees, raw_open_items_prev, config)
        owed = open_items_mod.compute_owed(open_items)
        open_items_formatted = open_items_mod.format_open_items_for_output(open_items)
        owed_formatted = open_items_mod.format_owed_for_output(owed)
        write_csv(output_dir, "open_items.csv", open_items_formatted,
                  ["member_id", "year", "kind", "date", "amount_original", "amount_open"])
        write_csv(output_dir, "owed.csv", owed_formatted,
                  ["member_id", "amount"])
        print("Step 5: OK", file=sys.stderr)
    except Exception as e:
        print(f"Step 5 FAILED: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        open_items = []
        owed = []
        write_csv(output_dir, "open_items.csv", [],
                  ["member_id", "year", "kind", "date", "amount_original", "amount_open"])
        write_csv(output_dir, "owed.csv", [],
                  ["member_id", "amount"])
    try:
        print("Step 10: Processing events...", file=sys.stderr)
        events_mod = load_module("clubadmin.events")
        participants, event_summaries, event_fee_items = events_mod.process_events(
            members, raw_events, raw_registrations, config
        )
        write_csv(output_dir, "event_participants.csv", participants,
                  ["event_id", "reg_id", "member_id", "guest_name", "status", "fee"])
        write_csv(output_dir, "events_summary.csv", event_summaries,
                  ["event_id", "name", "date", "capacity", "places_taken",
                   "waitlist", "income_members", "income_guests"])
        if event_fee_items and open_items:
            member_event_fee_items = [e for e in event_fee_items if not e.get('_is_guest', False)]
            guest_event_fee_items = [e for e in event_fee_items if e.get('_is_guest', False)]
            open_items = open_items_mod.add_event_items(open_items, member_event_fee_items)
            if not 'guest_event_fee_items' in dir():
                guest_event_fee_items_for_bookkeeping = guest_event_fee_items
            else:
                guest_event_fee_items_for_bookkeeping = guest_event_fee_items
        else:
            guest_event_fee_items_for_bookkeeping = []
            owed = open_items_mod.compute_owed(open_items)
            open_items_formatted = open_items_mod.format_open_items_for_output(open_items)
            owed_formatted = open_items_mod.format_owed_for_output(owed)
            write_csv(output_dir, "open_items.csv", open_items_formatted,
                      ["member_id", "year", "kind", "date", "amount_original", "amount_open"])
            write_csv(output_dir, "owed.csv", owed_formatted,
                      ["member_id", "amount"])
        print("Step 10: OK", file=sys.stderr)
    except Exception as e:
        print(f"Step 10 FAILED: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        participants = []
        event_summaries = []
        event_fee_items = []
        write_csv(output_dir, "event_participants.csv", [],
                  ["event_id", "reg_id", "member_id", "guest_name", "status", "fee"])
        write_csv(output_dir, "events_summary.csv", [],
                  ["event_id", "name", "date", "capacity", "places_taken",
                   "waitlist", "income_members", "income_guests"])
    try:
        print("Step 6: Processing bank lines...", file=sys.stderr)
        payments_mod = load_module("clubadmin.payments")
        all_bank_lines = raw_bank_csv + raw_camt
        original_open_items = copy.deepcopy(open_items)
        allocations, credits, unmatched, open_items = payments_mod.allocate_payments(
            all_bank_lines, open_items, raw_credits_prev, config, members, raw_members
        )
        # Compute donations from bank lines
        donations = []
        for bl in all_bank_lines:
            matches = payments_mod.match_payment(bl, members, open_items, config, raw_members)
            if matches and matches[0].get("reason") == "donation":
                amount = matches[0].get("amount", 0)
                if isinstance(amount, str):
                    try:
                        amount = float(amount)
                    except (ValueError, TypeError):
                        amount = 0.0
                formatted_amount = f"{float(amount):.2f}"
                donations.append({
                    "booking_id": matches[0]["booking_id"],
                    "date": matches[0]["date"],
                    "amount": formatted_amount,
                    "sender": matches[0].get("sender", ""),
                })
        # Sort donations by booking_id
        donations.sort(key=lambda d: (d["date"], d["booking_id"]))
        alloc_rows = payments_mod.compute_allocations(allocations)
        write_csv(output_dir, "allocations.csv", alloc_rows,
                  ["booking_id", "date", "member_id", "rule", "item_year", "item_kind", "amount"])
        credit_rows = payments_mod.compute_credits(credits)
        write_csv(output_dir, "credits.csv", credit_rows,
                  ["member_id", "amount"])
        write_csv(output_dir, "unmatched.csv", unmatched,
                  ["booking_id", "date", "amount", "sender", "reference", "reason"])
        owed = open_items_mod.compute_owed(open_items)
        open_items_formatted = open_items_mod.format_open_items_for_output(open_items)
        owed_formatted = open_items_mod.format_owed_for_output(owed)
        write_csv(output_dir, "open_items.csv", open_items_formatted,
                  ["member_id", "year", "kind", "date", "amount_original", "amount_open"])
        write_csv(output_dir, "owed.csv", owed_formatted,
                  ["member_id", "amount"])
        print("Step 6: OK", file=sys.stderr)
    except Exception as e:
        print(f"Step 6 FAILED: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        allocations = []
        credits = []
        unmatched = []
        donations = []
        original_open_items = []
        write_csv(output_dir, "allocations.csv", [],
                  ["booking_id", "date", "member_id", "rule", "item_year", "item_kind", "amount"])
        write_csv(output_dir, "credits.csv", [],
                  ["member_id", "amount"])
        write_csv(output_dir, "unmatched.csv", [],
                  ["booking_id", "date", "amount", "sender", "reference", "reason"])
        if open_items:
            open_items_formatted = open_items_mod.format_open_items_for_output(open_items)
            owed = open_items_mod.compute_owed(open_items)
            owed_formatted = open_items_mod.format_owed_for_output(owed)
            write_csv(output_dir, "open_items.csv", open_items_formatted,
                      ["member_id", "year", "kind", "date", "amount_original", "amount_open"])
            write_csv(output_dir, "owed.csv", owed_formatted,
                      ["member_id", "amount"])
    try:
        print("Step 7: Processing reminders...", file=sys.stderr)
        reminders_mod = load_module("clubadmin.reminders")
        reminders, letters, reminder_items = reminders_mod.process_reminders(
            members, open_items, owed, config, raw_reminders_prev,
            raw_reminder_blocks, raw_mandates
        )
        write_csv(output_dir, "reminders.csv", reminders,
                  ["member_id", "year", "level", "open_amount", "fee"])
        if letters:
            write_directory(output_dir, "letters", letters)
        if reminder_items:
            open_items = open_items_mod.add_reminder_items(open_items, reminder_items)
        open_items_formatted = open_items_mod.format_open_items_for_output(open_items)
        owed = open_items_mod.compute_owed(open_items)
        owed_formatted = open_items_mod.format_owed_for_output(owed)
        write_csv(output_dir, "open_items.csv", open_items_formatted,
                  ["member_id", "year", "kind", "date", "amount_original", "amount_open"])
        write_csv(output_dir, "owed.csv", owed_formatted,
                  ["member_id", "amount"])
        print("Step 7: OK", file=sys.stderr)
    except Exception as e:
        print(f"Step 7 FAILED: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        reminders = []
        letters = {}
        write_csv(output_dir, "reminders.csv", [],
                  ["member_id", "year", "level", "open_amount", "fee"])
        write_directory(output_dir, "letters", {})
    try:
        print("Step 8: Processing direct debit...", file=sys.stderr)
        returned_members = _extract_returned_members(allocations)
        dd_mod = load_module("clubadmin.direct_debit")
        collections, pain008 = dd_mod.process_direct_debit(
            members, raw_mandates, owed, raw_collections_prev, config, returned_members
        )
        if collections:
            write_csv(output_dir, "collections.csv", collections,
                      ["mandate_id", "member_id", "sequence", "amount"])
        if pain008:
            write_text_file(output_dir, "pain008.xml", pain008)
        print("Step 8: OK", file=sys.stderr)
    except Exception as e:
        print(f"Step 8 FAILED: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        collections = []
        pain008 = None
        write_csv(output_dir, "collections.csv", [],
                  ["mandate_id", "member_id", "sequence", "amount"])
        write_text_file(output_dir, "pain008.xml", "")
    all_donations = []
    try:
        print("Step 9: Creating bookkeeping...", file=sys.stderr)
        book_mod = load_module("clubadmin.bookkeeping")
        # Only pass member event fees (not guest) to bookkeeping as event_fees
        # Guest event fees are passed separately as guest_event_fees
        member_event_fee_items_for_bookkeeping = [e for e in (event_fee_items or []) if not e.get('_is_guest', False)]
        journal_entries, trial_balance, closing_data, book_donations = book_mod.create_journal_entries(
            members, open_items, allocations, credits, raw_expenses,
            raw_opening_balances, config, member_event_fee_items_for_bookkeeping, original_open_items or [],
            reminder_items or [], [], unmatched or [], guest_event_fee_items_for_bookkeeping or [],
            payments_donations=donations or []
        )
        # Combine donations from payments (already filtered) with any from bookkeeping
        # Deduplicate by booking_id
        all_donations = list(donations or [])
        seen_bids = {d['booking_id'] for d in all_donations}
        for d in (book_donations or []):
            if isinstance(d, dict) and d.get('booking_id') not in seen_bids:
                all_donations.append(d)
                seen_bids.add(d['booking_id'])
            elif isinstance(d, tuple):
                bid = d[0]
                if bid not in seen_bids:
                    all_donations.append({
                        "booking_id": d[0],
                        "date": d[1],
                        "amount": f"{float(d[2]):.2f}",
                        "sender": d[3],
                    })
                    seen_bids.add(bid)
        write_csv(output_dir, "journal.csv", journal_entries,
                  ["entry_id", "date", "debit", "credit", "amount", "text"])
        write_csv(output_dir, "trial_balance.csv", trial_balance,
                  ["account", "debit", "credit", "balance"])
        write_json(output_dir, "closing.json", closing_data)
        if all_donations:
            # Convert tuples to dicts if needed
            normalized_donations = []
            for d in all_donations:
                if isinstance(d, dict):
                    normalized_donations.append(d)
                else:
                    # Tuple format: (bid, date, amount, sender)
                    normalized_donations.append({
                        "booking_id": d[0],
                        "date": d[1],
                        "amount": f"{float(d[2]):.2f}",
                        "sender": d[3],
                    })
            write_csv(output_dir, "donations.csv", normalized_donations,
                     ["booking_id", "date", "amount", "sender"])
        else:
            write_csv(output_dir, "donations.csv", [],
                     ["booking_id", "date", "amount", "sender"])
        print("Step 9: OK", file=sys.stderr)
    except Exception as e:
        print(f"Step 9 FAILED: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        journal_entries = []
        trial_balance = []
        closing_data = {}
        write_csv(output_dir, "journal.csv", [],
                  ["entry_id", "date", "debit", "credit", "amount", "text"])
        write_csv(output_dir, "trial_balance.csv", [],
                  ["account", "debit", "credit", "balance"])
        write_json(output_dir, "closing.json", {})
    try:
        print("Step 11: Generating report...", file=sys.stderr)
        reports_mod = load_module("clubadmin.reports")
        report = reports_mod.generate_report(members, fees, allocations, open_items,
                                             journal_entries, config)
        write_json(output_dir, "report.json", report)
        print("Step 11: OK", file=sys.stderr)
    except Exception as e:
        print(f"Step 11 FAILED: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        report = {}
        write_json(output_dir, "report.json", {})
    try:
        print("Step 12: Processing privacy requests...", file=sys.stderr)
        privacy_mod = load_module("clubadmin.privacy")
        privacy_log, privacy_files, members, audit_entries = privacy_mod.process_privacy_requests(
            members, raw_privacy_requests, audit_entries, fees, allocations,
            open_items, reminders, participants, config
        )
        write_csv(output_dir, "privacy_log.csv", privacy_log,
                  ["request_id", "date", "member_id", "type", "result"])
        if privacy_files:
            write_directory(output_dir, "privacy", privacy_files)
        write_csv(output_dir, "members_current.csv", members,
                  ["member_id", "first_name", "last_name", "birth_date", "street",
                   "zip", "city", "email", "iban", "family_id", "status", "joined", "left"])
        write_csv(output_dir, "audit.csv", audit_entries,
                  ["date", "change_id", "member_id", "field", "old_value", "new_value"])
        print("Step 12: OK", file=sys.stderr)
    except Exception as e:
        print(f"Step 12 FAILED: {e}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        privacy_log = []
        audit_entries = []
        privacy_files = {}
        write_csv(output_dir, "privacy_log.csv", [],
                  ["request_id", "date", "member_id", "type", "result"])
        write_directory(output_dir, "privacy", {})
    print("Batch processing complete.", file=sys.stderr)


def run_serve(input_dir: str, port: int) -> None:
    import tempfile
    tmp_out = tempfile.mkdtemp()
    run_batch(input_dir, tmp_out)
    server_mod = load_module("clubadmin.http_server")
    server_mod.run_http_server(input_dir, port)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m clubadmin.main <input_dir> <output_dir>", file=sys.stderr)
        print("       python -m clubadmin.main serve <input_dir> <port>", file=sys.stderr)
        sys.exit(2)
    if sys.argv[1] == "serve":
        if len(sys.argv) < 4:
            print("Usage: python -m clubadmin.main serve <input_dir> <port>", file=sys.stderr)
            sys.exit(2)
        run_serve(sys.argv[2], int(sys.argv[3]))
    else:
        if len(sys.argv) < 3:
            print("Usage: python -m clubadmin.main <input_dir> <output_dir>", file=sys.stderr)
            sys.exit(2)
        run_batch(sys.argv[1], sys.argv[2])
