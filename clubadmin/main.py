"""Main entry point for the club administration system."""
from __future__ import annotations
import sys
import os
import json
import csv
from datetime import date
from decimal import Decimal

from .data_types import (
    round_half_up, fmt_amount, write_csv_file, write_json_file,
    Member, MemberChange, RejectedChange, AuditEntry, Duplicate,
    OpenItem, Allocation, Reminder, FeeRecord, JournalEntry,
    TrialBalance, Closing, Config,
)
from . import input as input_mod
from . import members as members_mod
from . import fees as fees_mod
from . import payments as payments_mod
from . import reminders as reminders_mod
from . import bookkeeping as bookkeeping_mod
from . import events as events_mod
from . import reports as reports_mod
from . import privacy as privacy_mod


def ensure_output_dir(output_dir: str) -> None:
    """Create output directory if it doesn't exist."""
    os.makedirs(output_dir, exist_ok=True)


def load_all_inputs(input_dir: str) -> dict:
    """Load all input files from the input directory."""
    inputs = {}
    inputs["config"] = input_mod.read_config(input_dir)
    inputs["members"] = input_mod.read_members(input_dir)
    inputs["member_changes"] = input_mod.read_member_changes(input_dir)
    inputs["open_items_prev"] = input_mod.read_open_items_prev(input_dir)
    inputs["credits_prev"] = input_mod.read_credits_prev(input_dir)
    inputs["bank_files"] = input_mod.read_bank_files(input_dir)
    inputs["camt_files"] = input_mod.read_camt_files(input_dir)
    inputs["reminders_prev"] = input_mod.read_reminders_prev(input_dir)
    inputs["reminder_blocks"] = input_mod.read_reminder_blocks(input_dir)
    inputs["mandates"] = input_mod.read_mandates(input_dir)
    inputs["collections_prev"] = input_mod.read_collections_prev(input_dir)
    inputs["events"] = input_mod.read_events(input_dir)
    inputs["registrations"] = input_mod.read_registrations(input_dir)
    inputs["privacy_requests"] = input_mod.read_privacy_requests(input_dir)
    inputs["expenses"] = input_mod.read_expenses(input_dir)
    inputs["opening_balances"] = input_mod.read_opening_balances(input_dir)
    inputs["discounts"] = input_mod.read_discounts(input_dir)
    return inputs


def run_batch(input_dir: str, output_dir: str) -> None:
    """Run the full batch processing pipeline."""
    ensure_output_dir(output_dir)
    inputs = load_all_inputs(input_dir)
    config = inputs["config"]

    # State that flows through the pipeline
    state = {
        "members": inputs["members"],
        "member_changes": inputs["member_changes"],
        "config": config,
        "open_items_prev": inputs["open_items_prev"],
        "credits_prev": inputs["credits_prev"],
        "bank_files": inputs["bank_files"],
        "camt_files": inputs["camt_files"],
        "reminders_prev": inputs["reminders_prev"],
        "reminder_blocks": inputs["reminder_blocks"],
        "mandates": inputs["mandates"],
        "collections_prev": inputs["collections_prev"],
        "events": inputs["events"],
        "registrations": inputs["registrations"],
        "privacy_requests": inputs["privacy_requests"],
        "expenses": inputs["expenses"],
        "opening_balances": inputs["opening_balances"],
        "discounts": inputs["discounts"],
    }

    # Section 3: Members (T02, T03) - R-10, R-11, R-12, R-13
    try:
        state["members_current"], state["rejected_changes"], state["audit_entries"] = \
            members_mod.apply_member_changes(
                state["members"], state["member_changes"], config.today
            )
        write_members_current(
            state["members_current"],
            os.path.join(output_dir, "members_current.csv")
        )
        print("Step 1 (members): OK")
    except Exception as e:
        print(f"WARNING: Step 1 (members) failed: {e}", file=sys.stderr)
        state["rejected_changes"] = []
        state["audit_entries"] = []
        state["members_current"] = state["members"]

    # Detect duplicates
    try:
        state["duplicates"] = members_mod.detect_duplicates(
            state["members_current"]
        )
        write_duplicates(
            state["duplicates"],
            os.path.join(output_dir, "duplicates.csv")
        )
        print("Step 2 (duplicates): OK")
    except Exception as e:
        print(f"WARNING: Step 2 (duplicates) failed: {e}", file=sys.stderr)
        state["duplicates"] = []

    # Write F-03 rejected_changes.csv
    try:
        write_rejected_changes(
            state["rejected_changes"],
            os.path.join(output_dir, "rejected_changes.csv")
        )
        print("Step 3 (rejected_changes): OK")
    except Exception as e:
        print(f"WARNING: Step 3 (rejected_changes) failed: {e}", file=sys.stderr)
        state["rejected_changes"] = []

    # Section 4: Fees (T04) - R-20, R-21, R-22, R-23
    try:
        # Attach status history and original status to members for fee computation
        status_history_map = {}
        original_status_map = {}
        for change in state["member_changes"]:
            if change.field == "status":
                mid = change.member_id
                if mid not in status_history_map:
                    status_history_map[mid] = []
                status_history_map[mid].append((change.date, change.new_value))
        for m in state["members"]:
            original_status_map[m.member_id] = m.status
        for m in state["members_current"]:
            if m.member_id in status_history_map:
                m._status_history = sorted(status_history_map[m.member_id], key=lambda x: x[0])
                m._original_status = original_status_map.get(m.member_id, m.status)
            else:
                m._status_history = []
                m._original_status = m.status
        
        state["fees"] = fees_mod.compute_fees(
            state["members_current"],
            config.year,
            config.fees,
            config.family_cap,
            state["discounts"],
        )
        write_fees(
            state["fees"],
            os.path.join(output_dir, "fees.csv")
        )
        print("Step 5 (fees): OK")
    except Exception as e:
        print(f"WARNING: Step 5 (fees) failed: {e}", file=sys.stderr)
        state["fees"] = []

    # Section 5: Open items (T05) - R-30
    try:
        state["open_items"] = build_open_items(
            state["open_items_prev"],
            state["fees"],
            state["members_current"],
        )
        print("Step 6 (open_items): OK")
    except Exception as e:
        print(f"WARNING: Step 6 (open_items) failed: {e}", file=sys.stderr)
        state["open_items"] = []

    # Section 6: Payments (T06, T07, T08, T09)
    try:
        state["open_items"], state["credit_allocs_before"] = \
            payments_mod.use_credits_before_bank(
                state["credits_prev"],
                state["open_items"],
                config.year,
            )
        print("Step 7 (credits before bank): OK")
    except Exception as e:
        print(f"WARNING: Step 7 (credits before bank) failed: {e}", file=sys.stderr)
        state["credit_allocs_before"] = []

    # Process bank lines (R-40 to R-45)
    try:
        state["allocations"], state["open_items"], state["unmatched"] = \
            payments_mod.process_bank_lines(
                state["bank_files"],
                state["camt_files"],
                state["members_current"],
                state["open_items"],
                config,
            )
        print("Step 8 (bank lines): OK")
    except Exception as e:
        print(f"WARNING: Step 8 (bank lines) failed: {e}", file=sys.stderr)
        state["allocations"] = []
        state["unmatched"] = []

    # Process returns (R-48)
    try:
        state["allocations"], state["open_items"], state["unmatched"] = \
            payments_mod.process_returns(
                state["bank_files"],
                state["allocations"],
                state["open_items"],
                config,
                state["unmatched"],
            )
        print("Step 9 (returns): OK")
    except Exception as e:
        print(f"WARNING: Step 9 (returns) failed: {e}", file=sys.stderr)

    # Use credits after bank (R-47)
    try:
        state["open_items"], state["credit_allocs_after"] = \
            payments_mod.use_credits_after_bank(
                state["credits_prev"],
                state["open_items"],
                config.today,
            )
        print("Step 10 (credits after bank): OK")
    except Exception as e:
        print(f"WARNING: Step 10 (credits after bank) failed: {e}", file=sys.stderr)

    # Produce payment outputs (F-20, F-22, F-23, F-24)
    try:
        (
            state["allocations_out"],
            state["credits_out"],
            state["owed_out"],
            state["open_items_out"],
        ) = payments_mod.produce_payment_outputs(
            state["allocations"],
            state["open_items"],
            state["credits_prev"],
        )
        write_allocations(
            state["allocations_out"],
            os.path.join(output_dir, "allocations.csv")
        )
        write_credits(
            state["credits_out"],
            os.path.join(output_dir, "credits.csv")
        )
        write_owed(
            state["owed_out"],
            os.path.join(output_dir, "owed.csv")
        )
        write_open_items(
            state["open_items_out"],
            os.path.join(output_dir, "open_items.csv")
        )
        print("Step 11 (payment outputs): OK")
    except Exception as e:
        print(f"WARNING: Step 11 (payment outputs) failed: {e}", file=sys.stderr)

    # Write unmatched.csv (F-21)
    try:
        write_unmatched(
            state["unmatched"],
            os.path.join(output_dir, "unmatched.csv")
        )
        print("Step 12 (unmatched): OK")
    except Exception as e:
        print(f"WARNING: Step 12 (unmatched) failed: {e}", file=sys.stderr)

    # Section 8: Reminders (T10) - R-60, R-61, R-62, R-63
    try:
        state["reminders"], state["letter_paths"] = \
            reminders_mod.process_reminders(
                state["open_items"],
                state["members_current"],
                config,
                state["reminders_prev"],
                state["reminder_blocks"],
                state["mandates"],
                state["collections_prev"],
            )
        write_reminders(
            state["reminders"],
            os.path.join(output_dir, "reminders.csv")
        )
        for lp in state["letter_paths"]:
            write_letter(lp["path"], lp["content"])
        print("Step 13 (reminders): OK")
    except Exception as e:
        print(f"WARNING: Step 13 (reminders) failed: {e}", file=sys.stderr)

    # Section 7: Bookkeeping (if input files exist)
    try:
        if inputs["expenses"] or inputs["opening_balances"]:
            state["journal"], state["trial_balance"], state["closing"] = \
                bookkeeping_mod.compute_journal(
                    state["open_items"],
                    state["allocations"],
                    state["expenses"],
                    state["opening_balances"],
                    config,
                )
            write_journal(
                state["journal"],
                os.path.join(output_dir, "journal.csv")
            )
            write_trial_balance(
                state["trial_balance"],
                os.path.join(output_dir, "trial_balance.csv")
            )
            write_closing(
                state["closing"],
                os.path.join(output_dir, "closing.json")
            )
            print("Step 14 (bookkeeping): OK")
        else:
            state["journal"] = []
            state["trial_balance"] = []
            state["closing"] = {}
            print("Step 14 (bookkeeping): skipped (no input)")
    except Exception as e:
        print(f"WARNING: Step 14 (bookkeeping) failed: {e}", file=sys.stderr)
        state["journal"] = []

    # Section 10: Events (if input files exist)
    try:
        if inputs["events"] or inputs["registrations"]:
            state["participants"], state["event_summaries"] = \
                events_mod.process_events(
                    state["events"],
                    state["registrations"],
                    config,
                )
            write_event_participants(
                state["participants"],
                os.path.join(output_dir, "event_participants.csv")
            )
            write_events_summary(
                state["event_summaries"],
                os.path.join(output_dir, "events_summary.csv")
            )
            print("Step 15 (events): OK")
        else:
            state["participants"] = []
            state["event_summaries"] = []
            print("Step 15 (events): skipped (no input)")
    except Exception as e:
        print(f"WARNING: Step 15 (events) failed: {e}", file=sys.stderr)

    # Section 11: Reports (F-70)
    try:
        state["report"] = reports_mod.generate_report(
            state["members_current"],
            state["fees"],
            state["open_items"],
            state["journal"],
            config,
        )
        write_json_file(
            os.path.join(output_dir, "report.json"),
            state["report"]
        )
        print("Step 16 (report): OK")
    except Exception as e:
        print(f"WARNING: Step 16 (report) failed: {e}", file=sys.stderr)

    # Section 12: Privacy (R-90, R-91, F-80)
    try:
        state["privacy_log"], state["members_current"], state["audit_entries"] = \
            privacy_mod.process_privacy_requests(
                state["privacy_requests"],
                state["members_current"],
                state["audit_entries"],
                state.get("fees", []),
                state.get("allocations", []),
                state.get("open_items", []),
                state.get("reminders", []),
                state.get("participants", []),
            )
        # Write F-04 audit.csv (after privacy to include deletions)
        write_audit(
            state["audit_entries"],
            os.path.join(output_dir, "audit.csv")
        )
        print("Step 4 (audit): OK")
        write_privacy_log(
            state["privacy_log"],
            os.path.join(output_dir, "privacy_log.csv")
        )
        write_members_current(
            state["members_current"],
            os.path.join(output_dir, "members_current.csv")
        )
        print("Step 17 (privacy): OK")
    except Exception as e:
        print(f"WARNING: Step 17 (privacy) failed: {e}", file=sys.stderr)
        state["privacy_log"] = []
        state["audit_entries"] = []
        # Still write audit with whatever we have
        try:
            write_audit(
                state["audit_entries"],
                os.path.join(output_dir, "audit.csv")
            )
        except Exception:
            pass

    print("Batch processing complete.")


def run_serve(input_dir: str, port: str) -> None:
    """Run in serve mode (HTTP interface)."""
    import http.server
    import socketserver
    import tempfile

    tmp_dir = tempfile.mkdtemp(prefix="serve_")
    run_batch(input_dir, tmp_dir)

    class ClubHandler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/health":
                self.send_json({"status": "ok"})
            elif self.path.startswith("/members/"):
                member_id = self.path.split("/")[-1]
                self.handle_member(member_id)
            elif self.path == "/open_items":
                self.handle_open_items()
            elif self.path == "/report":
                self.handle_report()
            else:
                self.send_json({"error": "not found"}, 404)

        def send_json(self, data, status=200):
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

        def handle_member(self, member_id):
            pass

        def handle_open_items(self):
            pass

        def handle_report(self):
            pass

    with socketserver.TCPServer(("127.0.0.1", int(port)), ClubHandler) as httpd:
        print(f"Serving on http://127.0.0.1:{port}")
        httpd.serve_forever()


def write_members_current(members, path: str) -> None:
    """Write F-01 members_current.csv."""
    header = ["member_id", "first_name", "last_name", "birth_date", "street",
              "zip", "city", "email", "iban", "family_id", "status", "joined", "left"]
    rows = []
    for m in members:
        rows.append([
            m.member_id, m.first_name, m.last_name, m.birth_date,
            m.street, m.zip, m.city, m.email, m.iban, m.family_id,
            m.status, m.joined, m.left
        ])
    write_csv_file(path, rows, header)


def write_duplicates(duplicates, path: str) -> None:
    """Write F-02 duplicates.csv."""
    header = ["member_id_a", "member_id_b", "reason"]
    rows = []
    for d in duplicates:
        rows.append([d.member_id_a, d.member_id_b, d.reason])
    write_csv_file(path, rows, header)


def write_rejected_changes(rejected, path: str) -> None:
    """Write F-03 rejected_changes.csv."""
    header = ["change_id", "member_id", "field", "reason"]
    rows = []
    for r in rejected:
        rows.append([r.change_id, r.member_id, r.field, r.reason])
    write_csv_file(path, rows, header)


def write_audit(audit_entries, path: str) -> None:
    """Write F-04 audit.csv."""
    header = ["date", "change_id", "member_id", "field", "old_value", "new_value"]
    rows = []
    for a in audit_entries:
        rows.append([a.date, a.change_id, a.member_id, a.field, a.old_value, a.new_value])
    write_csv_file(path, rows, header)


def write_fees(fees, path: str) -> None:
    """Write F-10 fees.csv."""
    header = ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2",
              "discount", "family_reduction", "fee"]
    rows = []
    for f in fees:
        rows.append([
            f.member_id, f.year,
            f.class_h1 if f.class_h1 else "",
            f.class_h2 if f.class_h2 else "",
            fmt_amount(f.fee_h1), fmt_amount(f.fee_h2),
            fmt_amount(f.discount), fmt_amount(f.family_reduction),
            fmt_amount(f.fee),
        ])
    write_csv_file(path, rows, header)


def write_allocations(allocations, path: str) -> None:
    """Write F-20 allocations.csv."""
    header = ["booking_id", "date", "member_id", "item_year", "item_kind",
              "rule", "amount"]
    rows = []
    for a in allocations:
        rows.append([
            a["booking_id"], a["date"], a["member_id"],
            a["item_year"], a["item_kind"], a["rule"],
            fmt_amount(a["amount"]),
        ])
    write_csv_file(path, rows, header)


def write_unmatched(unmatched, path: str) -> None:
    """Write F-21 unmatched.csv."""
    header = ["booking_id", "date", "amount", "reason"]
    rows = []
    for u in unmatched:
        rows.append([u["booking_id"], u["date"], fmt_amount(u["amount"]), u["reason"]])
    write_csv_file(path, rows, header)


def write_credits(credits, path: str) -> None:
    """Write F-22 credits.csv."""
    header = ["member_id", "amount"]
    rows = []
    for c in credits:
        rows.append([c["member_id"], fmt_amount(c["amount"])])
    write_csv_file(path, rows, header)


def write_owed(owed, path: str) -> None:
    """Write F-23 owed.csv."""
    header = ["member_id", "amount"]
    rows = []
    for o in owed:
        rows.append([o["member_id"], fmt_amount(o["amount"])])
    write_csv_file(path, rows, header)


def write_open_items(items, path: str) -> None:
    """Write F-24 open_items.csv."""
    header = ["member_id", "year", "kind", "date", "amount_original", "amount_open"]
    rows = []
    for item in items:
        rows.append([
            item.member_id, item.year, item.kind, item.date,
            fmt_amount(item.amount_original), fmt_amount(item.amount_open),
        ])
    write_csv_file(path, rows, header)


def write_reminders(reminders, path: str) -> None:
    """Write F-40 reminders.csv."""
    header = ["member_id", "year", "level", "open_amount", "fee"]
    rows = []
    for r in reminders:
        rows.append([
            r.member_id, r.year, r.level,
            fmt_amount(r.open_amount), fmt_amount(r.fee),
        ])
    write_csv_file(path, rows, header)


def write_letter(path: str, content: str) -> None:
    """Write a reminder letter file (F-41)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def write_journal(journal, path: str) -> None:
    """Write F-30 journal.csv."""
    header = ["entry_id", "date", "debit", "credit", "amount", "text"]
    rows = []
    for j in journal:
        rows.append([
            j.entry_id, j.date, j.debit, j.credit,
            fmt_amount(j.amount), j.text,
        ])
    write_csv_file(path, rows, header)


def write_trial_balance(tb, path: str) -> None:
    """Write F-31 trial_balance.csv."""
    header = ["account", "debit", "credit", "balance"]
    rows = []
    for t in tb:
        rows.append([
            t.account, fmt_amount(t.debit), fmt_amount(t.credit),
            fmt_amount(t.balance),
        ])
    write_csv_file(path, rows, header)


def write_closing(closing, path: str) -> None:
    """Write F-32 closing.json."""
    write_json_file(path, closing)


def write_event_participants(participants, path: str) -> None:
    """Write F-60 event_participants.csv."""
    header = ["event_id", "reg_id", "member_id", "guest_name",
              "status", "fee"]
    rows = []
    for p in participants:
        rows.append([
            p["event_id"], p["reg_id"], p["member_id"],
            p["guest_name"], p["status"], fmt_amount(p["fee"]),
        ])
    write_csv_file(path, rows, header)


def write_events_summary(summaries, path: str) -> None:
    """Write F-61 events_summary.csv."""
    header = ["event_id", "name", "date", "capacity", "places_taken",
              "waitlist", "income_members", "income_guests"]
    rows = []
    for s in summaries:
        rows.append([
            s["event_id"], s["name"], s["date"], s["capacity"],
            s["places_taken"], s["waitlist"],
            fmt_amount(s["income_members"]), fmt_amount(s["income_guests"]),
        ])
    write_csv_file(path, rows, header)


def write_privacy_log(log, path: str) -> None:
    """Write F-80 privacy_log.csv."""
    header = ["request_id", "date", "member_id", "type", "result"]
    rows = []
    for l in log:
        rows.append([
            l["request_id"], l["date"], l["member_id"],
            l["type"], l["result"],
        ])
    write_csv_file(path, rows, header)


def build_open_items(open_items_prev, fees, members) -> list:
    """Build open items from previous items and fees (R-30)."""
    items = []
    for item in open_items_prev:
        items.append(OpenItem(
            member_id=item.member_id,
            year=item.year,
            kind=item.kind,
            date=item.date,
            amount_original=Decimal("0.00"),
            amount_open=Decimal("0.00"),
        ))
    for fee in fees:
        if fee.fee > 0:
            join_date = "0001-01-01"
            for m in members:
                if m.member_id == fee.member_id:
                    join_date = m.joined
                    break
            item_date = join_date if join_date > f"{fee.year}-01-01" else f"{fee.year}-01-01"
            items.append(OpenItem(
                member_id=fee.member_id,
                year=fee.year,
                kind="fee",
                date=item_date,
                amount_original=fee.fee,
                amount_open=fee.fee,
            ))
    items.sort(key=lambda x: (x.member_id, x.year, _item_sort_key(x.kind), x.date))
    return items


def _item_sort_key(kind: str) -> int:
    """Sort key for open item kinds (R-30)."""
    order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}
    return order.get(kind, 99)


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python -m clubadmin.main <input_dir> <output_dir>", file=sys.stderr)
        print("       python -m clubadmin.main serve <input_dir> <port>", file=sys.stderr)
        sys.exit(1)

    if sys.argv[1] == "serve":
        if len(sys.argv) < 4:
            print("Usage: python -m clubadmin.main serve <input_dir> <port>", file=sys.stderr)
            sys.exit(1)
        run_serve(sys.argv[2], sys.argv[3])
    else:
        if len(sys.argv) < 3:
            print("Usage: python -m clubadmin.main <input_dir> <output_dir>", file=sys.stderr)
            sys.exit(1)
        run_batch(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()
