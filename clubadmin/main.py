"""Main entry point for the club administration system."""
import csv
import json
import os
import sys
import tempfile
from typing import List, Dict, Any

# Ensure repo root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.input_reader import (
    read_config, read_members, read_member_changes, read_open_items_prev,
    read_credits_prev, read_discounts, read_bank_csv, read_bank_camt,
    read_expenses, read_opening_balances, read_reminders_prev,
    read_reminder_blocks, read_mandates, read_collections_prev,
    read_events, read_registrations, read_privacy_requests,
)
from clubadmin.output_writer import write_csv, write_json, write_text, write_xml
from clubadmin.data_types import Member, BankLine


def run_batch(input_dir: str, output_dir: str):
    """Run the full batch processing pipeline."""
    os.makedirs(output_dir, exist_ok=True)

    config = read_config(input_dir)
    members = read_members(input_dir)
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
    events_data = read_events(input_dir)
    registrations_data = read_registrations(input_dir)
    privacy_requests = read_privacy_requests(input_dir)

    # Initialize all output variables
    members_current = []
    rejected_changes = []
    audit_entries = []
    duplicates = []
    fees = []
    open_items = []
    allocations = []
    unmatched_list = []
    credits_list = []
    owed_list = []
    reminders = []
    letter_paths = []
    collections_list = []
    journal = []
    trial_balance = []
    closing_data = {}
    participants = []
    summaries = []
    privacy_log = []
    report_data = {}

    # Step 1: Member changes (T02)
    try:
        from clubadmin.members import apply_member_changes
        # Store original status before apply_member_changes modifies it
        original_status = {m.member_id: m.status for m in members}
        members_current, rejected_changes, audit_entries = apply_member_changes(
            members, changes, config.today, privacy_requests
        )
    except NotImplementedError:
        print("Warning: members module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"Warning: members processing failed: {e}", file=sys.stderr)

    # Write T02 outputs
    try:
        rows = [{"member_id": m.member_id, "first_name": m.first_name,
                 "last_name": m.last_name, "birth_date": m.birth_date,
                 "street": m.street, "zip": m.zip, "city": m.city,
                 "email": m.email, "iban": m.iban, "family_id": m.family_id,
                 "status": m.status, "joined": m.joined, "left": m.left}
                for m in members_current]
        write_csv(os.path.join(output_dir, "members_current.csv"), rows,
                  ["member_id", "first_name", "last_name", "birth_date", "street",
                   "zip", "city", "email", "iban", "family_id", "status", "joined", "left"])
    except Exception as e:
        print(f"Warning: writing members_current.csv failed: {e}", file=sys.stderr)

    try:
        rows = [{"change_id": r.change_id, "member_id": r.member_id,
                 "field": r.field, "reason": r.reason}
                for r in rejected_changes]
        write_csv(os.path.join(output_dir, "rejected_changes.csv"), rows,
                  ["change_id", "member_id", "field", "reason"])
    except Exception as e:
        print(f"Warning: writing rejected_changes.csv failed: {e}", file=sys.stderr)


    # Step 2: Duplicates (T03)
    try:
        from clubadmin.members import detect_duplicates
        dup_members = members_current if members_current else members
        duplicates = detect_duplicates(dup_members)
    except NotImplementedError:
        print("Warning: duplicates module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"Warning: duplicates processing failed: {e}", file=sys.stderr)

    try:
        rows = [{"member_id_a": d.member_id_a, "member_id_b": d.member_id_b,
                 "reason": d.reason}
                for d in duplicates]
        write_csv(os.path.join(output_dir, "duplicates.csv"), rows,
                  ["member_id_a", "member_id_b", "reason"])
    except Exception as e:
        print(f"Warning: writing duplicates.csv failed: {e}", file=sys.stderr)

    # Step 3: Fees (T05)
    try:
        from clubadmin.fees import compute_fees
        fees = compute_fees(members, config, discounts, changes, original_status)
    except NotImplementedError:
        print("Warning: fees module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"Warning: fees processing failed: {e}", file=sys.stderr)

    try:
        rows = [{"member_id": f.member_id, "year": f.year,
                 "class_h1": f.class_h1, "class_h2": f.class_h2,
                 "fee_h1": f"{f.fee_h1:.2f}", "fee_h2": f"{f.fee_h2:.2f}",
                 "discount": f"{f.discount:.2f}",
                 "family_reduction": f"{f.family_reduction:.2f}",
                 "fee": f"{f.fee:.2f}"}
                for f in fees]
        write_csv(os.path.join(output_dir, "fees.csv"), rows,
                  ["member_id", "year", "class_h1", "class_h2", "fee_h1",
                   "fee_h2", "discount", "family_reduction", "fee"])
    except Exception as e:
        print(f"Warning: writing fees.csv failed: {e}", file=sys.stderr)

    # Step 4: Open items (T06)
    try:
        from clubadmin.open_items import create_open_items
        open_items = create_open_items(members, fees, open_items_prev, config, events_data, registrations_data)
    except NotImplementedError:
        print("Warning: open_items module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"Warning: open_items processing failed: {e}", file=sys.stderr)

    try:
        rows = [{"member_id": o.member_id, "year": o.year, "kind": o.kind,
                 "date": o.date, "amount_original": f"{o.amount_original:.2f}",
                 "amount_open": f"{o.amount_open:.2f}"}
                for o in open_items]
        write_csv(os.path.join(output_dir, "open_items.csv"), rows,
                  ["member_id", "year", "kind", "date", "amount_original", "amount_open"])
    except Exception as e:
        print(f"Warning: writing open_items.csv failed: {e}", file=sys.stderr)

    # Step 5: Payments (T07, T08, T09, T10)
    try:
        from clubadmin.payments import (
            read_and_merge_bank_lines, allocate_payments, process_returns,
            set_members_for_matching,
        )
        all_bank = read_and_merge_bank_lines(bank_csv_lines, bank_camt_lines)
        # Convert members to list of dicts for matching
        members_dicts = [{
            'member_id': m.member_id,
            'first_name': m.first_name,
            'last_name': m.last_name,
            'birth_date': m.birth_date,
            'street': m.street,
            'zip': m.zip,
            'city': m.city,
            'email': m.email,
            'iban': m.iban,
            'family_id': m.family_id,
            'status': m.status,
            'joined': m.joined,
            'left': m.left,
        } for m in members]
        set_members_for_matching(members_dicts)
        allocations, unmatched_list, credits_list, owed_list = allocate_payments(
            all_bank, open_items, config, credits_prev, config.today, config.year
        )
        allocations, unmatched_list, open_items = process_returns(
            all_bank, allocations, open_items, unmatched_list, config
        )
        # Recompute credits and owed after returns
        from clubadmin.payments import _compute_credits_from_allocations, compute_owed
        credits_list = _compute_credits_from_allocations(allocations, credits_prev)
        owed_list = compute_owed(open_items)
    except NotImplementedError:
        print("Warning: payments module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"Warning: payments processing failed: {e}", file=sys.stderr)

    try:
        rows = [{"booking_id": a.booking_id, "date": a.date,
                 "member_id": a.member_id, "rule": a.rule,
                 "item_year": a.item_year, "item_kind": a.item_kind,
                 "amount": f"{a.amount:.2f}"}
                for a in allocations]
        write_csv(os.path.join(output_dir, "allocations.csv"), rows,
                  ["booking_id", "date", "member_id", "rule", "item_year",
                   "item_kind", "amount"])
    except Exception as e:
        print(f"Warning: writing allocations.csv failed: {e}", file=sys.stderr)

    try:
        rows = [{"booking_id": u.booking_id, "date": u.date,
                 "amount": f"{u.amount:.2f}", "sender": u.sender,
                 "reference": u.reference, "reason": u.reason}
                for u in unmatched_list]
        write_csv(os.path.join(output_dir, "unmatched.csv"), rows,
                  ["booking_id", "date", "amount", "sender", "reference", "reason"])
    except Exception as e:
        print(f"Warning: writing unmatched.csv failed: {e}", file=sys.stderr)

    try:
        rows = [{"member_id": c.member_id, "amount": f"{c.amount:.2f}"}
                for c in credits_list]
        write_csv(os.path.join(output_dir, "credits.csv"), rows,
                  ["member_id", "amount"])
    except Exception as e:
        print(f"Warning: writing credits.csv failed: {e}", file=sys.stderr)

    try:
        rows = [{"member_id": o.member_id, "amount": f"{o.amount:.2f}"}
                for o in owed_list]
        write_csv(os.path.join(output_dir, "owed.csv"), rows,
                  ["member_id", "amount"])
    except Exception as e:
        print(f"Warning: writing owed.csv failed: {e}", file=sys.stderr)

    try:
        rows = [{"member_id": o.member_id, "year": o.year, "kind": o.kind,
                 "date": o.date, "amount_original": f"{o.amount_original:.2f}",
                 "amount_open": f"{o.amount_open:.2f}"}
                for o in open_items if o.amount_open > 0]
        write_csv(os.path.join(output_dir, "open_items.csv"), rows,
                  ["member_id", "year", "kind", "date", "amount_original", "amount_open"])
    except Exception as e:
        print(f"Warning: writing open_items.csv (post-payments) failed: {e}", file=sys.stderr)

    # Step 6: Reminders (T11)
    try:
        from clubadmin.reminders import process_reminders
        reminders, letter_paths, _new_items = process_reminders(
            members, open_items, reminders_prev, reminder_blocks,
            config, config.today, config.year, mandates
        )
    except NotImplementedError:
        print("Warning: reminders module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"Warning: reminders processing failed: {e}", file=sys.stderr)

    try:
        rows = [{"member_id": r.member_id, "year": r.year,
                 "level": r.level, "open_amount": f"{r.open_amount:.2f}",
                 "fee": f"{r.fee:.2f}"}
                for r in reminders]
        write_csv(os.path.join(output_dir, "reminders.csv"), rows,
                  ["member_id", "year", "level", "open_amount", "fee"])
    except Exception as e:
        print(f"Warning: writing reminders.csv failed: {e}", file=sys.stderr)

    try:
        import os as os_mod
        for i, lp in enumerate(letter_paths):
            if lp:
                if i < len(reminders):
                    letter_path = os_mod.path.join(output_dir, 'letters', f"{reminders[i].member_id}.txt")
                else:
                    letter_path = os_mod.path.join(output_dir, 'letters', 'unknown.txt')
                os_mod.makedirs(os_mod.path.dirname(letter_path), exist_ok=True)
                with open(letter_path, 'w', encoding='utf-8') as f:
                    f.write(lp)
    except Exception as e:
        print(f"Warning: writing letters failed: {e}", file=sys.stderr)

    # Re-write open_items.csv to include reminder_fee items
    try:
        rows = [{"member_id": o.member_id, "year": o.year, "kind": o.kind,
                 "date": o.date, "amount_original": f"{o.amount_original:.2f}",
                 "amount_open": f"{o.amount_open:.2f}"}
                for o in open_items if o.amount_open > 0]
        write_csv(os.path.join(output_dir, "open_items.csv"), rows,
                  ["member_id", "year", "kind", "date", "amount_original", "amount_open"])
    except Exception as e:
        print(f"Warning: re-writing open_items.csv failed: {e}", file=sys.stderr)

    # Re-compute owed.csv
    try:
        owed_list = []
        owed_dict = {}
        for oi in open_items:
            if oi.kind != "credit" and oi.amount_open > 0:
                owed_dict[oi.member_id] = owed_dict.get(oi.member_id, 0) + oi.amount_open
        for mid, amount in owed_dict.items():
            if amount > 0:
                owed_list.append({"member_id": mid, "amount": f"{round(amount, 2):.2f}"})
        owed_list.sort(key=lambda x: x["member_id"])
        write_csv(os.path.join(output_dir, "owed.csv"), owed_list,
                  ["member_id", "amount"])
    except Exception as e:
        print(f"Warning: re-writing owed.csv failed: {e}", file=sys.stderr)

    # Step 7: Direct debit (T12)
    try:
        from clubadmin.direct_debit import process_direct_debit
        pain_content, collections_list = process_direct_debit(
            members, mandates, owed_list, collections_prev, config, []
        )
    except NotImplementedError:
        print("Warning: direct_debit module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"Warning: direct_debit processing failed: {e}", file=sys.stderr)

    try:
        if collections_list:
            rows = [{"mandate_id": c.mandate_id, "member_id": c.member_id,
                     "sequence": c.sequence, "amount": f"{c.amount:.2f}"}
                    for c in collections_list]
            write_csv(os.path.join(output_dir, "collections.csv"), rows,
                      ["mandate_id", "member_id", "sequence", "amount"])
    except Exception as e:
        print(f"Warning: writing collections.csv failed: {e}", file=sys.stderr)

    try:
        if collections_list and pain_content:
            write_xml(os.path.join(output_dir, "pain008.xml"), pain_content)
    except Exception as e:
        print(f"Warning: writing pain008.xml failed: {e}", file=sys.stderr)

        # Step 8: Events (T14) - must be before bookkeeping for guest entries
    try:
        from clubadmin.events import process_events
        participants, summaries, _event_items = process_events(
            events_data, registrations_data, members, config, config.today
        )
        # Write event_participants.csv
        if participants:
            rows = [{"event_id": p.event_id, "reg_id": p.reg_id,
                     "member_id": p.member_id, "guest_name": p.guest_name,
                     "status": p.status, "fee": f"{p.fee:.2f}"}
                    for p in participants]
            write_csv(os.path.join(output_dir, "event_participants.csv"), rows,
                      ["event_id", "reg_id", "member_id", "guest_name", "status", "fee"])
        # Write events_summary.csv
        if summaries:
            rows = [{"event_id": s.event_id, "name": s.name, "date": s.date,
                     "capacity": s.capacity, "places_taken": s.places_taken,
                     "waitlist": s.waitlist,
                     "income_members": f"{s.income_members:.2f}",
                     "income_guests": f"{s.income_guests:.2f}"}
                    for s in summaries]
            write_csv(os.path.join(output_dir, "events_summary.csv"), rows,
                      ["event_id", "name", "date", "capacity", "places_taken",
                       "waitlist", "income_members", "income_guests"])
    except NotImplementedError:
        print("Warning: events module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"Warning: events processing failed: {e}", file=sys.stderr)

    # Step 8: Bookkeeping (T13)
    try:
        from clubadmin.bookkeeping import create_journal
        # Extract return allocations (rule R-48) for bookkeeping
        return_allocs = [a for a in allocations if getattr(a, "rule", None) == "R-48"]
        journal, trial_balance, closing_data = create_journal(
            open_items, allocations, credits_list, expenses,
            opening_balances, open_items_prev, credits_prev,
            members, config, return_allocs, unmatched_list, events_data, reminders, output_dir,
            participants=participants
        )
    except NotImplementedError:
        print("Warning: bookkeeping module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"Warning: bookkeeping processing failed: {e}", file=sys.stderr)

    try:
        rows = [{"entry_id": j.entry_id, "date": j.date, "debit": j.debit,
                 "credit": j.credit, "amount": f"{j.amount:.2f}",
                 "text": j.text}
                for j in journal]
        write_csv(os.path.join(output_dir, "journal.csv"), rows,
                  ["entry_id", "date", "debit", "credit", "amount", "text"])
    except Exception as e:
        print(f"Warning: writing journal.csv failed: {e}", file=sys.stderr)

    try:
        rows = [{"account": t.account, "debit": t.debit,
                 "credit": t.credit,
                 "balance": t.balance}
                for t in trial_balance]
        write_csv(os.path.join(output_dir, "trial_balance.csv"), rows,
                  ["account", "debit", "credit", "balance"])
    except Exception as e:
        print(f"Warning: writing trial_balance.csv failed: {e}", file=sys.stderr)

    try:
        if isinstance(closing_data, dict):
            data = closing_data
        else:
            data = {"year": closing_data.year, "income": closing_data.income,
                    "expenses": closing_data.expenses, "result": closing_data.result,
                    "balances": closing_data.balances}
        write_json(os.path.join(output_dir, "closing.json"), data)
    except Exception as e:
        print(f"Warning: writing closing.json failed: {e}", file=sys.stderr)

    # Step 10: Privacy (T15)
    try:
        from clubadmin.privacy import process_privacy_requests
        privacy_log, _updated_members, _privacy_files = process_privacy_requests(
            privacy_requests, members, audit_entries, fees,
            allocations, open_items, reminders, [], config
        )
    except NotImplementedError:
        print("Warning: privacy module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"Warning: privacy processing failed: {e}", file=sys.stderr)

    try:
        rows = [{"request_id": p.request_id, "date": p.date,
                 "member_id": p.member_id, "type": p.type,
                 "result": p.result}
                for p in privacy_log]
        write_csv(os.path.join(output_dir, "privacy_log.csv"), rows,
                  ["request_id", "date", "member_id", "type", "result"])
    except Exception as e:
        print(f"Warning: writing privacy_log.csv failed: {e}", file=sys.stderr)

    # Write audit.csv after privacy processing (deletion entries added)
    try:
        rows = [{"date": a.date, "change_id": a.change_id, "member_id": a.member_id,
                 "field": a.field, "old_value": a.old_value, "new_value": a.new_value}
                for a in audit_entries]
        write_csv(os.path.join(output_dir, "audit.csv"), rows,
                  ["date", "change_id", "member_id", "field", "old_value", "new_value"])
    except Exception as e:
        print(f"Warning: writing audit.csv failed: {e}", file=sys.stderr)

    # Step 11: Report (T16)
    try:
        from clubadmin.report import generate_report
        report_data = generate_report(
            members_current, fees, allocations, owed_list, open_items,
            journal, config, config.today, config.year, unmatched_list
        )
    except NotImplementedError:
        print("Warning: report module not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"Warning: report processing failed: {e}", file=sys.stderr)

    try:
        if isinstance(report_data, dict):
            data = report_data
        else:
            data = {"year": report_data.year,
                    "members_total": report_data.members_total,
                    "members_by_class": report_data.members_by_class,
                    "joined_in_year": report_data.joined_in_year,
                    "left_in_year": report_data.left_in_year,
                    "fees_billed": report_data.fees_billed,
                    "fees_collected": report_data.fees_collected,
                    "open_total": report_data.open_total,
                    "open_previous_years": report_data.open_previous_years,
                    "event_income": report_data.event_income,
                    "unassigned_receipts": report_data.unassigned_receipts}
        write_json(os.path.join(output_dir, "report.json"), data)
    except Exception as e:
        print(f"Warning: writing report.json failed: {e}", file=sys.stderr)


    # Create output directories for all possible outputs
    for d in ['letters', 'privacy']:
        os.makedirs(os.path.join(output_dir, d), exist_ok=True)
    
    # Write privacy files
    try:
        for privacy_path, privacy_data in _privacy_files:
            full_path = os.path.join(output_dir, privacy_path)
            with open(full_path, 'w', encoding='utf-8') as pf:
                json.dump(privacy_data, pf, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Warning: writing privacy files failed: {e}", file=sys.stderr)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python main.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(2)
    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    run_batch(input_dir, output_dir)
    print(f"Batch processing complete. Output in {output_dir}")
