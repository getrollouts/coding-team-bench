"""Club administration - medium version (sections 1-6 and 8)"""
import sys, os, csv, json, re, glob, unicodedata
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
import xml.etree.ElementTree as ET

def round2(val):
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def fmt(val):
    return f"{float(val):.2f}"

def normalize_text(text):
    if not text: return ""
    s = text.lower()
    s = s.replace("\u00e4", "ae").replace("\u00f6", "oe").replace("\u00fc", "ue").replace("\u00df", "ss")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def levenshtein(s1, s2):
    if len(s1) < len(s2): return levenshtein(s2, s1)
    if len(s2) == 0: return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            curr_row.append(min(prev_row[j + 1] + 1, curr_row[j] + 1, prev_row[j] + (c1 != c2)))
        prev_row = curr_row
    return prev_row[-1]

def parse_date(s):
    if not s or not s.strip(): return None
    try: return date.fromisoformat(s.strip())
    except: return None

def read_csv_file(path):
    if not os.path.exists(path): return []
    with open(path, "r", encoding="utf-8") as f: return list(csv.DictReader(f))

def write_csv_file(path, rows, fieldnames):
    d = os.path.dirname(path)
    if d: os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def process(input_dir, output_dir):
    config = json.load(open(os.path.join(input_dir, "config.json")))
    year = config["year"]
    today = parse_date(config["today"])
    due_date = parse_date(config["due_date"])
    collection_date = parse_date(config["collection_date"])
    fees_config = config["fees"]
    family_cap = config["family_cap"]
    return_fee = config["return_fee"]
    reminder_fees_cfg = {int(k): v for k, v in config["reminder_fees"].items()}

    members_rows = read_csv_file(os.path.join(input_dir, "members.csv"))
    members = {}
    for row in members_rows:
        members[row["member_id"]] = dict(row)

    original_statuses = {mid: m.get("status", "") for mid, m in members.items()}

    changes_rows = read_csv_file(os.path.join(input_dir, "member_changes.csv"))
    open_items_prev_rows = read_csv_file(os.path.join(input_dir, "open_items_prev.csv"))
    credits_prev_rows = read_csv_file(os.path.join(input_dir, "credits_prev.csv"))
    bank_csv_files = sorted(glob.glob(os.path.join(input_dir, "bank_*.csv")))
    camt_files = sorted(glob.glob(os.path.join(input_dir, "camt_*.xml")))
    reminder_blocks_rows = read_csv_file(os.path.join(input_dir, "reminder_blocks.csv"))
    reminder_blocks = {row["member_id"] for row in reminder_blocks_rows}
    reminders_prev_rows = read_csv_file(os.path.join(input_dir, "reminders_prev.csv"))

    valid_fields = {"first_name", "last_name", "birth_date", "street", "zip", "city",
                    "email", "iban", "family_id", "status", "joined", "left"}
    changes_sorted = sorted(changes_rows, key=lambda r: (r.get("date", ""), r.get("change_id", "")))
    audit_entries = []
    rejected_changes = []

    for ch in changes_sorted:
        change_id = ch["change_id"]
        ch_date = parse_date(ch["date"])
        member_id = ch["member_id"]
        field = ch["field"]
        new_value = ch.get("new_value", "")
        if ch_date is None or ch_date > today:
            continue
        if member_id not in members:
            rejected_changes.append({"change_id": change_id, "member_id": member_id,
                                     "field": field, "reason": "unknown_member"})
            continue
        if field not in valid_fields:
            rejected_changes.append({"change_id": change_id, "member_id": member_id,
                                     "field": field, "reason": "unknown_field"})
            continue
        old_value = members[member_id].get(field, "")
        members[member_id][field] = new_value
        audit_entries.append({
            "date": ch["date"], "change_id": change_id, "member_id": member_id,
            "field": field, "old_value": old_value, "new_value": new_value
        })

    members_current_rows = []
    for mid in sorted(members.keys()):
        m = members[mid]
        members_current_rows.append({
            "member_id": m["member_id"], "first_name": m.get("first_name", ""),
            "last_name": m.get("last_name", ""), "birth_date": m.get("birth_date", ""),
            "street": m.get("street", ""), "zip": m.get("zip", ""),
            "city": m.get("city", ""), "email": m.get("email", ""),
            "iban": m.get("iban", ""), "family_id": m.get("family_id", ""),
            "status": m.get("status", ""), "joined": m.get("joined", ""),
            "left": m.get("left", "")
        })

    # R-12: Duplicates
    member_list = list(members.values())
    duplicates = []
    email_groups = defaultdict(list)
    for m in member_list:
        email = m.get("email", "").strip()
        if email:
            email_groups[email.lower()].append(m)
    email_dup_set = set()
    for email, group in email_groups.items():
        if len(group) > 1:
            ids = sorted([m["member_id"] for m in group])
            for i in range(len(ids)):
                for j in range(i+1, len(ids)):
                    duplicates.append({"member_id_a": ids[i], "member_id_b": ids[j], "reason": "email"})
                    email_dup_set.add((ids[i], ids[j]))
    name_birth_groups = defaultdict(list)
    for m in member_list:
        bd = m.get("birth_date", "").strip()
        fn = m.get("first_name", "").strip()
        ln = m.get("last_name", "").strip()
        if bd and fn and ln:
            norm_name = normalize_text(f"{fn} {ln}")
            name_birth_groups[(bd, norm_name)].append(m)
    for key, group in name_birth_groups.items():
        if len(group) > 1:
            ids = sorted([m["member_id"] for m in group])
            for i in range(len(ids)):
                for j in range(i+1, len(ids)):
                    if (ids[i], ids[j]) not in email_dup_set:
                        duplicates.append({"member_id_a": ids[i], "member_id_b": ids[j], "reason": "name_birth"})
    birth_groups = defaultdict(list)
    for m in member_list:
        bd = m.get("birth_date", "").strip()
        if bd:
            birth_groups[bd].append(m)
    for bd, group in birth_groups.items():
        if len(group) <= 1: continue
        for i in range(len(group)):
            for j in range(i+1, len(group)):
                m1, m2 = group[i], group[j]
                fn1, ln1 = m1.get("first_name", ""), m1.get("last_name", "")
                fn2, ln2 = m2.get("first_name", ""), m2.get("last_name", "")
                norm1 = normalize_text(f"{fn1} {ln1}")
                norm2 = normalize_text(f"{fn2} {ln2}")
                if norm1 == norm2: continue
                dist = levenshtein(norm1, norm2)
                if dist <= 2:
                    id1, id2 = m1["member_id"], m2["member_id"]
                    if id1 > id2: id1, id2 = id2, id1
                    if (id1, id2) not in email_dup_set:
                        already = any(d["member_id_a"] == id1 and d["member_id_b"] == id2 for d in duplicates)
                        if not already:
                            duplicates.append({"member_id_a": id1, "member_id_b": id2, "reason": "name_birth"})
    seen = set()
    unique_dups = []
    for d in sorted(duplicates, key=lambda x: (x["member_id_a"], x["member_id_b"])):
        key = (d["member_id_a"], d["member_id_b"])
        if key not in seen:
            seen.add(key)
            unique_dups.append(d)
    duplicates = unique_dups

    # Build status history
    member_status_changes = {}
    for ch in changes_sorted:
        ch_date = parse_date(ch["date"])
        if ch_date is None or ch_date > today: continue
        if ch["field"] == "status" and ch["member_id"] in members:
            if ch["member_id"] not in member_status_changes:
                member_status_changes[ch["member_id"]] = []
            member_status_changes[ch["member_id"]].append((ch_date, ch["new_value"]))

    def get_status_on_date(member_id, on_date):
        if member_id not in members: return ""
        base_status = original_statuses.get(member_id, members[member_id].get("status", ""))
        if member_id not in member_status_changes: return base_status
        latest = base_status
        for ch_date, new_val in sorted(member_status_changes[member_id]):
            if ch_date <= on_date: latest = new_val
            else: break
        return latest

    def age_on(birth_date, on_date):
        if not birth_date or not on_date: return 0
        age = on_date.year - birth_date.year
        if (on_date.month, on_date.day) < (birth_date.month, birth_date.day): age -= 1
        return age

    def get_fee_class_for_date(m, on_date):
        status = get_status_on_date(m["member_id"], on_date)
        joined = parse_date(m.get("joined", ""))
        left = parse_date(m.get("left", ""))
        if joined and on_date < joined: return None
        if left and on_date > left: return None
        birth = parse_date(m.get("birth_date", ""))
        age = age_on(birth, on_date) if birth else 0
        if status == "honorary": return "honorary"
        if age < 18: return "youth"
        if status == "student": return "student"
        if status == "pensioner" or age >= 65: return "pensioner"
        return "adult"

    def is_member_on_date(m, on_date):
        joined = parse_date(m.get("joined", ""))
        left = parse_date(m.get("left", ""))
        if joined and on_date < joined: return False
        if left and on_date > left: return False
        return True

    # R-21: Compute fees
    member_fees = {}
    for m in members.values():
        mid = m["member_id"]
        h1_class = ""; h2_class = ""; h1_fee = 0.0; h2_fee = 0.0
        h1_first = None
        joined = parse_date(m.get("joined", ""))
        if joined and date(year, 1, 1) <= joined <= date(year, 6, 30): h1_first = joined
        elif is_member_on_date(m, date(year, 1, 1)): h1_first = date(year, 1, 1)
        if h1_first:
            h1_class = get_fee_class_for_date(m, h1_first)
            if h1_class and h1_class in fees_config: h1_fee = round2(fees_config[h1_class] / 2)
        h2_first = None
        if joined and date(year, 7, 1) <= joined <= date(year, 12, 31): h2_first = joined
        elif is_member_on_date(m, date(year, 7, 1)): h2_first = date(year, 7, 1)
        if h2_first:
            h2_class = get_fee_class_for_date(m, h2_first)
            if h2_class and h2_class in fees_config: h2_fee = round2(fees_config[h2_class] / 2)
        total_fee = round2(h1_fee + h2_fee)
        discount = 0.0
        discount_rows = read_csv_file(os.path.join(input_dir, "discounts.csv"))
        for dr in discount_rows:
            if dr["member_id"] == mid and dr["year"] == str(year):
                discount = round2(total_fee * float(dr["percent"]) / 100)
                break
        member_fees[mid] = {"h1_class": h1_class, "h2_class": h2_class,
            "h1_fee": h1_fee, "h2_fee": h2_fee, "total_fee": total_fee,
            "discount": discount, "family_reduction": 0.0}

    # R-23: Family cap
    family_groups = defaultdict(list)
    for m in members.values():
        fid = m.get("family_id", "").strip()
        if fid: family_groups[fid].append(m["member_id"])
    for fid, member_ids in family_groups.items():
        total = sum(member_fees[mid]["total_fee"] for mid in member_ids)
        if total > family_cap:
            sorted_members = sorted(member_ids,
                key=lambda mid: (parse_date(members[mid].get("birth_date", "")) or date.max, mid),
                reverse=True)
            remaining_reduction = round2(total - family_cap)
            for mid in sorted_members:
                if remaining_reduction <= 0: break
                m2 = members[mid]
                status = m2.get("status", "")
                if status == "honorary": continue
                max_reduction = member_fees[mid]["total_fee"]
                actual_reduction = min(remaining_reduction, max_reduction)
                member_fees[mid]["family_reduction"] = round2(member_fees[mid]["family_reduction"] + actual_reduction)
                remaining_reduction = round2(remaining_reduction - actual_reduction)

    fees_rows = []
    for m in members.values():
        mid = m["member_id"]; mf = member_fees[mid]
        h1_owed = mf["h1_class"] != "" or mf["h1_fee"] > 0
        h2_owed = mf["h2_class"] != "" or mf["h2_fee"] > 0
        status = m.get("status", "")
        if status == "honorary": h1_owed = True; h2_owed = True
        if not h1_owed and not h2_owed and status != "honorary": continue
        fee = round2(mf["h1_fee"] + mf["h2_fee"] - mf["discount"] - mf["family_reduction"])
        fees_rows.append({"member_id": mid, "year": str(year),
            "class_h1": mf["h1_class"] if h1_owed else "",
            "class_h2": mf["h2_class"] if h2_owed else "",
            "fee_h1": fmt(mf["h1_fee"]) if h1_owed else "0.00",
            "fee_h2": fmt(mf["h2_fee"]) if h2_owed else "0.00",
            "discount": fmt(mf["discount"]),
            "family_reduction": fmt(mf["family_reduction"]),
            "fee": fmt(fee)})
    fees_rows.sort(key=lambda r: r["member_id"])

    # R-30: Open items
    open_items = []
    for row in open_items_prev_rows:
        open_items.append({
            "member_id": row["member_id"], "year": int(row["year"]),
            "kind": row["kind"], "date": row["year"] + "-01-01",
            "amount_original": float(row["amount"]),
            "amount_open": float(row["amount"])
        })
    for m in members.values():
        mid = m["member_id"]; mf = member_fees[mid]
        fee = round2(mf["h1_fee"] + mf["h2_fee"] - mf["discount"] - mf["family_reduction"])
        if fee > 0:
            joined = parse_date(m.get("joined", ""))
            item_date = max(joined, date(year, 1, 1)) if joined else date(year, 1, 1)
            open_items.append({"member_id": mid, "year": year, "kind": "fee",
                "date": item_date.isoformat(), "amount_original": fee, "amount_open": fee})

    def item_sort_key(item):
        kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}
        return (item["member_id"], item["year"], kind_order.get(item["kind"], 99), item["date"])
    open_items.sort(key=item_sort_key)

    # R-47: Use credits from credits_prev.csv BEFORE bank lines (date 01-01 of year)
    member_credits = {}
    for row in credits_prev_rows:
        member_credits[row["member_id"]] = float(row["amount"])

    credit_allocations = []
    for mid in sorted(member_credits.keys()):
        credit_amt = member_credits[mid]
        if credit_amt <= 0: continue
        member_items = [item for item in open_items if item["member_id"] == mid and item["amount_open"] > 0]
        for item in member_items:
            if credit_amt <= 0.005: break
            use = min(credit_amt, item["amount_open"])
            item["amount_open"] = round2(item["amount_open"] - use)
            credit_amt = round2(credit_amt - use)
            credit_allocations.append({"booking_id": "", "date": date(year, 1, 1).isoformat(),
                "member_id": mid, "rule": "R-47",
                "item_year": str(item["year"]), "item_kind": item["kind"], "amount": fmt(use)})
    allocations = credit_allocations

    # STEP 6: Process bank lines
    bank_lines = []
    seen_booking_ids = set()
    for bank_file in bank_csv_files:
        rows = read_csv_file(bank_file)
        for row in rows:
            bid = row["booking_id"]
            if bid not in seen_booking_ids:
                seen_booking_ids.add(bid)
                bank_lines.append({"booking_id": bid, "date": row["date"],
                    "amount": float(row["amount"]), "sender": row.get("sender", ""),
                    "sender_iban": row.get("sender_iban", ""), "reference": row.get("reference", "")})

    if camt_files:
        for camt_file in camt_files:
            tree = ET.parse(camt_file)
            root = tree.getroot()
            ns_camt = {"camt": "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"}
            ns_camt04 = {"camt04": "urn:iso:std:iso:20022:tech:xsd:camt.053.001.04"}
            for ntry in root.findall(".//camt:Ntry", ns_camt) or root.findall(".//camt04:Ntry", ns_camt04):
                asr = ntry.find(".//camt:AcctSvcrRef", ns_camt) or ntry.find(".//camt04:AcctSvcrRef", ns_camt04)
                nr = ntry.find(".//camt:NtryRef", ns_camt) or ntry.find(".//camt04:NtryRef", ns_camt04)
                bid = (asr.text if asr is not None else "") or (nr.text if nr is not None else "")
                bd = ntry.find(".//camt:BookgDt/Dt", ns_camt) or ntry.find(".//camt04:BookgDt/Dt", ns_camt04)
                bdate = bd.text if bd is not None else ""
                ae = ntry.find(".//camt:Amt", ns_camt) or ntry.find(".//camt04:Amt", ns_camt04)
                amt = float(ae.text or "0")
                cd = ntry.find(".//camt:CdtDbtInd", ns_camt) or ntry.find(".//camt04:CdtDbtInd", ns_camt04)
                if cd is not None and cd.text == "DBIT": amt = -amt
                tx = ntry.find(".//camt:NtryDtls/TxDtls", ns_camt) or ntry.find(".//camt04:NtryDtls/TxDtls", ns_camt04)
                sender = ""; sender_iban = ""; reference = ""; is_return = False
                if tx is not None:
                    dbtr = tx.find(".//camt:RltdPties/Dbtr/Nm", ns_camt) or tx.find(".//camt04:RltdPties/Dbtr/Nm", ns_camt04) or tx.find(".//camt:RltdPties/Dbtr/Pty/Nm", ns_camt) or tx.find(".//camt04:RltdPties/Dbtr/Pty/Nm", ns_camt04)
                    if dbtr is not None: sender = dbtr.text or ""
                    da = tx.find(".//camt:RltdPties/DbtrAcct/Id/IBAN", ns_camt) or tx.find(".//camt04:RltdPties/DbtrAcct/Id/IBAN", ns_camt04)
                    if da is not None: sender_iban = da.text or ""
                    refs = []
                    for ref in tx.findall(".//camt:RmtInf/Ustrd", ns_camt) or tx.findall(".//camt04:RmtInf/Ustrd", ns_camt04):
                        refs.append(ref.text or "")
                    reference = " ".join(refs)
                    rvsl = ntry.find(".//camt:RvslInd", ns_camt) or ntry.find(".//camt04:RvslInd", ns_camt04)
                    if rvsl is not None and rvsl.text == "true": is_return = True
                if bid not in seen_booking_ids:
                    seen_booking_ids.add(bid)
                    bank_lines.append({"booking_id": bid, "date": bdate, "amount": amt,
                        "sender": sender, "sender_iban": sender_iban, "reference": reference, "is_return": is_return})

    bank_lines.sort(key=lambda x: (x["date"], x["booking_id"]))

    # Build lookup structures
    member_by_iban = {}
    member_by_norm_name = {}
    for m in members.values():
        iban = m.get("iban", "").strip()
        if iban: member_by_iban[iban] = m["member_id"]
        norm_name = normalize_text(f"{m.get('first_name', '')} {m.get('last_name', '')}")
        if norm_name: member_by_norm_name[norm_name] = m["member_id"]

    family_by_last_name = defaultdict(list)
    for m in members.values():
        fid = m.get("family_id", "").strip()
        ln = m.get("last_name", "").strip()
        if fid and ln: family_by_last_name[normalize_text(ln)].append(m)

    unmatched = []

    def pay_open_items(bid, date_str, mid, rule, remaining):
        member_items = [item for item in open_items if item["member_id"] == mid]
        for item in member_items:
            if remaining <= 0: break
            if item["amount_open"] <= 0: continue
            pay = min(remaining, item["amount_open"])
            item["amount_open"] = round2(item["amount_open"] - pay)
            remaining = round2(remaining - pay)
            allocations.append({"booking_id": bid, "date": date_str, "member_id": mid,
                "rule": rule, "item_year": str(item["year"]), "item_kind": item["kind"], "amount": fmt(pay)})
        return remaining

    returned_bookings = set()

    for bl in bank_lines:
        bid = bl["booking_id"]; amount = bl["amount"]
        ref = bl.get("reference", ""); sender = bl.get("sender", "")
        sender_iban = bl.get("sender_iban", ""); is_return = bl.get("is_return", False)

        # Handle returns (R-48)
        if is_return or amount < 0:
            return_match = re.search(r'RETURN\s+([A-Za-z]+\d+)', ref, re.IGNORECASE)
            if return_match:
                returned_bid = return_match.group(1)
                if returned_bid in seen_booking_ids and returned_bid not in returned_bookings:
                    returned_bookings.add(returned_bid)
                    to_undo = [a for a in allocations if a["booking_id"] == returned_bid]
                    for alloc in to_undo:
                        mid_u = alloc["member_id"]
                        item_kind = alloc["item_kind"]
                        item_year = int(alloc["item_year"])
                        alloc_amount = float(alloc["amount"])
                        for item in open_items:
                            if item["member_id"] == mid_u and item["year"] == item_year and item["kind"] == item_kind:
                                item["amount_open"] = round2(item["amount_open"] + alloc_amount)
                                break
                        allocations.remove(alloc)
                        if item_kind == "credit":
                            member_credits[mid_u] = member_credits.get(mid_u, 0) - alloc_amount
                            if member_credits[mid_u] <= 0.005:
                                member_credits.pop(mid_u, None)
                    # Find lowest member_id among returned members
                    members_in_return = sorted(set(a["member_id"] for a in to_undo))
                    lowest_mid = members_in_return[0] if members_in_return else mid_u
                    ret_year = int(bl["date"])[:4]
                    open_items.append({"member_id": lowest_mid, "year": ret_year,
                        "kind": "return_fee", "date": bl["date"],
                        "amount_original": return_fee, "amount_open": return_fee})
                    unmatched.append({"booking_id": bid, "date": bl["date"], "amount": fmt(abs(amount)),
                        "sender": sender, "reference": ref, "reason": "return"})
                else:
                    unmatched.append({"booking_id": bid, "date": bl["date"], "amount": fmt(abs(amount)),
                        "sender": sender, "reference": ref, "reason": "unknown_return"})
            else:
                unmatched.append({"booking_id": bid, "date": bl["date"], "amount": fmt(abs(amount)),
                    "sender": sender, "reference": ref, "reason": "return"})
            continue

        # For positive amounts, try matching rules R-40 to R-44
        matched = False

        # R-40: Member number in reference
        member_ids_in_ref = re.findall(r'(?<![a-zA-Z0-9])[mM][\s\-]?\d{4}(?![a-zA-Z0-9])', ref)
        parsed_member_ids = set()
        for mid_str in member_ids_in_ref:
            clean = re.sub(r"[^0-9]", "", mid_str)
            full_id = "M" + clean
            if full_id in members: parsed_member_ids.add(full_id)

        if len(parsed_member_ids) >= 1:
            if len(parsed_member_ids) == 1:
                mid = list(parsed_member_ids)[0]
                remaining = pay_open_items(bid, bl["date"], mid, "R-40", amount)
                if remaining > 0.005:
                    member_credits[mid] = member_credits.get(mid, 0) + round2(remaining)
                    allocations.append({"booking_id": bid, "date": bl["date"], "member_id": mid,
                        "rule": "R-40", "item_year": str(year), "item_kind": "credit", "amount": fmt(remaining)})
                matched = True
            else:
                # R-45: Multiple member IDs
                first_occurrence = {}
                for i in range(len(ref)):
                    for mid_str in member_ids_in_ref:
                        pat = re.sub(r"[^0-9]", "", mid_str)
                        full_id = "M" + pat
                        if full_id in parsed_member_ids and full_id not in first_occurrence:
                            if ref[i:].lower().count(mid_str.lower()) > 0:
                                first_occurrence[full_id] = i
                                break
                sorted_ids = sorted(parsed_member_ids, key=lambda x: first_occurrence.get(x, 999999))
                remaining = amount
                last_mid = None
                for mid in sorted_ids:
                    remaining = pay_open_items(bid, bl["date"], mid, "R-45", remaining)
                    if remaining <= 0.005:
                        break
                    last_mid = mid
                if remaining > 0.005 and last_mid:
                    member_credits[last_mid] = member_credits.get(last_mid, 0) + round2(remaining)
                    allocations.append({"booking_id": bid, "date": bl["date"], "member_id": last_mid,
                        "rule": "R-45", "item_year": str(year), "item_kind": "credit", "amount": fmt(remaining)})
                matched = True

        if not matched:
            # R-41: Family matching
            norm_ref = normalize_text(ref)
            norm_sender = normalize_text(sender)
            matched_family = None
            matched_family_id = None

            for text_to_check in [norm_ref, norm_sender]:
                for kw in ["familie", "family", "fam"]:
                    idx = text_to_check.find(kw)
                    if idx == -1: continue
                    after = text_to_check[idx + len(kw):].strip()
                    words = after.split()
                    if words:
                        last_name_norm = words[0].lower()
                        candidates = family_by_last_name.get(last_name_norm, [])
                        if len(candidates) == 1:
                            matched_family = candidates[0]["member_id"]
                            matched_family_id = candidates[0].get("family_id", "").strip()
                            break
                        elif len(candidates) > 1:
                            if sender_iban:
                                for c in candidates:
                                    if c.get("iban", "").strip() == sender_iban:
                                        matched_family = c["member_id"]
                                        matched_family_id = c.get("family_id", "").strip()
                                        break
                            if matched_family is None:
                                for c in candidates:
                                    norm_c = normalize_text(f"{c.get('first_name', '')} {c.get('last_name', '')}")
                                    if norm_c == norm_sender:
                                        matched_family = c["member_id"]
                                        matched_family_id = c.get("family_id", "").strip()
                                        break
                                if matched_family is None:
                                    matched_family = "ambiguous"
                            break
                    if matched_family and matched_family != "ambiguous": break
                if matched_family and matched_family != "ambiguous": break

            if matched_family and matched_family != "ambiguous" and matched_family_id:
                family_members = [m for m in members.values() if m.get("family_id", "").strip() == matched_family_id]
                family_ids = sorted([m["member_id"] for m in family_members])
                remaining = amount
                for mid in family_ids:
                    remaining = pay_open_items(bid, bl["date"], mid, "R-41", remaining)
                if remaining > 0.005 and family_ids:
                    member_credits[family_ids[0]] = member_credits.get(family_ids[0], 0) + round2(remaining)
                    allocations.append({"booking_id": bid, "date": bl["date"],
                        "member_id": family_ids[0], "rule": "R-41",
                        "item_year": str(year), "item_kind": "credit", "amount": fmt(remaining)})
                matched = True

        if not matched:
            # R-42: IBAN matching
            if sender_iban and sender_iban in member_by_iban:
                mid = member_by_iban[sender_iban]
                remaining = pay_open_items(bid, bl["date"], mid, "R-42", amount)
                if remaining > 0.005:
                    member_credits[mid] = member_credits.get(mid, 0) + round2(remaining)
                    allocations.append({"booking_id": bid, "date": bl["date"],
                        "member_id": mid, "rule": "R-42",
                        "item_year": str(year), "item_kind": "credit", "amount": fmt(remaining)})
                matched = True

        if not matched:
            # R-43: Name matching - Levenshtein distance <= 2
            norm_ref = normalize_text(ref)
            norm_sender = normalize_text(sender)
            matched_name = None
            best_dist_overall = 999
            best_mids = []
            best_is_exact = False

            for text_to_check in [norm_ref, norm_sender]:
                words = text_to_check.split()
                for norm_cand, mid_candidate in member_by_norm_name.items():
                    norm_cand_words = norm_cand.split()
                    best_dist = 999
                    # Check if full name matches exactly
                    full_match = " ".join(norm_cand_words) in " ".join(words)
                    for seq_len in range(1, min(len(words), len(norm_cand_words)) + 1):
                        for start in range(len(words) - seq_len + 1):
                            seq = " ".join(words[start:start+seq_len])
                            cand_seq = " ".join(norm_cand_words[:seq_len])
                            if len(seq) != len(cand_seq):
                                continue
                            dist = levenshtein(seq, cand_seq)
                            if dist < best_dist:
                                best_dist = dist
                    if best_dist <= 2:
                        # Prefer full exact match over partial
                        if best_dist < best_dist_overall:
                            best_dist_overall = best_dist
                            best_mids = [mid_candidate]
                            best_is_exact = (best_dist == 0 and full_match)
                        elif best_dist == best_dist_overall:
                            if full_match and not best_is_exact:
                                best_mids = [mid_candidate]
                                best_is_exact = True
                            elif best_dist == 0 and full_match:
                                best_mids.append(mid_candidate)

            # If there are exact full matches (dist=0), prefer those
            if best_dist_overall == 0 and best_mids:
                matched_name = best_mids[0]
            elif best_dist_overall <= 2 and best_mids:
                matched_name = best_mids[0]

            if matched_name:
                mid = matched_name
                remaining = pay_open_items(bid, bl["date"], mid, "R-43", amount)
                if remaining > 0.005:
                    member_credits[mid] = member_credits.get(mid, 0) + round2(remaining)
                    allocations.append({"booking_id": bid, "date": bl["date"],
                        "member_id": mid, "rule": "R-43",
                        "item_year": str(year), "item_kind": "credit", "amount": fmt(remaining)})
                matched = True

        if not matched:
            # R-44: Unmatched
            unmatched.append({"booking_id": bid, "date": bl["date"], "amount": fmt(amount),
                "sender": sender, "reference": ref, "reason": "no_match"})

    # R-47: Use credits AFTER all bank lines (date = today)
    for mid in sorted(member_credits.keys()):
        credit_amt = member_credits[mid]
        if credit_amt <= 0: continue
        member_items = [item for item in open_items if item["member_id"] == mid and item["amount_open"] > 0]
        for item in member_items:
            if credit_amt <= 0.005: break
            use = min(credit_amt, item["amount_open"])
            item["amount_open"] = round2(item["amount_open"] - use)
            credit_amt = round2(credit_amt - use)
            allocations.append({"booking_id": "", "date": today.isoformat(),
                "member_id": mid, "rule": "R-47",
                "item_year": str(item["year"]), "item_kind": item["kind"], "amount": fmt(use)})

    # R-60 to R-63: Reminders
    reminders = []
    prev_reminder_levels = defaultdict(int)
    for row in reminders_prev_rows:
        if int(row["year"]) == year:
            prev_reminder_levels[row["member_id"]] = max(prev_reminder_levels.get(row["member_id"], 0), int(row["level"]))

    for m in members.values():
        mid = m["member_id"]
        if mid not in member_fees: continue
        mf = member_fees[mid]
        fee_total = round2(mf["h1_fee"] + mf["h2_fee"] - mf["discount"] - mf["family_reduction"])
        if fee_total <= 0: continue

        fee_items = [item for item in open_items if item["member_id"] == mid and item["kind"] == "fee" and item["year"] == year]
        if not fee_items: continue

        total_open = sum(item["amount_open"] for item in fee_items)
        if total_open <= 0: continue

        if mid in reminder_blocks: continue

        all_open = sum(item["amount_open"] for item in open_items if item["member_id"] == mid and item["amount_open"] > 0)
        if all_open < 5.00: continue

        joined = parse_date(m.get("joined", ""))
        if joined and joined > due_date:
            overdue_days = (today - (joined + timedelta(days=30))).days
        else:
            overdue_days = (today - due_date).days
        if overdue_days <= 0: continue
        if overdue_days > 74: level = 3
        elif overdue_days > 44: level = 2
        elif overdue_days > 14: level = 1
        else: level = 0
        if level == 0: continue
        prev_level = prev_reminder_levels.get(mid, 0)
        max_level = prev_level + 1
        level = min(level, max_level)
        if level <= prev_level: continue
        fee_amount = reminder_fees_cfg.get(level, 0)
        if fee_amount > 0:
            open_items.append({"member_id": mid, "year": year, "kind": "reminder_fee",
                "date": today.isoformat(), "amount_original": fee_amount, "amount_open": fee_amount})
        reminders.append({"member_id": mid, "year": year, "level": level,
            "open_amount": total_open, "fee": fee_amount})
    reminders.sort(key=lambda r: r["member_id"])

    # Write outputs
    write_csv_file(os.path.join(output_dir, "members_current.csv"), members_current_rows,
        ["member_id", "first_name", "last_name", "birth_date", "street", "zip", "city",
         "email", "iban", "family_id", "status", "joined", "left"])
    write_csv_file(os.path.join(output_dir, "duplicates.csv"), duplicates,
        ["member_id_a", "member_id_b", "reason"])
    write_csv_file(os.path.join(output_dir, "rejected_changes.csv"), rejected_changes,
        ["change_id", "member_id", "field", "reason"])
    write_csv_file(os.path.join(output_dir, "audit.csv"), audit_entries,
        ["date", "change_id", "member_id", "field", "old_value", "new_value"])
    write_csv_file(os.path.join(output_dir, "fees.csv"), fees_rows,
        ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2", "discount", "family_reduction", "fee"])
    write_csv_file(os.path.join(output_dir, "allocations.csv"), allocations,
        ["booking_id", "date", "member_id", "rule", "item_year", "item_kind", "amount"])
    write_csv_file(os.path.join(output_dir, "unmatched.csv"), unmatched,
        ["booking_id", "date", "amount", "sender", "reference", "reason"])

    credits_output = []
    for mid in sorted(member_credits.keys()):
        if member_credits[mid] > 0:
            credits_output.append({"member_id": mid, "amount": fmt(member_credits[mid])})
    write_csv_file(os.path.join(output_dir, "credits.csv"), credits_output,
        ["member_id", "amount"])

    owed_output = []
    for m in members.values():
        mid = m["member_id"]
        total_open = sum(item["amount_open"] for item in open_items if item["member_id"] == mid and item["amount_open"] > 0)
        if total_open > 0:
            owed_output.append({"member_id": mid, "amount": fmt(total_open)})
    owed_output.sort(key=lambda r: r["member_id"])
    write_csv_file(os.path.join(output_dir, "owed.csv"), owed_output,
        ["member_id", "amount"])

    open_items_output = []
    for item in open_items:
        if item["amount_open"] > 0:
            open_items_output.append({"member_id": item["member_id"],
                "year": item["year"], "kind": item["kind"], "date": item["date"],
                "amount_original": fmt(item["amount_original"]),
                "amount_open": fmt(item["amount_open"])})
    open_items_output.sort(key=item_sort_key)
    write_csv_file(os.path.join(output_dir, "open_items.csv"), open_items_output,
        ["member_id", "year", "kind", "date", "amount_original", "amount_open"])

    rem_output = []
    for rem in reminders:
        rem_output.append({"member_id": rem["member_id"], "year": str(rem["year"]),
            "level": str(rem["level"]), "open_amount": fmt(rem["open_amount"]),
            "fee": fmt(rem["fee"])})
    write_csv_file(os.path.join(output_dir, "reminders.csv"), rem_output,
        ["member_id", "year", "level", "open_amount", "fee"])

    # F-41: letters
    letters_dir = os.path.join(output_dir, "letters")
    os.makedirs(letters_dir, exist_ok=True)
    for f in os.listdir(letters_dir):
        os.remove(os.path.join(letters_dir, f))
    for rem in reminders:
        mid = rem["member_id"]; m = members[mid]
        level = rem["level"]; fee = rem["fee"]; open_amount = rem["open_amount"]
        member_items = [item for item in open_items if item["member_id"] == mid and item["amount_open"] > 0]
        member_items.sort(key=item_sort_key)
        items_text = ""
        for item in member_items:
            items_text += "  " + str(item["year"]) + " " + item["kind"] + " " + fmt(item["amount_open"]) + "\n"
        if fee > 0:
            items_text += "  " + str(year) + " reminder_fee " + fmt(fee) + "\n"
        total = round2(open_amount + fee)
        if level == 1: deadline_text = "Please pay within 30 days."
        elif level == 2: deadline_text = "Please pay within 14 days."
        else: deadline_text = "This is our final notice. Please pay within 10 days."
        letter_lines = [
            f"{m.get('first_name', '')} {m.get('last_name', '')}",
            m.get('street', ''),
            f"{m.get('zip', '')} {m.get('city', '')}",
            '',
            f"Reminder {level} for the membership fee {year}",
            '',
            f"Dear {m.get('first_name', '')} {m.get('last_name', '')},",
            '',
            'according to our records the following amounts are still open:',
            items_text,
            f"Total: {fmt(total)}",
            '',
            deadline_text,
            '',
            'SC Example, treasurer',
            ''
        ]
        with open(os.path.join(letters_dir, f"{mid}.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(letter_lines))

    print("Processing complete.")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python club.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(1)
    process(sys.argv[1], sys.argv[2])

# Fix the R-43 matching logic
