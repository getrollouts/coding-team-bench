from __future__ import annotations
import os
from datetime import datetime, timedelta
from collections import defaultdict
from clubadmin.data_types import Member, Reminder, OpenItem

def compute_reminders(members, open_items, config, reminders_prev, reminder_blocks, mandates):
    year = config.get("year", 2026)
    today_str = config.get("today", "2026-12-15")
    due_date_str = config.get("due_date", "2026-03-31")
    reminder_fees = config.get("reminder_fees", {"1": 0, "2": 10, "3": 20})
    today = datetime.strptime(today_str, "%Y-%m-%d").date()
    due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
    member_by_id = {m.member_id: m for m in members}
    blocked_members = set()
    for block in reminder_blocks:
        blocked_members.add(block["member_id"])
    prev_levels = defaultdict(int)
    for rp in reminders_prev:
        mid, yr, lvl = rp["member_id"], rp["year"], rp["level"]
        if lvl > prev_levels[(mid, yr)]:
            prev_levels[(mid, yr)] = lvl
    active_mandate_members = set()
    for m in mandates:
        if m.get("status") == "active" and m.get("signed", "") <= today_str:
            active_mandate_members.add(m["member_id"])
    open_amount_by_member = defaultdict(float)
    for oi in open_items:
        if oi.amount_open > 0:
            open_amount_by_member[oi.member_id] += oi.amount_open
    reminders = []
    for oi in list(open_items):
        if oi.kind == "fee" and oi.year == year and oi.amount_open > 0:
            mid = oi.member_id
            member = member_by_id.get(mid)
            if member is None:
                continue
            if member.joined and member.joined > due_date_str:
                jd = datetime.strptime(member.joined, "%Y-%m-%d").date()
                effective_due = jd + timedelta(days=30)
                overdue_days = (today - effective_due).days
            else:
                overdue_days = (today - due_date).days
            if overdue_days <= 14:
                continue
            if overdue_days > 74:
                level = 3
            elif overdue_days > 44:
                level = 2
            else:
                level = 1
            prev_max_level = prev_levels.get((mid, year), 0)
            new_level = min(level, prev_max_level + 1)
            if new_level <= prev_max_level:
                continue
            if mid in blocked_members or mid in active_mandate_members:
                continue
            if open_amount_by_member.get(mid, 0) < 5.00:
                continue
            fee = reminder_fees.get(str(new_level), 0)
            existing = None
            for eoi in open_items:
                if eoi.member_id == mid and eoi.kind == "reminder_fee" and eoi.year == year:
                    existing = eoi
                    break
            if existing is not None:
                existing.amount_original += fee
                existing.amount_open += fee
            else:
                open_items.append(OpenItem(member_id=mid, year=year, kind="reminder_fee", date=today_str, amount_original=fee, amount_open=fee))
            reminders.append(Reminder(member_id=mid, year=year, level=new_level, open_amount=open_amount_by_member.get(mid, 0), fee=fee))
    reminders.sort(key=lambda r: r.member_id)
    return reminders

def write_reminder_letters(reminders, members, open_items, config, output_dir):
    member_by_id = {m.member_id: m for m in members}
    for rem in reminders:
        member = member_by_id.get(rem.member_id)
        if member is None:
            continue
        fn = member.first_name
        ln = member.last_name
        st = member.street
        zp = member.zip
        ci = member.city
        mi = []
        for oi in open_items:
            if oi.member_id == rem.member_id and oi.amount_open > 0:
                if not (oi.kind == "reminder_fee" and oi.year == rem.year):
                    mi.append(oi)
        mi.sort(key=lambda o: (o.year, {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}.get(o.kind, 4), o.date, ""))
        lt = {1: "Please pay within 30 days.", 2: "Please pay within 14 days.", 3: "This is our final notice. Please pay within 10 days."}.get(rem.level, "")
        il = ["  {} {} {:.2f}".format(o.year, o.kind, o.amount_open) for o in mi]
        if rem.fee > 0:
            il.append("  {} reminder_fee {:.2f}".format(rem.year, rem.fee))
        total = rem.open_amount + rem.fee
        L = []
        L.append("{} {}".format(fn, ln))
        L.append(st)
        L.append("{} {}".format(zp, ci))
        L.append("")
        L.append("Reminder {} for the membership fee {}".format(rem.level, rem.year))
        L.append("")
        L.append("Dear {} {},".format(fn, ln))
        L.append("")
        L.append("according to our records the following amounts are still open:")
        L.extend(il)
        L.append("")
        L.append("Total: {:.2f}".format(total))
        L.append("")
        L.append(lt)
        L.append("")
        L.append("SC Example, treasurer")
        letter = chr(10).join(L) + chr(10)
        lp = os.path.join(output_dir, "letters", "{}.txt".format(rem.member_id))
        os.makedirs(os.path.dirname(lp), exist_ok=True)
        with open(lp, "w", encoding="utf-8") as f:
            f.write(letter)
