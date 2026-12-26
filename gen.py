import os

code = '''
def compute_reminders(members, items_by_member, rem_prev, rem_blk, config, year, today, status_changes_map, active_mandate_members):
    due_date = pd(config["due_date"])
    reminder_fees = config.get("reminder_fees", {})
    blocked = set(row["member_id"] for row in rem_blk)
    prev_levels = defaultdict(int)
    for row in rem_prev:
        if int(row["year"]) == year:
            prev_levels[row["member_id"]] = max(prev_levels[row["member_id"]], int(row["level"]))
    member_open = defaultdict(float)
    for mid, items in items_by_member.items():
        for item in items:
            if item["amount_open"] > 0 and item["kind"] not in ("reminder_fee", "credit", "return_fee"):
                member_open[mid] += item["amount_open"]
    reminders, letters = [], {}
    for mid in sorted(members.keys()):
        m = members[mid]
        if mid in blocked: continue
        if mid in active_mandate_members: continue
        if member_open.get(mid, 0) < 5.0: continue
        fee_open = any(i["kind"] == "fee" and i["year"] == year and i["amount_open"] > 0
                       for i in items_by_member.get(mid, []))
        if not fee_open: continue
        joined = pd(m["joined"])
        if joined and joined > due_date:
            overdue_days = (today - (joined + timedelta(days=30))).days
        else:
            overdue_days = (today - due_date).days
        if overdue_days <= 14: continue
        elif overdue_days <= 44: level = 1
        elif overdue_days <= 74: level = 2
        else: level = 3
        prev = prev_levels.get(mid, 0)
        level = min(level, prev + 1)
        if level <= prev: continue
        open_amt = member_open.get(mid, 0)
        fee = float(reminder_fees.get(str(level), 0))
        reminders.append({"member_id":mid,"year":year,"level":level,"open_amount":open_amt,"fee":fee})
        ll = []
        ll.append(f"{m['first_name']} {m['last_name']}")
        ll.append(f"{m['street']}")
        ll.append(f"{m['zip']} {m['city']}")
        ll.append("")
        ll.append(f"Reminder {level} for the membership fee {year}")
        ll.append("")
        ll.append(f"Dear {m['first_name']} {m['last_name']},")
        ll.append("")
        ll.append("according to our records the following amounts are still open:")
        items_for_member = [i for i in items_by_member.get(mid, []) if i["amount_open"] > 0 and i["kind"] not in ("credit",)]
        items_for_member.sort(key=item_sort_key)
        for item in items_for_member:
            ll.append(f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}")
        if fee > 0:
            ll.append(f"  {year} reminder_fee {fmt(fee)}")
        ll.append("")
        ll.append(f"Total: {fmt(open_amt + fee)}")
        ll.append("")
        if level == 1: ll.append("Please pay within 30 days.")
        elif level == 2: ll.append("Please pay within 14 days.")
        elif level == 3: ll.append("This is our final notice. Please pay within 10 days.")
        ll.append("")
        ll.append("SC Example, treasurer")
        ll.append("")
        letters[mid] = "\\n".join(ll)
    return reminders, letters


def compute_bookkeeping(open_items, items_by_member, allocations, exp_raw, ob_raw, unmatched_list,
                        config, year, today, return_fee_val, credit_used_list, evt_parts_all, donations_list, cr2_active,
                        events_dict):
    journal = []
    account_balances = defaultdict(lambda: {"debit":0.0,"credit":0.0})
    en = [0]

    def add_entry(date_val, debit, credit, amount, text):
        en[0] += 1
        if amount == 0: return
        journal.append({"entry_id":en[0],"date":date_val,"debit":debit,"credit":credit,
                        "amount":amount,"text":text})
        account_balances[debit]["debit"] += amount
        account_balances[credit]["credit"] += amount

    for row in ob_raw:
        acc, bal = row["account"], float(row["balance"])
        if bal > 0: add_entry(f"{year}-01-01", acc, "9100", bal, "Opening balance")
        elif bal < 0: add_entry(f"{year}-01-01", "9100", acc, abs(bal), "Opening balance")

    # 2: Year fee
    fee_entries = []
    for item in open_items:
        if item["kind"] == "fee" and item["amount_original"] > 0 and item["year"] == year:
            fee_entries.append((item["member_id"], item["amount_original"], item["date"]))
    fee_entries.sort(key=lambda x: (x[2], x[0]))
    for mid, amt, fdate in fee_entries:
        add_entry(fdate, "1100", "3000", amt, f"Fee {year} {mid}")

    # 3: Reminder or return fee
    for item in open_items:
        if item["kind"] in ("reminder_fee","return_fee") and item["amount_original"] > 0:
            kind_label = "Reminder" if item["kind"] == "reminder_fee" else "Return"
            add_entry(item["date"], "1100", "3100", item["amount_original"],
                      f"{kind_label} fee {item['member_id']}")

    # 4: Event fee (member)
    for item in open_items:
        if item["kind"] == "event" and item["amount_original"] > 0 and item["year"] == year:
            add_entry(item["date"], "1100", "3200", item["amount_original"],
                      f"Event {item['member_id']}")

    # 5: Payment entries
    payment_groups = defaultdict(float)
    credit_groups = defaultdict(float)
    for a in allocations:
        if a["item_kind"] == "credit" and a["booking_id"]:
            credit_groups[a["booking_id"]] += a["amount"]
        elif a["booking_id"]:
            payment_groups[a["booking_id"]] += a["amount"]

    for bid, total in sorted(payment_groups.items()):
        add_entry("", "1020", "1100", total, f"Payment {bid}")
    for bid, amt in sorted(credit_groups.items()):
        if amt > 0:
            add_entry("", "1020", "2000", amt, f"Credit {bid}")

    # 7: Credit used
    for cu in credit_used_list:
        add_entry(cu["date"], "2000", "1100", cu["amount"], f"Credit used {cu['member_id']}")

    # 10: Expenses
    for row in exp_raw:
        acc, amt = row["account"], float(row["amount"])
        cr_acc = "1000" if row.get("paid_from","") == "cash" else "1020"
        add_entry(row["date"], acc, cr_acc, amt, f"Receipt {row.get('receipt_id','')} {row.get('text','')}")

    # 11: Guest event fee
    for p in evt_parts_all:
        if p["status"] in ("place", "cancelled_late") and p["guest_name"] and p.get("fee", 0) > 0:
            eid = p["event_id"]
            edate = pd(events_dict.get(eid, {}).get("date", ""))
            if edate and edate <= today:
                add_entry(edate.isoformat() if edate else "", "1000", "3200", p["fee"],
                          f"Event {eid} guest {p['reg_id']}")

    # 8: Unmatched receipts
    for u in unmatched_list:
        if u["reason"] == "no_match":
            add_entry(u["date"], "1020", "2100", float(u["amount"]), f"Unassigned {u['booking_id']}")

    # CR2: Donations
    if cr2_active:
        for d in donations_list:
            add_entry(d["date"], "1020", "3300", d["amount"], f"Donation {d['booking_id']}")

    # Sort journal by category order: 1=Opening, 2=Fee, 3=Reminder/Return fee, 4=Event fee, 5=Payment, 6=Credit, 7=Credit used, 8=Unassigned, 9=Return, 10=Expense, 11=Guest
    opening_entries = [e for e in journal if "Opening balance" in e["text"]]
    opening_entries.sort(key=lambda x: x["text"])

    fee_entries2 = [e for e in journal if e["text"].startswith("Fee ")]
    fee_entries2.sort(key=lambda x: (x["date"], x["text"]))

    rem_ret = [e for e in journal if "Reminder fee" in e["text"] or "Return fee" in e["text"]]
    rem_ret.sort(key=lambda x: (x["date"], x["text"]))

    event_entries = [e for e in journal if e["text"].startswith("Event ") and "guest" not in e["text"]]
    event_entries.sort(key=lambda x: (x["date"], x["text"]))

    payment_entries = [e for e in journal if "Payment " in e["text"]]
    payment_entries.sort(key=lambda x: re.search(r'Payment (\\S+)', x["text"]).group(1) if re.search(r'Payment (\\S+)', x["text"]) else "")

    credit_entries = [e for e in journal if re.match(r'^Credit ', e["text"])]
    credit_entries.sort(key=lambda x: re.search(r'Credit (\\S+)', x["text"]).group(1) if re.search(r'Credit (\\S+)', x["text"]) else "")

    credit_used_entries = [e for e in journal if "Credit used" in e["text"]]
    credit_used_entries.sort(key=lambda x: re.search(r'Credit used (M\\d+)', x["text"]).group(1) if re.search(r'Credit used (M\\d+)', x["text"]) else "")

    expense_entries = [e for e in journal if "Receipt " in e["text"]]
    expense_entries.sort(key=lambda x: (x["date"], x["text"]))

    guest_entries = [e for e in journal if "guest" in e["text"]]
    guest_entries.sort(key=lambda x: (x["date"], x["text"]))

    unassigned_entries = [e for e in journal if "Unassigned " in e["text"]]
    unassigned_entries.sort(key=lambda x: re.search(r'Unassigned (\\S+)', x["text"]).group(1) if re.search(r'Unassigned (\\S+)', x["text"]) else "")

    donation_entries = [e for e in journal if "Donation " in e["text"]]
    donation_entries.sort(key=lambda x: (x["date"], x["text"]))

    return_entries = [e for e in journal if "Return " in e["text"]]
    return_entries.sort(key=lambda x: re.search(r'Return (\\S+)', x["text"]).group(1) if re.search(r'Return (\\S+)', x["text"]) else "")

    journal = (opening_entries + fee_entries2 + rem_ret + event_entries +
               payment_entries + credit_entries + credit_used_entries +
               expense_entries + guest_entries + unassigned_entries + donation_entries + return_entries)

    for i, e in enumerate(journal, 1): e["entry_id"] = i

    income = sum(tb["credit"] - tb["debit"] for acc, tb in account_balances.items()
                 if acc.startswith("3") and not acc.startswith("9"))
    expenses_total = sum(tb["debit"] - tb["credit"] for acc, tb in account_balances.items()
                         if acc.startswith("4"))
    result = income - expenses_total
    closing = {
        "year": year,
        "income": round2(income),
        "expenses": round2(expenses_total),
        "result": round2(result),
        "balances": {
            "1000": round2(account_balances.get("1000", {"debit":0,"credit":0})["debit"] -
                           account_balances.get("1000", {"debit":0,"credit":0})["credit"]),
            "1020": round2(account_balances.get("1020", {"debit":0,"credit":0})["debit"] -
                           account_balances.get("1020", {"debit":0,"credit":0})["credit"]),
            "1100": round2(account_balances.get("1100", {"debit":0,"credit":0})["debit"] -
                           account_balances.get("1100", {"debit":0,"credit":0})["credit"]),
            "2000": round2(account_balances.get("2000", {"debit":0,"credit":0})["debit"] -
                           account_balances.get("2000", {"debit":0,"credit":0})["credit"]),
            "2100": round2(account_balances.get("2100", {"debit":0,"credit":0})["debit"] -
                           account_balances.get("2100", {"debit":0,"credit":0})["credit"])
        }
    }
    return journal, account_balances, closing


def compute_collections(members, mandates_raw, config, year, today, items_by_member, returns_set, collections_prev_raw):
    collection_date = pd(config["collection_date"])
    active_mandates = {}
    for m in mandates_raw:
        if m.get("status") == "active" and pd(m.get("signed","")) and pd(m["signed"]) <= today:
            mid = m["member_id"]
            if mid not in active_mandates or pd(m["signed"]) > pd(active_mandates[mid]["signed"]) or \\
               (pd(m["signed"]) == pd(active_mandates[mid]["signed"]) and m["mandate_id"] > active_mandates[mid]["mandate_id"]):
                active_mandates[mid] = m
    collections = []
    for mid, mand in active_mandates.items():
        m = members.get(mid, {})
        left = pd(m.get("left", ""))
        if left and left < collection_date: continue
        if mid in returns_set: continue
        owed = 0.0
        for item in items_by_member.get(mid, []):
            if item["amount_open"] > 0 and item["kind"] not in ("credit","return_fee"):
                owed += item["amount_open"]
        owed = round2(owed)
        if owed <= 0: continue
        has_prev = False
        for row in collections_prev_raw:
            if row.get("mandate_id") == mand["mandate_id"]:
                has_prev = True; break
        seq = "RCUR" if has_prev else "FRST"
        collections.append({"mandate_id":mand["mandate_id"],"member_id":mid,"sequence":seq,"amount":owed})
    return collections


def generate_pain008(members, mandates_raw, collections, config, year, today, collection_date):
    if not collections: return None
    root = ET.Element("Document")
    ghdr = ET.SubElement(root, "GrpHdr")
    ET.SubElement(ghdr, "MsgId").text = f"DD-{year}-{collection_date.isoformat()}"
    ET.SubElement(ghdr, "CreDtTm").text = f"{today.isoformat()}T00:00:00"
    ET.SubElement(ghdr, "NbOfTxs").text = str(len(collections))
    ctrl_sum = sum(c["amount"] for c in collections)
    ET.SubElement(ghdr, "CtrlSum").text = fmt(ctrl_sum)
    frst = [c for c in collections if c["sequence"] == "FRST"]
    rcur = [c for c in collections if c["sequence"] == "RCUR"]
    creditor = config.get("creditor", {})
    for seq_type, colls in [("FRST", frst), ("RCUR", rcur)]:
        if not colls: continue
        pmt_inf = ET.SubElement(root, "PmtInf")
        ET.SubElement(pmt_inf, "PmtInfId").text = f"DD-{year}-{seq_type}"
        ET.SubElement(pmt_inf, "PmtMtd").text = "DD"
        ET.SubElement(pmt_inf, "BktoNbOfTxs").text = str(len(colls))
        ET.SubElement(pmt_inf, "BktoCtrlSum").text = fmt(sum(c["amount"] for c in colls))
        ET.SubElement(pmt_inf, "PmtInfReqd").text = ""
        ET.SubElement(pmt_inf, "PmtTpInf").text = ""
        ET.SubElement(pmt_inf, "SeqTp").text = seq_type
        ET.SubElement(pmt_inf, "ReqdColltnDt").text = collection_date.isoformat()
        cdtr = ET.SubElement(pmt_inf, "CdtrPty")
        ET.SubElement(cdtr, "Nm").text = creditor.get("name", "")
        cdtr_acct = ET.SubElement(pmt_inf, "CdtrAgt")
        ET.SubElement(cdtr_acct, "FinInstnId")
        cdtr_id = ET.SubElement(cdtr_acct, "ClrSysId")
        ET.SubElement(cdtr_id, "Cd").text = creditor.get("creditor_id", "")
        cdtr_bank_acct = ET.SubElement(pmt_inf, "CdtrAcct")
        ET.SubElement(cdtr_bank_acct, "Id")
        ET.SubElement(cdtr_bank_acct, "IBAN").text = creditor.get("iban", "")
        for c in sorted(colls, key=lambda x: x["member_id"]):
            mid = c["member_id"]
            m = members.get(mid, {})
            mand = None
            for mm in mandates_raw:
                if mm["mandate_id"] == c["mandate_id"]: mand = mm; break
            tx = ET.SubElement(pmt_inf, "DrctDbtTxInf")
            ET.SubElement(tx, "PmtId").text = ""
            e2e = ET.SubElement(tx, "PmtId")
            ET.SubElement(e2e, "EndToEndId").text = f"{mid}-{year}"
            ET.SubElement(tx, "InstdAmt", Ccy="CHF").text = fmt(c["amount"])
            tx_info = ET.SubElement(tx, "DrctDbtTx")
            ET.SubElement(tx_info, "MandtId")
            ET.SubElement(tx_info, "MndtId").text = c["mandate_id"]
            if mand and pd(mand["signed"]):
                ET.SubElement(tx_info, "DtOfSgntr").text = pd(mand["signed"]).isoformat()
            dbtr = ET.SubElement(tx, "DbtrPty")
            ET.SubElement(dbtr, "Nm").text = f"{m.get('first_name','')} {m.get('last_name','')}"
            dbtr_acct = ET.SubElement(tx, "DbtrAgt")
            ET.SubElement(dbtr_acct, "FinInstnId")
            dbtr_bank_acct = ET.SubElement(tx, "DbtrAcct")
            ET.SubElement(dbtr_bank_acct, "Id")
            ET.SubElement(dbtr_bank_acct, "IBAN").text = mand["iban"] if mand else ""
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ", level=0)
    return tree


def compute_events_summary(evt_parts_all, events_dict, members, year, today):
    events_state = {}
    for eid, ed in events_dict.items():
        events_state[eid] = {"capacity":int(ed["capacity"]),"places":0,"waitlist":[]}
    for p in evt_parts_all:
        if p["status"] == "place": events_state[p["event_id"]]["places"] += 1
        elif p["status"] == "waitlist": events_state[p["event_id"]]["waitlist"].append(p)

    inc_mem = defaultdict(float)
    inc_guest = defaultdict(float)
    for p in evt_parts_all:
        if p["status"] in ("place", "cancelled_late"):
            eid = p["event_id"]
            mid = p["member_id"]
            if mid:
                m = members.get(mid, {})
                eff_status = m.get("original_status", m.get("status", "regular"))
                if eff_status != "honorary":
                    edate = pd(events_dict.get(eid, {}).get("date", ""))
                    if edate and edate <= today:
                        fee_member = float(events_dict[eid]["fee_member"])
                        bd = pd(m.get("birth_date", ""))
                        if bd and (edate - bd).days // 365 < 12: fee_member = 0.0
                        if fee_member > 0: inc_mem[eid] += fee_member
            elif p["guest_name"]:
                eid = p["event_id"]
                edate = pd(events_dict.get(eid, {}).get("date", ""))
                if edate and edate <= today:
                    fee_guest = float(events_dict[eid]["fee_guest"])
                    if p.get("guest_birth_date"):
                        gdb = pd(p["guest_birth_date"])
                        if gdb and (edate - gdb).days // 365 < 12: fee_guest = 0.0
                    if fee_guest > 0: inc_guest[eid] += fee_guest

    evt_summary = []
    for eid, ed in events_dict.items():
        es = events_state.get(eid, {"capacity":0,"places":0,"waitlist":[]})
        evt_summary.append([eid,ed["name"],ed["date"],es["capacity"],es["places"],
                           len(es["waitlist"]),fmt(inc_mem.get(eid,0)),fmt(inc_guest.get(eid,0))])
    return evt_summary


def compute_report(members, fees_raw, open_items, evt_parts, trial_bal,
                   items_by_member, year, today, status_changes_map, unassigned_receipts=0.0, donations=0.0):
    active_members = {mid: m for mid, m in members.items()
                      if (pd(m["joined"]) is None or pd(m["joined"]) <= today) and
                         (pd(m["left"]) is None or pd(m["left"]) > today)}
    by_class = defaultdict(int)
    for m in active_members.values():
        c = get_fee_class_on_date(m, today, status_changes_map, {})
        by_class[c] += 1
    joined_year = sum(1 for m in members.values()
                      if m["joined"] and pd(m["joined"]) and pd(m["joined"]).year == year)
    left_year = sum(1 for m in members.values()
                    if m["left"] and pd(m["left"]) and pd(m["left"]).year == year)
    fees_billed = sum(float(f["fee"]) for f in fees_raw if float(f["fee"]) > 0)
    fees_collected = 0.0
    for mid, items in items_by_member.items():
        for item in items:
            if item["kind"] == "fee" and item["year"] == year and item["amount_original"] > 0:
                fees_collected += (item["amount_original"] - item["amount_open"])
    fees_collected = round2(fees_collected)
    open_total, open_prev = 0.0, 0.0
    for item in open_items:
        if item["kind"] not in ("credit","return_fee") and item["amount_open"] > 0:
            if item["year"] == year: open_total += item["amount_open"]
            else: open_prev += item["amount_open"]
    event_income = 0.0
    if "3200" in trial_bal:
        event_income = round2(trial_bal["3200"]["credit"] - trial_bal["3200"]["debit"])

    result = {
        "year": year,
        "members_total": len(active_members),
        "members_by_class": {
            "adult": by_class.get("adult",0), "youth": by_class.get("youth",0),
            "student": by_class.get("student",0), "pensioner": by_class.get("pensioner",0),
            "honorary": by_class.get("honorary",0), "passive": by_class.get("passive",0)
        },
        "joined_in_year": joined_year, "left_in_year": left_year,
        "fees_billed": round2(fees_billed), "fees_collected": fees_collected,
        "open_total": round2(open_total), "open_previous_years": round2(open_prev),
        "event_income": event_income,
        "unassigned_receipts": round2(unassigned_receipts)
    }
    if donations:
        result["donations"] = round2(donations)
    return result


def compute_dupes(members):
    mids = sorted(members.keys())
    name_map = {}
    email_map = defaultdict(list)
    for mid in mids:
        m = members[mid]
        name_map[mid] = norm_name(f"{m['first_name']} {m['last_name']}")
        if m["email"]: email_map[m["email"].lower()].append(mid)
    email_dupes = set()
    for em, ms in email_map.items():
        if len(ms) > 1:
            for i in range(len(ms)):
                for j in range(i+1, len(ms)):
                    email_dupes.add((min(ms[i],ms[j]), max(ms[i],ms[j])))
    bn_map = defaultdict(list)
    for mid in mids:
        if members[mid].get("birth_date"):
            bn_map[(members[mid]["birth_date"], name_map[mid])].append(mid)
    name_dupes = set()
    for key, ms in bn_map.items():
        if len(ms) > 1:
            for i in range(len(ms)):
                for j in range(i+1, len(ms)):
                    name_dupes.add((min(ms[i],ms[j]), max(ms[i],ms[j])))
    result = []
    for a, b in email_dupes: result.append((a, b, "email"))
    for a, b in name_dupes:
        if (a, b) not in email_dupes: result.append((a, b, "name_birth"))
    return sorted(result, key=lambda x: (x[0], x[1]))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python club_admin.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
'''

with open('club_admin.py', 'a') as f:
    f.write(code)
print('Done writing all parts')
