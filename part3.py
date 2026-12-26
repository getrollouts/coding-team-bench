
    # STEP 5: Apply credits from credits_prev (R-47, before bank lines)
    allocs = []
    credit_used_list = []

    for cp in credit_prev_raw:
        mid = cp.get("member_id", "")
        amt = float(cp.get("amount", 0))
        if not mid or amt <= 0: continue
        credit_amt = amt
        for other in items_by_member[mid]:
            if credit_amt <= 0: break
            if other["kind"] != "credit" and other["amount_open"] > 0:
                alloc = min(credit_amt, other["amount_open"])
                other["amount_open"] = round2(other["amount_open"] - alloc)
                credit_amt = round2(credit_amt - alloc)
                credit_used_list.append({"member_id":mid,"amount":alloc,"date":f"{year}-01-01"})
                allocs.append({"booking_id":"","date":f"{year}-01-01","member_id":mid,"rule":"R-47",
                              "item_year":other["year"],"item_kind":other["kind"],"amount":alloc})
        if credit_amt > 0:
            item = {"member_id":mid,"year":year,"kind":"credit","date":f"{year}-01-01",
                    "amount_original":credit_amt,"amount_open":credit_amt}
            open_items.append(item)
            items_by_member[mid].append(item)

    # STEP 6: Process bank lines (R-40 to R-48)
    unmatched, bank_allocs, returns_map, payments_map, donations_list = process_bank(
        bank_files, camt_files, members, items_by_member, config, year, today, return_fee_val, cr2_active,
        members_by_family_name, active_mandate_members)
    allocs.extend(bank_allocs)

    # STEP 7: Apply remaining credits (R-47, after bank lines)
    for mid in sorted(items_by_member.keys()):
        credit_items = [i for i in items_by_member[mid] if i["kind"] == "credit" and i["amount_open"] > 0]
        for ci in credit_items:
            credit_amt = ci["amount_open"]
            for other in items_by_member[mid]:
                if credit_amt <= 0: break
                if other["kind"] != "credit" and other["amount_open"] > 0:
                    alloc = min(credit_amt, other["amount_open"])
                    other["amount_open"] = round2(other["amount_open"] - alloc)
                    credit_amt = round2(credit_amt - alloc)
                    credit_used_list.append({"member_id":mid,"amount":alloc,"date":today.isoformat()})
            ci["amount_open"] = round2(credit_amt)

    for item in open_items:
        mid = item["member_id"]
        items_by_member[mid].sort(key=item_sort_key)

    returns_set = set()
    for rbid, mems in returns_map.items():
        returns_set.update(mems)

    reminders, letters = compute_reminders(members, items_by_member, rem_prev, rem_blk,
                                           config, year, today, status_changes_map, active_mandate_members)

    journal, trial_bal, closing = compute_bookkeeping(
        open_items, items_by_member, allocs, exp_raw, ob_raw, unmatched,
        config, year, today, return_fee_val, credit_used_list, evt_parts_all, donations_list, cr2_active,
        events_dict)

    collections = compute_collections(members, mandates_raw, config, year, today, items_by_member, returns_set, collections_prev_raw)

    unassigned = round2(trial_bal.get("2100", {"debit":0,"credit":0}).get("credit", 0) - trial_bal.get("2100", {"debit":0,"credit":0}).get("debit", 0))
    donations_total = round2(trial_bal.get("3300", {"debit":0,"credit":0}).get("credit", 0) - trial_bal.get("3300", {"debit":0,"credit":0}).get("debit", 0))
    report = compute_report(members, fees_result, open_items, evt_parts_all, trial_bal,
                           items_by_member, year, today, status_changes_map, unassigned, donations_total)

    privacy_log = []
    privacy_dir = os.path.join(output_dir, "privacy")
    os.makedirs(privacy_dir, exist_ok=True)
    letters_dir = os.path.join(output_dir, "letters")
    os.makedirs(letters_dir, exist_ok=True)

    sorted_privacy = sorted(privacy_raw, key=lambda x: (pd(x["date"]) or datetime.max.date(), x["request_id"]))
    for pr in sorted_privacy:
        req_id, req_date, mid, req_type = pr["request_id"], pr["date"], pr["member_id"], pr["type"]
        req_date_pd = pd(req_date)
        if mid not in members:
            privacy_log.append([req_id, req_date, mid, req_type, "unknown_member"])
            continue
        if req_type == "access":
            m = members[mid]
            priv_data = {
                "member": {k: str(v) for k, v in m.items()},
                "changes": [], "fees": [], "allocations": [],
                "open_items": [], "reminders": [], "events": []
            }
            for al in audit_lines:
                if al["member_id"] == mid:
                    priv_data["changes"].append({k: str(v) for k, v in al.items()})
            for f in fees_result:
                if f["member_id"] == mid:
                    priv_data["fees"].append({k: str(v) for k, v in f.items()})
            for a in allocs:
                if a["member_id"] == mid:
                    priv_data["allocations"].append({k: str(v) for k, v in a.items()})
            for oi in open_items:
                if oi["member_id"] == mid and oi["amount_open"] > 0:
                    priv_data["open_items"].append({k: str(v) for k, v in oi.items()})
            for r in reminders:
                if r["member_id"] == mid:
                    priv_data["reminders"].append({k: str(v) for k, v in r.items()})
            for ep in evt_parts_all:
                if ep["member_id"] == mid:
                    priv_data["events"].append({k: str(v) for k, v in ep.items()})
            write_json(os.path.join(privacy_dir, f"{mid}.json"), priv_data)
            privacy_log.append([req_id, req_date, mid, req_type, "done"])
        elif req_type == "delete":
            m = members[mid]
            left = pd(m.get("left", ""))
            if left and left <= req_date_pd:
                has_open = any(i["amount_open"] > 0 and i["kind"] not in ("credit","return_fee")
                              for i in items_by_member.get(mid, []))
                has_credit = any(i["kind"] == "credit" and i["amount_open"] > 0
                                for i in items_by_member.get(mid, []))
                if not has_open and not has_credit:
                    members[mid] = anonymize_member(m, is_deleted=True)
                    audit_lines.append({"date":req_date,"change_id":req_id,"member_id":mid,
                                       "field":"*","old_value":"","new_value":"deleted"})
                    privacy_log.append([req_id, req_date, mid, req_type, "done"])
                else:
                    privacy_log.append([req_id, req_date, mid, req_type, "refused_open_items"])
            else:
                privacy_log.append([req_id, req_date, mid, req_type, "refused_member_active"])

    existing_letters = set(os.listdir(letters_dir)) if os.path.exists(letters_dir) else set()
    for f in existing_letters - set(letters.keys()):
        os.remove(os.path.join(letters_dir, f))

    write_csv(os.path.join(output_dir, "fees.csv"),
              [[f["member_id"],f["year"],f["class_h1"],f["class_h2"],
                fmt(f["fee_h1"]),fmt(f["fee_h2"]),fmt(f["discount"]),
                fmt(f["family_reduction"]),fmt(f["fee"])] for f in fees_result],
              ["member_id","year","class_h1","class_h2","fee_h1","fee_h2","discount","family_reduction","fee"])

    combined_allocs = {}
    for a in allocs:
        key = (a["booking_id"], a["member_id"], a["item_year"], a["item_kind"])
        if key not in combined_allocs:
            combined_allocs[key] = dict(a)
        else:
            combined_allocs[key]["amount"] = round2(combined_allocs[key]["amount"] + a["amount"])
    alloc_rows = []
    for a in combined_allocs.values():
        alloc_rows.append([a["booking_id"],a["date"],a["member_id"],a["rule"],
                          str(a["item_year"]),a["item_kind"],fmt(a["amount"])])
    alloc_rows.sort(key=lambda x: (x[1] or "", x[0] or "", x[2] or "", x[3] or "", x[4] or "", iks(x[5])))
    write_csv(os.path.join(output_dir, "allocations.csv"), alloc_rows,
              ["booking_id","date","member_id","rule","item_year","item_kind","amount"])

    credits_out = defaultdict(float)
    for mid, items in items_by_member.items():
        for i in items:
            if i["kind"] == "credit": credits_out[mid] += i["amount_open"]
    credits_out_list = [[mid, fmt(round2(amt))] for mid, amt in sorted(credits_out.items()) if amt > 0]
    write_csv(os.path.join(output_dir, "credits.csv"), credits_out_list,
              ["member_id","amount"])

    owed_out = defaultdict(float)
    for mid, items in items_by_member.items():
        for i in items:
            if i["amount_open"] > 0 and i["kind"] not in ("credit","return_fee"):
                owed_out[mid] += i["amount_open"]
    owed_out_list = [[mid, fmt(round2(amt))] for mid, amt in sorted(owed_out.items()) if amt > 0]
    write_csv(os.path.join(output_dir, "owed.csv"), owed_out_list,
              ["member_id","amount"])

    open_rows = []
    for item in open_items:
        if item["amount_open"] > 0:
            open_rows.append([item["member_id"],item["year"],item["kind"],item["date"],
                            fmt(item["amount_original"]),fmt(item["amount_open"])])
    open_rows.sort(key=lambda x: (x[0],x[1],iks(x[2]),x[3]))
    write_csv(os.path.join(output_dir, "open_items.csv"), open_rows,
              ["member_id","year","kind","date","amount_original","amount_open"])

    write_csv(os.path.join(output_dir, "reminders.csv"),
              [[r["member_id"],r["year"],r["level"],fmt(r["open_amount"]),fmt(r["fee"])] for r in reminders],
              ["member_id","year","level","open_amount","fee"])

    for mid, content_l in letters.items():
        with open(os.path.join(letters_dir, f"{mid}.txt"), "w", encoding="utf-8") as f: f.write(content_l)

    write_csv(os.path.join(output_dir, "journal.csv"),
              [[e["entry_id"],e["date"],e["debit"],e["credit"],fmt(e["amount"]),e["text"]] for e in journal],
              ["entry_id","date","debit","credit","amount","text"])

    trial_rows = []
    for acc, tb in sorted(trial_bal.items()):
        trial_rows.append([acc,fmt(tb["debit"]),fmt(tb["credit"]),fmt(tb["debit"]-tb["credit"])])
    write_csv(os.path.join(output_dir, "trial_balance.csv"), trial_rows,
              ["account","debit","credit","balance"])

    write_json(os.path.join(output_dir, "closing.json"), closing)

    if collection_date and collections:
        pain_tree = generate_pain008(members, mandates_raw, collections, config, year, today, collection_date)
        if pain_tree:
            ET.indent(pain_tree, space="  ", level=0)
            pain_tree.write(os.path.join(output_dir, "pain008.xml"), encoding="utf-8", xml_declaration=True)

    write_csv(os.path.join(output_dir, "collections.csv"),
              [[c["mandate_id"],c["member_id"],c["sequence"],fmt(c["amount"])] for c in collections],
              ["mandate_id","member_id","sequence","amount"])

    write_csv(os.path.join(output_dir, "event_participants.csv"),
              [[p["event_id"],p["reg_id"],p["member_id"],p["guest_name"],
                p["status"],fmt(p["fee"])] for p in evt_parts_all],
              ["event_id","reg_id","member_id","guest_name","status","fee"])

    write_csv(os.path.join(output_dir, "events_summary.csv"),
              compute_events_summary(evt_parts_all, events_dict, members, year, today),
              ["event_id","name","date","capacity","places_taken","waitlist","income_members","income_guests"])

    write_json(os.path.join(output_dir, "report.json"), report)

    dupes = compute_dupes(members)
    write_csv(os.path.join(output_dir, "duplicates.csv"),
              [[d[0],d[1],d[2]] for d in dupes],
              ["member_id_a","member_id_b","reason"])

    write_csv(os.path.join(output_dir, "audit.csv"),
              [[a["date"],a["change_id"],a["member_id"],a["field"],a["old_value"],a["new_value"]] for a in audit_lines],
              ["date","change_id","member_id","field","old_value","new_value"])

    write_csv(os.path.join(output_dir, "rejected_changes.csv"),
              [[r["change_id"],r["member_id"],r["field"],r["reason"]] for r in rejected],
              ["change_id","member_id","field","reason"])

    write_csv(os.path.join(output_dir, "unmatched.csv"),
              [[u["booking_id"],u["date"],u["amount"],u["sender"],u["reference"],u["reason"]] for u in unmatched],
              ["booking_id","date","amount","sender","reference","reason"])

    members_rows = []
    for mid in sorted(members.keys()):
        m = members[mid]
        is_deleted = (m.get("first_name") == "deleted")
        if is_deleted: m = anonymize_member(m, is_deleted=True)
        members_rows.append([mid, m["first_name"], m["last_name"], m.get("birth_date",""),
                            m.get("street",""), m.get("zip",""), m.get("city",""),
                            m.get("email",""), m.get("iban",""), m.get("family_id",""),
                            m["status"], m.get("joined",""), m.get("left","")])
    write_csv(os.path.join(output_dir, "members_current.csv"), members_rows,
              ["member_id","first_name","last_name","birth_date","street","zip","city",
               "email","iban","family_id","status","joined","left"])

    write_csv(os.path.join(output_dir, "privacy_log.csv"), privacy_log,
              ["request_id","date","member_id","type","result"])

    if cr2_active:
        write_csv(os.path.join(output_dir, "donations.csv"),
                  [[d["booking_id"],d["date"],fmt(d["amount"]),d["sender"]] for d in donations_list],
                  ["booking_id","date","amount","sender"])
