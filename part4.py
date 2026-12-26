def process_bank(bank_files, camt_files, members, items_by_member, config, cur_year, today, return_fee_val, cr2_active,
                 members_by_family_name, active_mandate_members):
    all_lines = []
    seen_bids = {}

    for f in sorted(bank_files):
        if not f.endswith(".csv"): continue
        with open(f) as fh:
            for row in csv.DictReader(fh):
                bid = row["booking_id"]
                if bid not in seen_bids:
                    seen_bids[bid] = {
                        "booking_id": bid, "date": pd(row["date"]),
                        "amount": float(row["amount"]),
                        "sender": row.get("sender", ""),
                        "sender_iban": row.get("sender_iban", ""),
                        "reference": row.get("reference", ""),
                        "rvsl_ind": False
                    }
                    all_lines.append(seen_bids[bid])

    for f in sorted(camt_files):
        try:
            tree = ET.parse(f)
            root = tree.getroot()
        except Exception: continue
        for ns_uri in ["urn:iso:std:iso:20022:tech:xsd:camt.053.001.08", "urn:iso:std:iso:20022:tech:xsd:camt.053.001.04"]:
            ntrys = root.findall(f".//{ns_uri}Ntry")
            if ntrys:
                for ntry in ntrys:
                    asr = ntry.find(f"{ns_uri}AcctSvcrRef")
                    nr2 = ntry.find(f"{ns_uri}NtryRef")
                    bid = (asr.text if asr is not None else "") or (nr2.text if nr2 is not None else "")
                    bd = ntry.find(f"{ns_uri}BookgDt/{ns_uri}Dt")
                    bdate = pd(bd.text) if bd is not None and bd.text else None
                    amt = 0.0
                    ae = ntry.find(f"{ns_uri}Amt")
                    if ae is not None: amt = float(ae.text)
                    cd = ntry.find(f"{ns_uri}CdtDbtInd")
                    if cd is not None and cd.text == "DBIT": amt = -amt
                    txdtls = ntry.find(f"{ns_uri}NtryDtls/{ns_uri}TxDtls")
                    sender, sender_iban, reference, rvsl_ind = "", "", "", False
                    if txdtls is not None:
                        ri = txdtls.find(f"{ns_uri}RmtInf/{ns_uri}Ustrd")
                        if ri is not None: reference = ri.text or ""
                        rvsl = txdtls.find(f"{ns_uri}RvslInd")
                        if rvsl is not None and rvsl.text == "true": rvsl_ind = True
                        rlp = txdtls.find(f"{ns_uri}RltdPties")
                        if rlp is not None:
                            dn = rlp.find(f"{ns_uri}Dbtr/{ns_uri}Nm")
                            if dn is not None: sender = dn.text or ""
                            else:
                                dpn = rlp.find(f"{ns_uri}Dbtr/{ns_uri}Pty/{ns_uri}Nm")
                                if dpn is not None: sender = dpn.text or ""
                            da = rlp.find(f"{ns_uri}DbtrAcct")
                            if da is not None:
                                ib = da.find(f"{ns_uri}Id/{ns_uri}IBAN")
                                if ib is not None: sender_iban = ib.text or ""
                    line = {"booking_id":bid,"date":bdate,"amount":amt,"sender":sender,
                            "sender_iban":sender_iban,"reference":reference,"rvsl_ind":rvsl_ind}
                    if bid not in seen_bids:
                        seen_bids[bid] = line
                        all_lines.append(line)
                    else:
                        seen_bids[bid] = line
                break

    all_lines.sort(key=lambda x: (x["date"] or datetime.min.date(), x["booking_id"]))
    allocs = []
    unmatched = []
    returns_map = {}
    payments_map = {}
    donations_list = []

    for line in all_lines:
        bid, bdate, amount = line["booking_id"], line["date"], line["amount"]
        sender, sender_iban, reference = line["sender"], line["sender_iban"], line["reference"]
        rvsl_ind = line["rvsl_ind"]

        if cr2_active and amount > 0 and not rvsl_ind and is_donation(reference, sender):
            donations_list.append({"booking_id":bid,"date":bdate.isoformat() if bdate else "",
                                  "amount":amount,"sender":sender})
            continue

        if amount < 0 or rvsl_ind:
            if "RETURN" in reference.upper():
                rm = re.search(r"RETURN\s+(\S+)", reference, re.IGNORECASE)
                if rm:
                    rbid = rm.group(1)
                    if rbid in payments_map:
                        rallocs = payments_map[rbid]
                        for mem_id, orig_amt, rule in rallocs:
                            for item in items_by_member[mem_id]:
                                if item["amount_open"] < item["amount_original"]:
                                    diff = min(orig_amt, item["amount_open"])
                                    item["amount_open"] = round2(item["amount_open"] + diff)
                                    orig_amt -= diff
                                    if orig_amt <= 0: break
                        mems_affected = set(m[0] for m in rallocs)
                        if mems_affected:
                            low = min(mems_affected)
                            item = {"member_id":low, "year":bdate.year if bdate else cur_year,
                                    "kind":"return_fee", "date":bdate.isoformat() if bdate else "",
                                    "amount_original":return_fee_val, "amount_open":return_fee_val}
                            items_by_member[low].append(item)
                            items_by_member[low].sort(key=item_sort_key)
                        allocs.append({"booking_id":bid,"date":bdate.isoformat() if bdate else "",
                                      "member_id":"","rule":"R-48","item_year":cur_year,
                                      "item_kind":"credit","amount":amount})
                        returns_map[rbid] = mems_affected
                        del payments_map[rbid]
                        continue
            unmatched.append({"booking_id":bid,"date":bdate.isoformat() if bdate else "",
                             "amount":fmt(amount),"sender":sender,"reference":reference,"reason":"unknown_return"})
            continue

        matched, rule = [], ""
        mids_ref = find_member_by_id_ref(reference, members)
        if len(mids_ref) == 1: matched, rule = mids_ref, "R-40"
        elif len(mids_ref) > 1: matched, rule = mids_ref, "R-45"
        else:
            fm_mids, fm_families = find_family(reference, sender, members, members_by_family_name)
            if fm_mids and rule == "":
                matched, rule = fm_mids, "R-41"
            if not matched and fm_families:
                iban_matches = find_member_by_iban(sender_iban, members)
                if len(iban_matches) == 1:
                    target_family = members[iban_matches[0]].get("family_id", "")
                    if target_family and target_family in fm_families:
                        matched = [mid for mid, m in members.items() if m.get("family_id") == target_family]
                        matched.sort()
                        rule = "R-41"
                    else:
                        matched, rule = iban_matches, "R-42"
                elif len(iban_matches) == 0:
                    name_matches = find_member_by_name(reference, sender, members)
                    if len(name_matches) == 1:
                        target_family = members[name_matches[0]].get("family_id", "")
                        if target_family and target_family in fm_families:
                            matched = [mid for mid, m in members.items() if m.get("family_id") == target_family]
                            matched.sort()
                            rule = "R-41"
                        else:
                            matched, rule = name_matches, "R-43"
                    else:
                        matched, rule = [], ""
                else:
                    matched, rule = iban_matches, "R-42"
            elif not matched:
                im = find_member_by_iban(sender_iban, members)
                if len(im) == 1: matched, rule = im, "R-42"
                else:
                    nm = find_member_by_name(reference, sender, members)
                    if len(nm) == 1: matched, rule = nm, "R-43"
                    else: matched, rule = [], ""

        if matched:
            if rule == "R-41": matched.sort()
            remaining = amount
            member_allocs = []
            if len(matched) == 1:
                mem_id = matched[0]
                allocs, member_allocs, remaining = apply_allocations_to_member(
                    mem_id, remaining, items_by_member, bid, rule, allocs, payments_map)
                if remaining > 0:
                    allocs.append({"booking_id":bid,"date":bdate.isoformat() if bdate else "",
                                  "member_id":mem_id,"rule":rule,
                                  "item_year":cur_year,"item_kind":"credit","amount":remaining})
                    item = {"member_id":mem_id,"year":cur_year,"kind":"credit",
                           "date":bdate.isoformat() if bdate else "",
                           "amount_original":remaining,"amount_open":remaining}
                    items_by_member[mem_id].append(item)
                    items_by_member[mem_id].sort(key=item_sort_key)
                    member_allocs.append((mem_id, remaining, rule))
            else:
                for mem_id in matched:
                    if remaining <= 0: break
                    allocs, ma, remaining = apply_allocations_to_member(
                        mem_id, remaining, items_by_member, bid, rule, allocs, payments_map)
                    member_allocs.extend(ma)
                if remaining > 0 and matched:
                    lowest = min(matched)
                    allocs.append({"booking_id":bid,"date":bdate.isoformat() if bdate else "",
                                  "member_id":lowest,"rule":rule,"item_year":cur_year,
                                  "item_kind":"credit","amount":remaining})
                    item = {"member_id":lowest,"year":cur_year,"kind":"credit",
                           "date":bdate.isoformat() if bdate else "",
                           "amount_original":remaining,"amount_open":remaining}
                    items_by_member[lowest].append(item)
                    items_by_member[lowest].sort(key=item_sort_key)
                    member_allocs.append((lowest, remaining, rule))
            payments_map[bid] = member_allocs
        else:
            unmatched.append({"booking_id":bid,"date":bdate.isoformat() if bdate else "",
                             "amount":fmt(amount),"sender":sender,"reference":reference,"reason":"no_match"})
    return unmatched, allocs, returns_map, payments_map, donations_list
