"""Main processing pipeline."""
from __future__ import annotations

import sys
import os
import json
import csv
import io
from collections import defaultdict


def write_csv(filepath: str, rows: list[dict], fieldnames: list[str]) -> None:
    """Write rows to a CSV file."""
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def write_json(filepath: str, data: dict) -> None:
    """Write data to a JSON file."""
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def write_text(filepath: str, text: str) -> None:
    """Write text to a file."""
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(text)


def fmt_amount(val: float) -> str:
    """Format an amount with exactly 2 decimals."""
    return f"{val:.2f}"


def try_step(step_name: str, func):
    """Run a step, catch NotImplementedError and any exception."""
    try:
        func()
    except NotImplementedError:
        print(f"WARNING: {step_name} not implemented yet", file=sys.stderr)
    except Exception as e:
        print(f"WARNING: {step_name} failed: {e}", file=sys.stderr)


def main() -> None:
    """Main entry point."""
    if len(sys.argv) < 4:
        print("Usage: python -m clubadmin.pipeline <mode> <input_dir> <output_dir_or_port>", file=sys.stderr)
        sys.exit(1)

    mode = sys.argv[1]
    input_dir = sys.argv[2]
    output_or_port = sys.argv[3]

    # Validate required input files
    config_path = os.path.join(input_dir, "config.json")
    members_path = os.path.join(input_dir, "members.csv")
    if not os.path.exists(config_path):
        print(f"Error: Required file not found: {config_path}", file=sys.stderr)
        sys.exit(2)
    if not os.path.exists(members_path):
        print(f"Error: Required file not found: {members_path}", file=sys.stderr)
        sys.exit(2)

    if mode == "serve":
        port = int(output_or_port)
        output_dir = os.path.join("/tmp", f"clubadmin_serve_{port}")
    else:
        output_dir = output_or_port

    os.makedirs(output_dir, exist_ok=True)

    # Import modules
    from clubadmin.input_reading import (
        read_config, read_members, read_member_changes,
        read_open_items_prev, read_credits_prev,
        read_reminders_prev, read_reminder_blocks,
        read_collections_prev, read_mandates,
        read_expenses, read_opening_balances,
        read_events, read_registrations,
        read_privacy_requests,
    )

    # Read all inputs
    config = read_config(input_dir)
    members = read_members(input_dir)
    changes = read_member_changes(input_dir)
    open_items_prev = read_open_items_prev(input_dir)
    credits_prev = read_credits_prev(input_dir)
    reminders_prev_data = read_reminders_prev(input_dir)
    reminder_blocks_data = read_reminder_blocks(input_dir)
    collections_prev_data = read_collections_prev(input_dir)
    mandates = read_mandates(input_dir)
    expenses = read_expenses(input_dir)
    opening_balances = read_opening_balances(input_dir)
    events = read_events(input_dir)
    registrations = read_registrations(input_dir)
    privacy_requests = read_privacy_requests(input_dir)

    year = config.get("year", 2026)
    today = config.get("today", "2026-12-15")

    # Initialize all output variables before try blocks
    members_current = list(members)
    rejected_changes = []
    audit_lines = []
    fee_dicts_list = []
    open_items_list = []
    bank_lines_list = []
    match_results_list = []
    allocations_list = []
    unmatched_list = []
    credits_list = []
    reminders_list = []

    # =========================================================================
    # Step 1: Member changes (T02)
    # Outputs: F-03 (rejected_changes.csv), F-04 (audit.csv)
    # =========================================================================
    import copy
    original_members = {m.member_id: copy.deepcopy(m) for m in members}
    def step1():
        from clubadmin.members import apply_member_changes
        nonlocal members_current, rejected_changes, audit_lines
        members_current, rejected_changes, audit_lines = apply_member_changes(
            members, changes, today
        )
        write_csv(
            os.path.join(output_dir, "rejected_changes.csv"),
            rejected_changes,
            ["change_id", "member_id", "field", "reason"],
        )
        write_csv(
            os.path.join(output_dir, "audit.csv"),
            audit_lines,
            ["date", "change_id", "member_id", "field", "old_value", "new_value"],
        )
    try_step("Step 1 (member changes)", step1)

    # =========================================================================
    # Step 2: Members current (F-01)
    # =========================================================================
    def step2_members():
        member_dicts = []
        for m in members_current:
            member_dicts.append({
                "member_id": m.member_id,
                "first_name": m.first_name,
                "last_name": m.last_name,
                "birth_date": m.birth_date,
                "street": m.street,
                "zip": m.zip,
                "city": m.city,
                "email": m.email,
                "iban": m.iban,
                "family_id": m.family_id,
                "status": m.status,
                "joined": m.joined,
                "left": m.left,
            })
        write_csv(
            os.path.join(output_dir, "members_current.csv"),
            member_dicts,
            ["member_id", "first_name", "last_name", "birth_date", "street",
             "zip", "city", "email", "iban", "family_id", "status",
             "joined", "left"],
        )
    try_step("Step 2 (members_current.csv)", step2_members)

    # =========================================================================
    # Step 2b: Duplicates (F-02)
    # =========================================================================
    def step2_dupes():
        from clubadmin.duplicates import find_duplicates
        dupes = find_duplicates(members_current)
        write_csv(
            os.path.join(output_dir, "duplicates.csv"),
            dupes,
            ["member_id_a", "member_id_b", "reason"],
        )
    try_step("Step 2 (duplicates.csv)", step2_dupes)

    # =========================================================================
    # Step 3: Fees (F-10)
    # =========================================================================
    def step3_fees():
        from clubadmin.fees import compute_fees
        fees = compute_fees(members_current, config, input_dir, changes, original_members)
        nonlocal fee_dicts_list
        fee_dicts_list = []
        for f in fees:
            fee_dicts_list.append({
                "member_id": f["member_id"],
                "year": f["year"],
                "class_h1": f.get("class_h1", ""),
                "class_h2": f.get("class_h2", ""),
                "fee_h1": fmt_amount(f["fee_h1"]),
                "fee_h2": fmt_amount(f["fee_h2"]),
                "discount": fmt_amount(f["discount"]),
                "family_reduction": fmt_amount(f["family_reduction"]),
                "fee": fmt_amount(f["fee"]),
            })
        write_csv(
            os.path.join(output_dir, "fees.csv"),
            fee_dicts_list,
            ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2",
             "discount", "family_reduction", "fee"],
        )
    try_step("Step 3 (fees.csv)", step3_fees)

    # =========================================================================
    # Step 4: Open items (internal, feeds into later steps)
    # =========================================================================
    def step4_open_items():
        from clubadmin.open_items import create_open_items
        nonlocal open_items_list
        open_items_list = create_open_items(
            members_current, fee_dicts_list, open_items_prev, credits_prev, year
        )
    try_step("Step 4 (open_items)", step4_open_items)

    # =========================================================================
    # Step 5: Bank lines (internal)
    # =========================================================================
    def step5_bank():
        from clubadmin.bank import read_bank_csv, read_camt_xml, merge_bank_lines
        nonlocal bank_lines_list
        csv_lines = read_bank_csv(input_dir)
        camt_lines = read_camt_xml(input_dir)
        bank_lines_list = merge_bank_lines(csv_lines, camt_lines)
    try_step("Step 5 (bank lines)", step5_bank)

    # =========================================================================
    # Step 6: Matching (internal)
    # =========================================================================
    def step6_matching():
        from clubadmin.matching import match_payments
        nonlocal match_results_list
        match_results_list = match_payments(bank_lines_list, members_current)
    try_step("Step 6 (matching)", step6_matching)

    # =========================================================================
    # Step 7: Allocation, credits, returns
    # Outputs: F-20 (allocations.csv), F-21 (unmatched.csv), F-22 (credits.csv)
    # =========================================================================
    def step7_alloc():
        from clubadmin.allocation import allocate_payments
        from clubadmin.returns import process_returns, get_return_booking_ids
        nonlocal allocations_list, open_items_list, credits_list
        allocations_list, open_items_list, credits_list = allocate_payments(
            match_results_list, open_items_list, credits_prev,
            bank_lines_list, config, members_current
        )
        return_booking_ids, unknown_return_lines = get_return_booking_ids(bank_lines_list)
        open_items_list, allocations_list, credits_list, reversed_booking_ids, unknown_return_lines_from_process = process_returns(
            bank_lines_list, open_items_list, allocations_list,
            credits_list, config, returned_booking_ids=return_booking_ids
        )
        # Merge unknown returns from process_returns with those from get_return_booking_ids
        unknown_return_lines.extend(unknown_return_lines_from_process)

        # F-20: allocations.csv
        alloc_dicts = []
        for a in allocations_list:
            alloc_dicts.append({
                "booking_id": a.booking_id,
                "date": a.date,
                "member_id": a.member_id,
                "rule": a.rule,
                "item_year": a.year,
                "item_kind": a.kind,
                "amount": fmt_amount(a.amount),
            })
        write_csv(
            os.path.join(output_dir, "allocations.csv"),
            alloc_dicts,
            ["booking_id", "date", "member_id", "rule", "item_year", "item_kind", "amount"],
        )

        # F-21: unmatched.csv
        matched_booking_ids = set()
        for mr in match_results_list:
            if mr.rule_applied != 'R-44':
                matched_booking_ids.add(mr.booking_id)
        # Also add return_booking_ids as "matched" so they don't appear unmatched
        matched_booking_ids.update(return_booking_ids)
        # Also add reversed_booking_ids so reversed payments are excluded from unmatched
        matched_booking_ids.update(reversed_booking_ids)
        unmatched_dicts = []
        for b in bank_lines_list:
            if b.booking_id not in matched_booking_ids:
                unmatched_dicts.append({
                    "booking_id": b.booking_id,
                    "date": b.date,
                    "amount": fmt_amount(b.amount),
                    "sender": b.sender,
                    "reference": b.reference,
                    "reason": "no_match",
                })
        # Add unknown returns to unmatched
        for b in unknown_return_lines:
            unmatched_dicts.append({
                "booking_id": b.booking_id,
                "date": b.date,
                "amount": fmt_amount(b.amount),
                "sender": b.sender,
                "reference": b.reference,
                "reason": "unknown_return",
            })
        write_csv(
            os.path.join(output_dir, "unmatched.csv"),
            unmatched_dicts,
            ["booking_id", "date", "amount", "sender", "reference", "reason"],
        )

        # F-22: credits.csv (sorted by member_id)
        credits_list.sort(key=lambda c: c.member_id)
        credit_dicts = []
        for c in credits_list:
            credit_dicts.append({
                "member_id": c.member_id,
                "amount": fmt_amount(c.amount),
            })
        write_csv(
            os.path.join(output_dir, "credits.csv"),
            credit_dicts,
            ["member_id", "amount"],
        )
    try_step("Step 7 (allocation/credits/returns)", step7_alloc)

    # =========================================================================
    # Step 8: Reminders
    # Outputs: F-40, F-41
    # Also: F-23 (owed.csv), F-24 (open_items.csv) - after reminders add fees
    # =========================================================================
    def step8_reminders():
        from clubadmin.reminders import compute_reminders, write_reminder_letters
        nonlocal reminders_list
        reminders_list = compute_reminders(
            members_current, open_items_list, config,
            reminders_prev_data, reminder_blocks_data, mandates
        )
        # F-40: reminders.csv
        rem_dicts = []
        for r in reminders_list:
            rem_dicts.append({
                "member_id": r.member_id,
                "year": r.year,
                "level": r.level,
                "open_amount": fmt_amount(r.open_amount),
                "fee": fmt_amount(r.fee),
            })
        write_csv(
            os.path.join(output_dir, "reminders.csv"),
            rem_dicts,
            ["member_id", "year", "level", "open_amount", "fee"],
        )

        # F-41: letters/
        write_reminder_letters(
            reminders_list, members_current, open_items_list,
            config, output_dir
        )

        # F-24: open_items.csv (only items with amount_open > 0)
        # Sort by R-30 within member
        from clubadmin.open_items import _r30_sort_key
        open_item_dicts = []
        for oi in open_items_list:
            if oi.amount_open > 0:
                open_item_dicts.append({
                    "member_id": oi.member_id,
                    "year": oi.year,
                    "kind": oi.kind,
                    "date": oi.date,
                    "amount_original": fmt_amount(oi.amount_original),
                    "amount_open": fmt_amount(oi.amount_open),
                })
        open_item_dicts.sort(key=lambda d: (d["member_id"], int(d["year"]) or 0, {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}.get(d["kind"], 4), d["date"]))
        write_csv(
            os.path.join(output_dir, "open_items.csv"),
            open_item_dicts,
            ["member_id", "year", "kind", "date", "amount_original", "amount_open"],
        )

        # F-23: owed.csv
        owed_by_member = defaultdict(float)
        for oi in open_items_list:
            if oi.amount_open > 0:
                owed_by_member[oi.member_id] += oi.amount_open
        owed_dicts = []
        for mid, amt in sorted(owed_by_member.items()):
            owed_dicts.append({
                "member_id": mid,
                "amount": fmt_amount(amt),
            })
        write_csv(
            os.path.join(output_dir, "owed.csv"),
            owed_dicts,
            ["member_id", "amount"],
        )
    try_step("Step 8 (reminders)", step8_reminders)

    # =========================================================================
    # Step 9: Privacy requests (Section 12)
    # =========================================================================
    def step9_privacy():
        nonlocal members_current, audit_lines
        from clubadmin.members import anonymize_member
        
        open_item_member_ids = set()
        for oi in open_items_list:
            if oi.amount_open > 0:
                open_item_member_ids.add(oi.member_id)
        
        credit_member_ids = set()
        for c in credits_list:
            if c.amount > 0:
                credit_member_ids.add(c.member_id)
        
        sorted_requests = sorted(privacy_requests, key=lambda r: (r.date, r.request_id))
        
        for req in sorted_requests:
            if req.request_type != "delete":
                continue
            
            member_id = req.member_id
            member = None
            for m in members_current:
                if m.member_id == member_id:
                    member = m
                    break
            
            if member is None:
                continue
            
            if member.left == "" or member.left > req.date:
                continue
            
            if member_id in open_item_member_ids or member_id in credit_member_ids:
                continue
            
            for i, m in enumerate(members_current):
                if m.member_id == member_id:
                    members_current[i] = anonymize_member(m)
                    break
            
            audit_lines.append({
                "date": req.date,
                "change_id": req.request_id,
                "member_id": member_id,
                "field": "*",
                "old_value": "",
                "new_value": "deleted",
            })
        
        write_csv(
            os.path.join(output_dir, "audit.csv"),
            audit_lines,
            ["date", "change_id", "member_id", "field", "old_value", "new_value"],
        )
    try_step("Step 9 (privacy requests)", step9_privacy)

    # If serve mode, start HTTP server
    if mode == "serve":
        start_http_server(output_or_port, {
            "members_current": [dict(m) for m in members_current],
            "open_items": [
                {"member_id": oi.member_id, "year": oi.year, "kind": oi.kind,
                 "date": oi.date, "amount_original": fmt_amount(oi.amount_original),
                 "amount_open": fmt_amount(oi.amount_open)}
                for oi in open_items_list if oi.amount_open > 0
            ],
            "owed": [
                {"member_id": mid, "amount": fmt_amount(amt)}
                for mid, amt in sorted(
                    {oi.member_id: sum(oi2.amount_open for oi2 in open_items_list
                       if oi2.member_id == oi.member_id and oi2.amount_open > 0)
                     for oi in open_items_list if oi.amount_open > 0}.items()
                )
            ],
        }, config)


def start_http_server(port: int, outputs: dict, config: dict) -> None:
    """Start a simple HTTP server."""
    from http.server import HTTPServer, BaseHTTPRequestHandler

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/health":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "ok"}).encode())
            elif self.path.startswith("/members/"):
                member_id = self.path.split("/")[-1]
                members_data = outputs.get("members_current", [])
                found = None
                for m in members_data:
                    if m.get("member_id") == member_id:
                        found = dict(m)
                        break
                if found:
                    owed_data = outputs.get("owed", [])
                    owed = 0.0
                    for o in owed_data:
                        if o.get("member_id") == member_id:
                            owed = float(o.get("amount", 0))
                            break
                    found["owed"] = owed
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps(found).encode())
                else:
                    self.send_response(404)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "not found"}).encode())
            elif self.path == "/open_items":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(outputs.get("open_items", [])).encode())
            elif self.path == "/report":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(outputs.get("report", {})).encode())
            else:
                self.send_response(404)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": "not found"}).encode())

        def log_message(self, format, *args):
            pass

    server = HTTPServer(("127.0.0.1", int(port)), Handler)
    print(f"Server running on port {port}", file=sys.stderr)
    server.serve_forever()


if __name__ == "__main__":
    main()
