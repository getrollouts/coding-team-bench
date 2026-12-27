#!/usr/bin/env python3
"""Club administration program - full version - fixed."""
import csv, json, os, sys, re, math, unicodedata, glob as globmod
from collections import defaultdict, OrderedDict
from datetime import datetime, timedelta, date
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
import xml.etree.ElementTree as ET

def round2(val):
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def fmt(val):
    return f"{float(val):.2f}"

def normalize_name(name):
    if not name:
        return ""
    s = name.lower()
    s = s.replace("\u00e4", "ae").replace("\u00f6", "oe").replace("\u00fc", "ue").replace("\u00df", "ss")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def levenshtein(s1, s2):
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            curr_row.append(min(prev_row[j + 1] + 1, curr_row[j] + 1, prev_row[j] + (c1 != c2)))
        prev_row = curr_row
    return prev_row[-1]

def parse_date(s):
    if not s or not s.strip():
        return None
    try:
        return datetime.strptime(s.strip(), "%Y-%m-%d").date()
    except Exception:
        return None

def parse_datetime(s):
    if not s or not s.strip():
        return None
    try:
        return datetime.strptime(s.strip(), "%Y-%m-%dT%H:%M:%S")
    except Exception:
        return None

def read_csv_file(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def read_json_file(path):
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def write_csv_file(path, rows, fieldnames):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in fieldnames})

def write_json_file(path, data):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")

def write_text_file(path, content):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

def get_age(birth_date, on_date):
    if not birth_date:
        return 999
    age = on_date.year - birth_date.year
    if (on_date.month, on_date.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age

def get_fee_class(status, member_for_birth, on_date, fees_config):
    """Determine fee class for a member on a given date."""
    bd = parse_date(member_for_birth.get("birth_date", ""))
    age = get_age(bd, on_date) if bd else 999
    if status == "honorary":
        return "honorary"
    if status == "passive":
        return "passive"
    if age < 18:
        return "youth"
    if status == "student":
        return "student"
    if status == "pensioner" or age >= 65:
        return "pensioner"
    return "adult"

def get_eff_status(member, changes, on_date):
    """Get effective status for a member on a given date."""
    status = member.get("_orig_status", "regular")
    for ch in changes:
        if ch["field"] == "status":
            cd = parse_date(ch.get("date", ""))
            if cd and cd <= on_date:
                status = ch.get("new_value", status)
    return status

def get_field_at(member, changes, field, on_date):
    val = member.get("_orig_" + field, member.get(field, ""))
    for ch in changes:
        if ch["field"] == field:
            cd = parse_date(ch.get("date", ""))
            if cd and cd <= on_date:
                val = ch.get("new_value", val)
    return val

def sort_items(items):
    """Sort open items per R-30."""
    ko = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3, "credit": 99}
    return sorted(items, key=lambda i: (int(i["year"]), ko.get(i["kind"], 50), i.get("date", ""), i.get("event_id", "")))

def alloc_payment(remaining, line, mid, rule_label, open_items, all_allocations, year):
    items_sorted = sort_items(open_items.get(mid, []))
    for item in items_sorted:
        if remaining <= 0:
            break
        if item["amount_open"] <= 0:
            continue
        pay = min(remaining, item["amount_open"])
        item["amount_open"] = round2(item["amount_open"] - pay)
        remaining = round2(remaining - pay)
        all_allocations.append({
            "booking_id": line["booking_id"], "date": line["date"],
            "member_id": mid, "rule": rule_label,
            "item_year": str(item["year"]),
            "item_kind": item["kind"], "amount": fmt(pay)
        })
    return remaining

def alloc_r45(line, member_ids, open_items, all_allocations, year):
    remaining = float(line["amount"])
    # Allocate in the order members first appear in the reference
    for mid in member_ids:
        if remaining <= 0:
            break
        for item in sort_items(open_items.get(mid, [])):
            if remaining <= 0:
                break
            if item["amount_open"] <= 0:
                continue
            pay = min(remaining, item["amount_open"])
            item["amount_open"] = round2(item["amount_open"] - pay)
            remaining = round2(remaining - pay)
            all_allocations.append({
                "booking_id": line["booking_id"], "date": line["date"],
                "member_id": mid, "rule": "R-45",
                "item_year": str(item["year"]),
                "item_kind": item["kind"], "amount": fmt(pay)
            })
    if remaining > 0:
        # Rest goes to the last member in the reference order
        all_allocations.append({
            "booking_id": line["booking_id"], "date": line["date"],
            "member_id": member_ids[-1], "rule": "R-45",
            "item_year": str(year),
            "item_kind": "credit", "amount": fmt(remaining)
        })

def r43_match(line, members, changes_by_member, payment_date, allow_family=False):
    """R-43: Name matching. Returns member_id if exactly one member matches.
    R-43 is the fallback rule: it applies to ALL members (including those with family_id)
    when R-40, R-41, R-42 all fail."""
    reference = line["reference"]
    sender = line["sender"]
    ref_norm = normalize_name(reference)
    ref_words = ref_norm.split() if ref_norm else []
    sender_norm = normalize_name(sender)
    sender_words = sender_norm.split() if sender_norm else []
    
    best_per_member = {}  # mid -> (dist, len)
    
    for mid, member in members.items():
        first_norm = normalize_name(member.get("first_name", ""))
        last_norm = normalize_name(member.get("last_name", ""))
        if len(first_norm) == 0 or len(last_norm) == 0:
            continue
        full_norm = first_norm + " " + last_norm
        lnfn_norm = last_norm + " " + first_norm
        
        # Check reference match
        ref_best_dist = 999
        if ref_words:
            for text_words in [ref_words]:
                n_words = len(full_norm.split())
                if n_words <= len(text_words):
                    for i in range(len(text_words) - n_words + 1):
                        ref_seq = " ".join(text_words[i:i+n_words])
                        if ref_seq:
                            dist1 = levenshtein(ref_seq, full_norm)
                            dist2 = levenshtein(ref_seq, lnfn_norm)
                            dist = min(dist1, dist2)
                            if dist < ref_best_dist:
                                ref_best_dist = dist
        
        # Check sender match
        sender_best_dist = 999
        if sender_words:
            for text_words in [sender_words]:
                n_words = len(full_norm.split())
                if n_words <= len(text_words):
                    for i in range(len(text_words) - n_words + 1):
                        ref_seq = " ".join(text_words[i:i+n_words])
                        if ref_seq:
                            dist1 = levenshtein(ref_seq, full_norm)
                            dist2 = levenshtein(ref_seq, lnfn_norm)
                            dist = min(dist1, dist2)
                            if dist < sender_best_dist:
                                sender_best_dist = dist
        
        # Combine reference and sender matches
        best_dist = 999
        if ref_best_dist <= 2:
            best_dist = ref_best_dist
        elif sender_best_dist <= 2:
            best_dist = sender_best_dist
        
        if best_dist <= 2:
            if mid in best_per_member:
                old_dist, old_len = best_per_member[mid]
                if best_dist < old_dist or (best_dist == old_dist and len(full_norm) > old_len):
                    best_per_member[mid] = (best_dist, len(full_norm))
            else:
                best_per_member[mid] = (best_dist, len(full_norm))
    
    if not best_per_member:
        return None
    
    # R-43: Exactly one member with distance <= 2
    # Count ALL members with distance <= 2
    candidates = [(mid, dist, mlen) for mid, (dist, mlen) in best_per_member.items() if dist <= 2]
    
    if len(candidates) == 1:
        return candidates[0][0]
    return None

def match_payment(line, members, open_items, changes_by_member, payment_date, year, amount):
    reference = line["reference"]
    sender = line["sender"]
    sender_iban = line["sender_iban"].replace(" ", "").upper()

    # R-40: Member number in reference
    member_ids_in_ref = re.findall(r"(?<![A-Za-z0-9])M[\s-]?([0-9]{4})(?![A-Za-z0-9])", reference, re.IGNORECASE)
    found_mids = []
    seen = set()
    for num in member_ids_in_ref:
        full = f"M{num.zfill(4)}"
        if full in members and full not in seen:
            found_mids.append(full)
            seen.add(full)
    if len(found_mids) == 1:
        return (found_mids[0], "R-40")
    if len(found_mids) > 1:
        return ("R-45", found_mids)

    # R-41: Family
    family_keywords = ["familie", "family", "fam"]
    for kw in family_keywords:
        pattern = re.compile(r"\b" + kw + r"\s+(\w+)", re.IGNORECASE)
        for text in [reference, sender]:
            m = pattern.search(text)
            if m:
                last_name = m.group(1)
                last_norm = normalize_name(last_name)
                family_groups = defaultdict(list)
                for mid, member in members.items():
                    fid = member.get("family_id", "")
                    if fid:
                        mlast = get_field_at(member, changes_by_member.get(mid, []), "last_name", payment_date) if payment_date else member.get("last_name", "")
                        if mlast and normalize_name(mlast) == last_norm:
                            family_groups[fid].append(mid)
                if len(family_groups) == 1:
                    return (sorted(family_groups[list(family_groups.keys())[0]]), "R-41")
                if len(family_groups) > 1:
                    # Try R-43 disambiguation
                    r43_result = r43_match(line, members, changes_by_member, payment_date, allow_family=True)
                    if r43_result:
                        fid = members[r43_result].get("family_id", "")
                        if fid and fid in family_groups:
                            return (sorted(family_groups[fid]), "R-41")
                    # Check IBAN match within family members
                    for fid, mids in family_groups.items():
                        for mid in mids:
                            member_iban = members[mid].get("iban", "").replace(" ", "").upper()
                            if member_iban and member_iban == sender_iban:
                                return (sorted(family_groups[fid]), "R-41")
                    # Exact amount match
                    candidates = []
                    for fid, mids in family_groups.items():
                        total = 0.0
                        for mid in mids:
                            if mid in open_items:
                                for item in open_items[mid]:
                                    if float(item["amount_open"]) > 0:
                                        total += float(item["amount_open"])
                        candidates.append((fid, mids, total))
                    exact_matches = [(fid, mids, total) for fid, mids, total in candidates if abs(total - amount) < 0.01]
                    if len(exact_matches) == 1:
                        return (sorted(exact_matches[0][1]), "R-41")

    # R-42: IBAN
    for mid, member in members.items():
        member_iban = member.get("iban", "").replace(" ", "").upper()
        if member_iban and member_iban == sender_iban:
            return (mid, "R-42")

    # R-43: Name
    r43_result = r43_match(line, members, changes_by_member, payment_date, allow_family=False)
    if r43_result:
        return (r43_result, "R-43")

    return None

def parse_camt_files(camt_files):
    camt_lines = []
    for cf in camt_files:
        try:
            tree = ET.parse(cf)
            root = tree.getroot()
            tag = root.tag
            if "camt.053.001.08" in tag:
                ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"
            elif "camt.053.001.04" in tag:
                ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.04"
            else:
                continue
            prefix = "{" + ns + "}"
            for ntry in root.iter():
                if ntry.tag.endswith("}Ntry"):
                    booking_id = ""
                    amount = 0.0
                    booking_date = ""
                    sender = ""
                    sender_iban = ""
                    reference = ""
                    is_return = False
                    for child in ntry:
                        if "AcctSvcrRef" in child.tag and child.text:
                            booking_id = child.text.strip()
                            break
                    if not booking_id:
                        for child in ntry:
                            if "NtryRef" in child.tag and child.text:
                                booking_id = child.text.strip()
                                break
                    for child in ntry:
                        if "Amt" in child.tag and child.text:
                            amount = float(child.text)
                            if child.get("CdtDbtInd") == "DBIT":
                                amount = -amount
                            break
                    for child in ntry:
                        if "BookgDt" in child.tag:
                            for sub in child:
                                if "Dt" in sub.tag and sub.get("Date"):
                                    booking_date = sub.get("Date")
                                    break
                            if booking_date:
                                break
                    txdtls = None
                    for child in ntry:
                        if "NtryDtls" in child.tag:
                            for sub in child:
                                if "TxDtls" in sub.tag:
                                    txdtls = sub
                                    break
                            if txdtls:
                                break
                    if txdtls:
                        for rlated in txdtls:
                            if "RltdPties" in rlated.tag:
                                for dbtr in rlated:
                                    if "Dbtr" in dbtr.tag:
                                        nm = dbtr.find(".//" + prefix + "Nm")
                                        if nm is not None and nm.text:
                                            sender = nm.text.strip()
                                            break
                                if sender:
                                    break
                        for rlated in txdtls:
                            if "RltdPties" in rlated.tag:
                                for acct in rlated:
                                    if "DbtrAcct" in acct.tag:
                                        for id_elem in acct:
                                            if "Id" in id_elem.tag:
                                                for ib in id_elem:
                                                    if "IBAN" in ib.tag and ib.text:
                                                        sender_iban = ib.text.strip()
                                                        break
                                if sender_iban:
                                    break
                        for rmtinf in txdtls:
                            if "RmtInf" in rmtinf.tag:
                                for ustd in rmtinf:
                                    if "Ustrd" in ustd.tag and ustd.text:
                                        reference += (" " if reference else "") + ustd.text.strip()
                        for rvsl_elem in txdtls:
                            if "RvslInd" in rvsl_elem.tag and rvsl_elem.text and rvsl_elem.text.lower() == "true":
                                is_return = True
                    camt_lines.append({
                        "booking_id": booking_id, "date": booking_date,
                        "amount": amount, "sender": sender,
                        "sender_iban": sender_iban, "reference": reference,
                        "_camt": True, "_rvsl": is_return
                    })
        except Exception as e:
            print(f"Error parsing CAMT {cf}: {e}", file=sys.stderr)
    return camt_lines

def generate_pain008(collections, config, members, mandates_raw):
    total = sum(float(c["amount"]) for c in collections)
    lines = []
    lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    lines.append('<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08">')
    lines.append('  <CstmrPmtInitn>')
    lines.append('    <GrpHdr>')
    lines.append(f'      <MsgId>DD-{config["year"]}-{config["collection_date"]}</MsgId>')
    lines.append(f'      <CreDtTm>{config["today"]}T00:00:00</CreDtTm>')
    lines.append(f'      <NbOfTxs>{len(collections)}</NbOfTxs>')
    lines.append(f'      <CtrlSum>{fmt(total)}</CtrlSum>')
    lines.append('    </GrpHdr>')
    frst = [c for c in collections if c["sequence"] == "FRST"]
    rcurl = [c for c in collections if c["sequence"] == "RCUR"]
    for seq_group, seq_name in [(frst, "FRST"), (rcurl, "RCUR")]:
        if not seq_group:
            continue
        group_total = sum(float(c["amount"]) for c in seq_group)
        lines.append('    <PmtInf>')
        lines.append('      <PmtInfId>PMTINF</PmtInfId>')
        lines.append('      <PmtMtd>DD</PmtMtd>')
        lines.append('      <BtchBookg>true</BtchBookg>')
        lines.append(f'      <NbOfTxs>{len(seq_group)}</NbOfTxs>')
        lines.append(f'      <CtrlSum>{fmt(group_total)}</CtrlSum>')
        lines.append('      <PmtInfAttributes>')
        lines.append('        <SvcLevel><Cd>SEPA</Cd></SvcLevel>')
        lines.append('        <CatPurp><Cd>CASH</Cd></CatPurp>')
        lines.append('      </PmtInfAttributes>')
        lines.append(f'      <SeqTp>{seq_name}</SeqTp>')
        lines.append(f'      <ReqdColltnDt>{config["collection_date"]}</ReqdColltnDt>')
        lines.append('      <Cdtr>')
        lines.append(f'        <Nm>{config["creditor"]["name"]}</Nm>')
        lines.append('      </Cdtr>')
        lines.append('      <CdtrAcct>')
        lines.append('        <Id>')
        lines.append(f'          <IBAN>{config["creditor"]["iban"]}</IBAN>')
        lines.append('        </Id>')
        lines.append('      </CdtrAcct>')
        lines.append('      <CdtrAgt>')
        lines.append('        <FinInstnId><BIC>COBADEFFXXX</BIC></FinInstnId>')
        lines.append('      </CdtrAgt>')
        lines.append('      <CdtrSchmeId>')
        lines.append('        <Id><PrvtId><Id>')
        lines.append('          <SchmeNm><Prtry>SEPA</Prtry></SchmeNm>')
        lines.append(f'          <Id>{config["creditor"]["creditor_id"]}</Id>')
        lines.append('        </Id></PrvtId></Id>')
        lines.append('      </CdtrSchmeId>')
        for c in seq_group:
            mid = c["member_id"]
            mand = c["mandate_id"]
            amt = c["amount"]
            mand_info = None
            for m in mandates_raw:
                if m["mandate_id"] == mand and m["member_id"] == mid:
                    mand_info = m
                    break
            sign_date = mand_info["signed"] if mand_info else ""
            lines.append('        <DrctDbtTxInf>')
            lines.append('          <PmtId>')
            lines.append(f'            <EndToEndId>{mid}-{config["year"]}</EndToEndId>')
            lines.append('          </PmtId>')
            lines.append(f'          <InstdAmt Ccy="CHF">{amt}</InstdAmt>')
            lines.append('          <DrctDbtTx>')
            lines.append('            <MndtRltdInf>')
            lines.append(f'              <MndtId>{mand}</MndtId>')
            lines.append(f'              <DtOfSgntr>{sign_date}</DtOfSgntr>')
            lines.append('            </MndtRltdInf>')
            lines.append('          </DrctDbtTx>')
            lines.append('          <Dbtr>')
            lines.append(f'            <Nm>{members[mid].get("first_name", "")} {members[mid].get("last_name", "")}</Nm>')
            lines.append('          </Dbtr>')
            lines.append('          <DbtrAcct>')
            lines.append('            <Id>')
            lines.append(f'              <IBAN>{mand_info.get("iban", "")}</IBAN>')
            lines.append('            </Id>')
            lines.append('          </DbtrAcct>')
            lines.append('          <DbtrAgt>')
            lines.append('            <FinInstnId><BIC>COBADEFFXXX</BIC></FinInstnId>')
            lines.append('          </DbtrAgt>')
            lines.append('        </DrctDbtTxInf>')
        lines.append('    </PmtInf>')
    lines.append('  </CstmrPmtInitn>')
    lines.append('</Document>')
    return "\n".join(lines) + "\n"

def main():
    input_dir = os.environ.get("INPUT_DIR", ".")
    output_dir = os.environ.get("OUTPUT_DIR", ".")
    os.makedirs(output_dir, exist_ok=True)

    config = read_json_file(os.path.join(input_dir, "config.json"))
    if not config:
        print("Missing config.json", file=sys.stderr)
        sys.exit(2)

    year = config["year"]
    today = parse_date(config["today"])
    fees_config = config["fees"]
    family_cap = config["family_cap"]
    due_date = parse_date(config["due_date"])
    collection_date = parse_date(config["collection_date"])
    creditor = config["creditor"]
    return_fee = config.get("return_fee", 5)
    reminder_fees = config.get("reminder_fees", {"1": 0, "2": 10, "3": 20})

    members_raw = read_csv_file(os.path.join(input_dir, "members.csv"))
    members = {}
    for m in members_raw:
        mid = m["member_id"]
        members[mid] = dict(m)
        for col in ["first_name", "last_name", "birth_date", "street", "zip", "city", "email", "iban", "family_id", "status", "joined", "left"]:
            m.setdefault(col, "")
            members[mid]["_orig_" + col] = m[col]

    changes_raw = read_csv_file(os.path.join(input_dir, "member_changes.csv"))
    open_items_prev_raw = read_csv_file(os.path.join(input_dir, "open_items_prev.csv"))
    credits_prev_raw = read_csv_file(os.path.join(input_dir, "credits_prev.csv"))
    discounts_raw = read_csv_file(os.path.join(input_dir, "discounts.csv"))
    reminder_blocks_raw = read_csv_file(os.path.join(input_dir, "reminder_blocks.csv"))
    reminders_prev_raw = read_csv_file(os.path.join(input_dir, "reminders_prev.csv"))
    mandates_raw = read_csv_file(os.path.join(input_dir, "mandates.csv"))
    collections_prev_raw = read_csv_file(os.path.join(input_dir, "collections_prev.csv"))
    events_raw = read_csv_file(os.path.join(input_dir, "events.csv"))
    registrations_raw = read_csv_file(os.path.join(input_dir, "registrations.csv"))
    privacy_requests_raw = read_csv_file(os.path.join(input_dir, "privacy_requests.csv"))
    expenses_raw = read_csv_file(os.path.join(input_dir, "expenses.csv"))
    opening_balances_raw = read_csv_file(os.path.join(input_dir, "opening_balances.csv"))
    bank_files = sorted(globmod.glob(os.path.join(input_dir, "bank_*.csv")))
    camt_files = sorted(globmod.glob(os.path.join(input_dir, "camt_*.xml")))

    # === Step 1: Apply member changes (R-10) ===
    rejected_changes = []
    audit_lines = []
    changes_to_apply = []
    for ch in changes_raw:
        cd = parse_date(ch.get("date", ""))
        if cd and cd > today:
            continue
        changes_to_apply.append(ch)
    changes_to_apply.sort(key=lambda c: (c.get("date", ""), c.get("change_id", "")))

    for ch in changes_to_apply:
        mid = ch["member_id"]
        field = ch["field"]
        new_value = ch.get("new_value", "")
        change_id = ch["change_id"]
        ch_date = ch.get("date", "")
        if mid not in members:
            rejected_changes.append({"change_id": change_id, "member_id": mid, "field": field, "reason": "unknown_member"})
            continue
        if field == "member_id":
            rejected_changes.append({"change_id": change_id, "member_id": mid, "field": field, "reason": "unknown_field"})
            continue
        valid_fields = ["first_name", "last_name", "birth_date", "street", "zip", "city", "email", "iban", "family_id", "status", "joined", "left"]
        if field not in valid_fields:
            rejected_changes.append({"change_id": change_id, "member_id": mid, "field": field, "reason": "unknown_field"})
            continue
        old_value = members[mid].get("_orig_" + field, members[mid].get(field, ""))
        members[mid][field] = new_value
        audit_lines.append({"date": ch_date, "change_id": change_id, "member_id": mid, "field": field, "old_value": old_value, "new_value": new_value})

    # === Step 2: Find duplicates (R-12) ===
    duplicates = []
    email_groups = defaultdict(list)
    for mid, m in members.items():
        email = m.get("email", "").strip()
        if email:
            email_groups[email.lower()].append(mid)
    for email, mids in email_groups.items():
        if len(mids) > 1:
            for i in range(len(mids)):
                for j in range(i + 1, len(mids)):
                    a, b = sorted([mids[i], mids[j]])
                    duplicates.append({"member_id_a": a, "member_id_b": b, "reason": "email"})
    bd_groups = defaultdict(list)
    for mid, m in members.items():
        bd = m.get("birth_date", "").strip()
        if bd:
            bd_groups[bd].append(mid)
    for bd, mids in bd_groups.items():
        if len(mids) > 1:
            for i in range(len(mids)):
                for j in range(i + 1, len(mids)):
                    a, b = mids[i], mids[j]
                    name_a = normalize_name(members[a].get("first_name", "")) + " " + normalize_name(members[a].get("last_name", ""))
                    name_b = normalize_name(members[b].get("first_name", "")) + " " + normalize_name(members[b].get("last_name", ""))
                    dist = levenshtein(name_a, name_b)
                    if dist <= 2:
                        pair = tuple(sorted([a, b]))
                        already = any(d["member_id_a"] == pair[0] and d["member_id_b"] == pair[1] for d in duplicates)
                        if not already:
                            duplicates.append({"member_id_a": pair[0], "member_id_b": pair[1], "reason": "name_birth"})
    seen_pairs = set()
    unique_dups = []
    for d in sorted(duplicates, key=lambda x: (x["member_id_a"], x["member_id_b"])):
        key = (d["member_id_a"], d["member_id_b"])
        if key not in seen_pairs:
            seen_pairs.add(key)
            unique_dups.append(d)
    duplicates = unique_dups

    # === Build changes_by_member ===
    changes_by_member = defaultdict(list)
    for ch in changes_to_apply:
        changes_by_member[ch["member_id"]].append(ch)

    # === Step 3: Compute fees (R-20, R-21, R-22, R-23) ===
    fees_rows = []
    for mid, m in members.items():
        joined = parse_date(m.get("joined", ""))
        eff_left = get_field_at(m, changes_by_member.get(mid, []), "left", today)
        left = parse_date(eff_left)
        h1_class, h1_fee = "", 0.0
        h1_active = (joined is None or joined <= date(year, 6, 30))
        h1_active = h1_active and (left is None or left >= date(year, 1, 1))
        if h1_active:
            if joined is None or joined <= date(year, 1, 1):
                eff_chs = changes_by_member.get(mid, [])
                status = get_eff_status(m, eff_chs, date(year, 1, 1))
                h1_class = get_fee_class(status, m, date(year, 1, 1), fees_config)
                h1_fee = fees_config.get(h1_class, 0) / 2
            elif joined <= date(year, 6, 30):
                eff_chs = changes_by_member.get(mid, [])
                status = get_eff_status(m, eff_chs, joined)
                h1_class = get_fee_class(status, m, joined, fees_config)
                h1_fee = fees_config.get(h1_class, 0) / 2
        h2_class, h2_fee = "", 0.0
        h2_active = (left is None or left >= date(year, 7, 1))
        h2_active = h2_active and (joined is None or joined <= date(year, 12, 31))
        if h2_active:
            if left is None or left >= date(year, 12, 31):
                eff_chs = changes_by_member.get(mid, [])
                status = get_eff_status(m, eff_chs, date(year, 7, 1))
                h2_class = get_fee_class(status, m, date(year, 7, 1), fees_config)
                h2_fee = fees_config.get(h2_class, 0) / 2
            elif left >= date(year, 7, 1):
                eff_chs = changes_by_member.get(mid, [])
                status = get_eff_status(m, eff_chs, date(year, 7, 1))
                h2_class = get_fee_class(status, m, date(year, 7, 1), fees_config)
                h2_fee = fees_config.get(h2_class, 0) / 2
        total_fee = round2(h1_fee + h2_fee)
        discount = 0.0
        for d in discounts_raw:
            if d["member_id"] == mid and str(d["year"]) == str(year):
                discount = round2(total_fee * float(d["percent"]) / 100)
                break
        final_fee = total_fee - discount
        if final_fee > 0 or h1_class or h2_class:
            fees_rows.append({"member_id": mid, "year": str(year), "class_h1": h1_class, "class_h2": h2_class,
                              "fee_h1": fmt(h1_fee), "fee_h2": fmt(h2_fee), "discount": fmt(discount),
                              "family_reduction": "0.00", "fee": fmt(final_fee)})

    # Family cap (R-23)
    family_groups_fees = defaultdict(list)
    for fr in fees_rows:
        fid = members[fr["member_id"]].get("family_id", "")
        if fid:
            family_groups_fees[fid].append(fr)
    for fid, frs in family_groups_fees.items():
        total = sum(float(f["fee"]) for f in frs)
        if total > family_cap:
            frs_sorted = sorted(frs, key=lambda f: (parse_date(members[f["member_id"]].get("birth_date", "")) or date(9999, 12, 31), f["member_id"]), reverse=True)
            excess = round2(total - family_cap)
            for fr in frs_sorted:
                if excess <= 0:
                    break
                current_fee = float(fr["fee"])
                reduction = min(excess, current_fee)
                fr["family_reduction"] = fmt(round2(float(fr.get("family_reduction", "0.00")) + reduction))
                fr["fee"] = fmt(current_fee - reduction)
                excess = round2(excess - reduction)

    # === Step 4: Open items from previous year ===
    open_items = defaultdict(list)
    for oip in open_items_prev_raw:
        mid = oip["member_id"]
        yr = int(oip["year"])
        amt = float(oip["amount"])
        left = parse_date(members[mid].get("left", ""))
        if left and left < date(yr, 1, 1):
            continue
        oip_date = oip.get("date", "")
        if not oip_date:
            oip_date = f"{yr}-01-01"
        open_items[mid].append({"year": yr, "kind": oip["kind"], "date": oip_date,
                                "amount_original": amt, "amount_open": amt, "event_id": ""})

    # Year fee items
    for fr in fees_rows:
        fee_val = float(fr["fee"])
        if fee_val > 0:
            mid = fr["member_id"]
            joined = parse_date(members[mid].get("joined", ""))
            if joined and joined > date(year, 1, 1):
                fee_date = joined.strftime("%Y-%m-%d")
            else:
                fee_date = f"{year}-01-01"
            open_items[mid].append({"year": year, "kind": "fee", "date": fee_date,
                                    "amount_original": fee_val, "amount_open": fee_val, "event_id": ""})

    for mid in open_items:
        open_items[mid] = sort_items(open_items[mid])

    # === Process events (R-70 to R-72) ===
    event_dates = {ev["event_id"]: ev["date"] for ev in events_raw}
    event_participants = []
    events_summary = []
    for ev in events_raw:
        event_id = ev["event_id"]
        capacity = int(ev["capacity"])
        fee_member = float(ev["fee_member"])
        fee_guest = float(ev["fee_guest"])
        deadline = parse_date(ev["deadline"])
        event_date = parse_date(ev["date"])
        reg_events = [r for r in registrations_raw if r["event_id"] == event_id]
        reg_events.sort(key=lambda r: (r.get("registered_at", ""), r.get("cancelled_at", "\uffff"), r["reg_id"]))
        places, waitlist, reg_status = [], [], {}
        for reg in reg_events:
            reg_id = reg["reg_id"]
            cancelled_at = reg.get("cancelled_at", "")
            if cancelled_at and cancelled_at.strip():
                cancel_date = parse_datetime(cancelled_at)
                if cancel_date and cancel_date.date() <= today:
                    if reg_id in waitlist:
                        waitlist.remove(reg_id)
                        reg_status[reg_id] = "cancelled"
                    elif reg_id in places:
                        places.remove(reg_id)
                        is_late = deadline and cancel_date.date() > deadline
                        reg_status[reg_id] = "cancelled_late" if is_late else "cancelled"
                        if waitlist:
                            first_wait = waitlist.pop(0)
                            places.append(first_wait)
                            reg_status[first_wait] = "place"
                    else:
                        reg_status[reg_id] = "cancelled"
                    continue
            if reg_id in reg_status:
                continue
            if len(places) < capacity:
                places.append(reg_id)
                reg_status[reg_id] = "place"
            else:
                waitlist.append(reg_id)
                reg_status[reg_id] = "waitlist"
        for reg in reg_events:
            reg_id = reg["reg_id"]
            status = reg_status.get(reg_id, "waitlist")
            mid = reg.get("member_id", "")
            guest_name = reg.get("guest_name", "")
            fee = 0.0
            if status in ("place", "cancelled_late") and event_date and event_date <= today:
                if mid and mid in members:
                    m = members[mid]
                    eff_chs = changes_by_member.get(mid, [])
                    eff_status = get_eff_status(m, eff_chs, event_date)
                    if eff_status == "honorary":
                        fee = 0.0
                    else:
                        bd = parse_date(m.get("birth_date", ""))
                        age = get_age(bd, event_date) if bd else 999
                        fee = 0.0 if age < 12 else fee_member
                elif guest_name:
                    guest_bd = reg.get("guest_birth_date", "")
                    if guest_bd:
                        guest_bd_date = parse_date(guest_bd)
                        fee = 0.0 if (guest_bd_date and get_age(guest_bd_date, event_date) < 12) else fee_guest
                    else:
                        fee = fee_guest
            event_participants.append({"event_id": event_id, "reg_id": reg_id,
                                       "member_id": mid, "guest_name": guest_name,
                                       "status": status, "fee": fmt(fee),
                                       "registered_at": reg.get("registered_at", "")})
            if status in ("place", "cancelled_late") and fee > 0 and mid and mid in members:
                open_items[mid].append({"year": str(year), "kind": "event", "date": event_dates.get(event_id, ""),
                                        "amount_original": fee, "amount_open": fee, "event_id": event_id})
        income_members, income_guests = 0.0, 0.0
        for ep in event_participants:
            if ep["event_id"] == event_id:
                if ep["member_id"]:
                    income_members += float(ep["fee"])
                elif ep["guest_name"]:
                    income_guests += float(ep["fee"])
        events_summary.append({"event_id": event_id, "name": ev["name"], "date": ev["date"],
                               "capacity": ev["capacity"], "places_taken": str(len(places)),
                               "waitlist": str(len(waitlist)),
                               "income_members": fmt(income_members), "income_guests": fmt(income_guests)})

    for mid in open_items:
        open_items[mid] = sort_items(open_items[mid])

    # === Step 5: Process credits from credits_prev (R-47) ===
    all_allocations = []
    credits_used = defaultdict(float)  # Track how much of credits_prev was used
    for cpr in credits_prev_raw:
        mid = cpr["member_id"]
        amt = float(cpr["amount"])
        remaining = amt
        for item in open_items.get(mid, []):
            if remaining <= 0:
                break
            if item["amount_open"] <= 0:
                continue
            pay = min(remaining, item["amount_open"])
            item["amount_open"] = round2(item["amount_open"] - pay)
            remaining = round2(remaining - pay)
            all_allocations.append({"booking_id": "", "date": f"{year}-01-01",
                                    "member_id": mid, "rule": "R-47",
                                    "item_year": str(item["year"]),
                                    "item_kind": item["kind"], "amount": fmt(pay)})
        credits_used[mid] = amt - remaining

    # === Step 6: Process bank lines ===
    unmatched = []
    donations_list = []
    returned_bookings = set()
    bank_lines = []
    for bf in bank_files:
        bank_lines.extend(read_csv_file(bf))
    camt_lines = parse_camt_files(camt_files)
    bank_by_id = {}
    for line in bank_lines:
        bank_by_id[line["booking_id"]] = line
    for line in camt_lines:
        if line["booking_id"] not in bank_by_id:
            bank_by_id[line["booking_id"]] = line
    all_bank_lines = sorted(bank_by_id.values(), key=lambda l: (l["date"], l["booking_id"]))

    for line in all_bank_lines:
        amount = float(line["amount"])
        booking_id = line["booking_id"]
        line_date = line["date"]
        payment_date = parse_date(line_date)
        is_return = amount < 0 or line.get("_rvsl", False)

        if is_return:
            ret_match = re.search(r"RETURN\s+(\S+)", line["reference"], re.IGNORECASE)
            if ret_match:
                orig_bid = ret_match.group(1)
                if orig_bid in bank_by_id and orig_bid not in returned_bookings:
                    to_reverse = [a for a in all_allocations if a["booking_id"] == orig_bid and a["item_kind"] != "credit"]
                    for alloc in to_reverse[:]:
                        mid_r = alloc["member_id"]
                        yr_r = int(alloc["item_year"])
                        kind_r = alloc["item_kind"]
                        pay_r = float(alloc["amount"])
                        for item in open_items.get(mid_r, []):
                            if item["year"] == yr_r and item["kind"] == kind_r:
                                item["amount_open"] = round2(item["amount_open"] + pay_r)
                                break
                        all_allocations.remove(alloc)
                    credit_allocs = [a for a in all_allocations if a["booking_id"] == orig_bid and a["item_kind"] == "credit"]
                    for ca in credit_allocs[:]:
                        all_allocations.remove(ca)
                    lowest_mid = min(a["member_id"] for a in to_reverse) if to_reverse else ""
                    if lowest_mid:
                        open_items[lowest_mid].append({"year": year, "kind": "return_fee", "date": line_date,
                                                       "amount_original": return_fee, "amount_open": return_fee, "event_id": ""})
                        open_items[lowest_mid] = sort_items(open_items[lowest_mid])
                    returned_bookings.add(orig_bid)
                    unmatched.append({"booking_id": booking_id, "date": line_date, "amount": fmt(amount),
                                     "sender": line["sender"], "reference": line["reference"], "reason": "return"})
                    continue

        # Check for donation (R-39)
        ref_norm = normalize_name(line["reference"])
        sender_norm = normalize_name(line["sender"])
        is_donation = False
        for kw in ["spende", "donation", "donate"]:
            if re.search(r"\b" + kw + r"\b", ref_norm) or re.search(r"\b" + kw + r"\b", sender_norm):
                is_donation = True
                break
        if is_donation:
            donations_list.append({"booking_id": booking_id, "date": line_date, "amount": fmt(amount), "sender": line["sender"]})
            continue

        result = match_payment(line, members, open_items, changes_by_member, payment_date, year, amount)
        if result is None:
            unmatched.append({"booking_id": booking_id, "date": line_date, "amount": fmt(amount),
                             "sender": line["sender"], "reference": line["reference"], "reason": "no_match"})
            continue
        if result[0] == "R-45":
            alloc_r45(line, result[1], open_items, all_allocations, year)
        elif isinstance(result[0], list):
            mids = sorted(result[0])
            remaining = amount
            for mid_r in mids:
                remaining = alloc_payment(remaining, line, mid_r, "R-41", open_items, all_allocations, year)
            if remaining > 0:
                all_allocations.append({"booking_id": booking_id, "date": line_date,
                                        "member_id": mids[0], "rule": "R-41",
                                        "item_year": str(year), "item_kind": "credit", "amount": fmt(remaining)})
        else:
            mid_r, rule = result
            remaining = alloc_payment(amount, line, mid_r, rule, open_items, all_allocations, year)
            if remaining > 0:
                all_allocations.append({"booking_id": booking_id, "date": line_date,
                                        "member_id": mid_r, "rule": rule,
                                        "item_year": str(year), "item_kind": "credit", "amount": fmt(remaining)})

    # === Step 7: Reminders (R-60 to R-63) ===
    reminders = []
    letters_dir = os.path.join(output_dir, "letters")
    os.makedirs(letters_dir, exist_ok=True)
    blocked_mids = set(rb["member_id"] for rb in reminder_blocks_raw)
    for fr in fees_rows:
        mid = fr["member_id"]
        if mid in blocked_mids:
            continue
        has_active_mandate = False
        for mand in mandates_raw:
            if mand["member_id"] == mid and mand.get("status", "") == "active":
                signed = parse_date(mand.get("signed", ""))
                if signed and signed <= today:
                    has_active_mandate = True
                    break
        if has_active_mandate:
            continue
        total_open = 0.0
        for item in open_items.get(mid, []):
            if item["kind"] not in ("reminder_fee", "credit") and item["amount_open"] > 0:
                total_open += item["amount_open"]
        if total_open < 5.00:
            continue
        has_overdue_fee = False
        for item in open_items.get(mid, []):
            if item["kind"] == "fee" and item["year"] == year and item["amount_open"] > 0:
                has_overdue_fee = True
                break
        if not has_overdue_fee:
            continue
        member_joined = parse_date(members[mid].get("joined", ""))
        if member_joined and member_joined > due_date:
            days_overdue = (today - (member_joined + timedelta(days=30))).days
        else:
            days_overdue = (today - due_date).days
        if days_overdue <= 14:
            continue
        if days_overdue > 74:
            level = 3
        elif days_overdue > 44:
            level = 2
        else:
            level = 1
        prev_max_level = 0
        for rp in reminders_prev_raw:
            if rp["member_id"] == mid and str(rp["year"]) == str(year):
                prev_level = int(rp["level"])
                if prev_level > prev_max_level:
                    prev_max_level = prev_level
        new_level = min(level, prev_max_level + 1)
        if new_level <= prev_max_level:
            continue
        fee = float(reminder_fees.get(str(new_level), 0))
        reminders.append({"member_id": mid, "year": str(year), "level": str(new_level),
                          "open_amount": fmt(total_open), "fee": fmt(fee)})
        if fee > 0:
            open_items[mid].append({"year": year, "kind": "reminder_fee", "date": config["today"],
                                    "amount_original": fee, "amount_open": fee, "event_id": ""})
            open_items[mid] = sort_items(open_items[mid])
        m = members[mid]
        letter_lines = [f"{m.get('first_name', '')} {m.get('last_name', '')}",
                        m.get("street", ""), f"{m.get('zip', '')} {m.get('city', '')}", "",
                        f"Reminder {new_level} for the membership fee {year}", "",
                        f"Dear {m.get('first_name', '')} {m.get('last_name', '')},", "",
                        "according to our records the following amounts are still open:"]
        for item in sort_items(open_items.get(mid, [])):
            if item["amount_open"] > 0 and item["kind"] not in ("credit", "reminder_fee"):
                letter_lines.append(f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}")
        if fee > 0:
            letter_lines.append(f"  {year} reminder_fee {fmt(fee)}")
        total_with_fee = round2(total_open + fee)
        letter_lines.extend(["", f"Total: {fmt(total_with_fee)}", ""])
        if new_level == 1:
            letter_lines.append("Please pay within 30 days.")
        elif new_level == 2:
            letter_lines.append("Please pay within 14 days.")
        elif new_level == 3:
            letter_lines.append("This is our final notice. Please pay within 10 days.")
        letter_lines.extend(["", "SC Example, treasurer"])
        write_text_file(os.path.join(letters_dir, f"{mid}.txt"), "\n".join(letter_lines) + "\n")

    # === Step 8: Direct debit (R-80 to R-82) ===
    collections = []
    active_mandates = {}
    for mand in mandates_raw:
        if mand.get("status", "") == "active":
            signed = parse_date(mand.get("signed", ""))
            if signed and signed <= today:
                mid = mand["member_id"]
                m_left = parse_date(members[mid].get("left", ""))
                if not m_left or m_left > collection_date:
                    if mid not in active_mandates or mand["signed"] > active_mandates[mid]["signed"] or \
                       (mand["signed"] == active_mandates[mid]["signed"] and mand["mandate_id"] > active_mandates[mid]["mandate_id"]):
                        active_mandates[mid] = mand
    for mid in sorted(active_mandates.keys()):
        mand = active_mandates[mid]
        if mid in returned_bookings:
            continue
        owed = 0.0
        for item in open_items.get(mid, []):
            if item["amount_open"] > 0 and item["kind"] != "credit":
                owed += item["amount_open"]
        if owed <= 0:
            continue
        has_prev_collection = any(cp["mandate_id"] == mand["mandate_id"] for cp in collections_prev_raw)
        seq = "RCUR" if has_prev_collection else "FRST"
        collections.append({"mandate_id": mand["mandate_id"], "member_id": mid,
                            "sequence": seq, "amount": fmt(owed), "signed": mand["signed"]})
    collections.sort(key=lambda c: c["member_id"])

    # === Step 9: Use remaining credits again (R-47) ===
    for mid in sorted(open_items.keys()):
        if mid not in credits_prev_raw or mid not in members:
            continue
        remaining_credit = float(credits_prev_raw[0]["amount"]) if mid == credits_prev_raw[0]["member_id"] else 0.0
        # Actually, we need to track remaining credit per member
        # We already tracked credits_used above
        remaining = float(credits_prev_raw[0]["amount"]) - credits_used.get(mid, 0.0) if any(cpr["member_id"] == mid for cpr in credits_prev_raw) else 0.0
        if remaining <= 0:
            continue
        for item in sort_items(open_items.get(mid, [])):
            if remaining <= 0:
                break
            if item["amount_open"] <= 0:
                continue
            pay = min(remaining, item["amount_open"])
            item["amount_open"] = round2(item["amount_open"] - pay)
            remaining = round2(remaining - pay)
            all_allocations.append({"booking_id": "", "date": config["today"],
                                    "member_id": mid, "rule": "R-47",
                                    "item_year": str(item["year"]),
                                    "item_kind": item["kind"], "amount": fmt(pay)})

    # === Step 10: Bookkeeping (R-50, R-51) ===
    journal_entries = []
    entry_id = 0
    # Opening balances
    for ob in opening_balances_raw:
        account, balance = ob["account"], float(ob["balance"])
        if balance != 0:
            entry_id += 1
            if balance > 0:
                journal_entries.append({"entry_id": entry_id, "date": f"{year}-01-01", "debit": account, "credit": "9100", "amount": fmt(balance), "text": "Opening balance"})
            else:
                journal_entries.append({"entry_id": entry_id, "date": f"{year}-01-01", "debit": "9100", "credit": account, "amount": fmt(abs(balance)), "text": "Opening balance"})

    # Fee items (event #2) - date is the fee item date
    for fr in fees_rows:
        fee_val = float(fr["fee"])
        if fee_val > 0:
            mid = fr["member_id"]
            joined = parse_date(members[mid].get("joined", ""))
            if joined and joined > date(year, 1, 1):
                fee_date = joined.strftime("%Y-%m-%d")
            else:
                fee_date = f"{year}-01-01"
            entry_id += 1
            journal_entries.append({"entry_id": entry_id, "date": fee_date, "debit": "1100", "credit": "3000", "amount": fmt(fee_val), "text": f"Fee {year} {mid}"})

    # Reminder/return fees (event #3)
    for r in reminders:
        fee = float(r["fee"])
        if fee > 0:
            entry_id += 1
            journal_entries.append({"entry_id": entry_id, "date": config["today"], "debit": "1100", "credit": "3100", "amount": fmt(fee), "text": f"Reminder fee {r['member_id']}"})

    # Event fees (event #4)
    for ep in event_participants:
        if ep["member_id"] and float(ep["fee"]) > 0:
            entry_id += 1
            journal_entries.append({"entry_id": entry_id, "date": event_dates.get(ep["event_id"], ""), "debit": "1100", "credit": "3200", "amount": ep["fee"], "text": f"Event {ep['event_id']} {ep['member_id']}"})

    # Payment allocations (event #5)
    payment_total_by_booking = defaultdict(float)
    credit_total_by_booking = defaultdict(float)
    for alloc in all_allocations:
        if alloc["booking_id"] and alloc["rule"] not in ("R-47", "R-48"):
            if alloc["item_kind"] != "credit":
                payment_total_by_booking[alloc["booking_id"]] += float(alloc["amount"])
            else:
                credit_total_by_booking[alloc["booking_id"]] += float(alloc["amount"])
    # Create Payment and Credit entries for all bookings with allocations
    all_booking_ids = sorted(set(list(payment_total_by_booking.keys()) + list(credit_total_by_booking.keys())))
    for booking_id in all_booking_ids:
        total_paid = payment_total_by_booking.get(booking_id, 0)
        total_credit = credit_total_by_booking.get(booking_id, 0)
        bdate = ""
        if booking_id in bank_by_id:
            bdate = bank_by_id[booking_id]["date"]
        if total_paid > 0:
            entry_id += 1
            journal_entries.append({"entry_id": entry_id, "date": bdate, "debit": "1020", "credit": "1100", "amount": fmt(total_paid), "text": f"Payment {booking_id}"})
        if total_credit > 0:
            entry_id += 1
            journal_entries.append({"entry_id": entry_id, "date": bdate, "debit": "1020", "credit": "2000", "amount": fmt(total_credit), "text": f"Credit {booking_id}"})

    # Credits used (event #7)
    credit_used_per_member = defaultdict(float)
    for alloc in all_allocations:
        if alloc["rule"] == "R-47" and alloc["item_kind"] != "credit":
            credit_used_per_member[alloc["member_id"]] += float(alloc["amount"])
    for mid in sorted(credit_used_per_member.keys()):
        entry_id += 1
        journal_entries.append({"entry_id": entry_id, "date": f"{year}-01-01", "debit": "2000", "credit": "1100", "amount": fmt(credit_used_per_member[mid]), "text": f"Credit used {mid}"})

    # Unmatched receipts (event #8)
    for u in unmatched:
        if u["reason"] == "no_match":
            entry_id += 1
            journal_entries.append({"entry_id": entry_id, "date": u["date"], "debit": "1020", "credit": "2100", "amount": u["amount"], "text": f"Unassigned {u['booking_id']}"})

    # Returns (event #9)
    for ret in unmatched:
        if ret["reason"] == "return":
            entry_id += 1
            orig_allocs = [a for a in all_allocations if a["booking_id"] == ret["booking_id"]]
            for orig in orig_allocs:
                if orig["item_kind"] != "credit":
                    journal_entries.append({"entry_id": entry_id, "date": ret["date"], "debit": "1100", "credit": "1020", "amount": orig["amount"], "text": f"Return {orig['booking_id']}"})
                else:
                    journal_entries.append({"entry_id": entry_id, "date": ret["date"], "debit": "2000", "credit": "1020", "amount": orig["amount"], "text": f"Return {orig['booking_id']}"})

    # Expenses (event #10)
    for exp in expenses_raw:
        entry_id += 1
        paid_from = exp.get("paid_from", "bank")
        credit_account = "1000" if paid_from == "cash" else "1020"
        journal_entries.append({"entry_id": entry_id, "date": exp["date"], "debit": exp["account"], "credit": credit_account, "amount": exp["amount"], "text": f"Receipt {exp['receipt_id']} {exp.get('text', '')}"})

    # Guest event fees (event #11)
    for ep in event_participants:
        if not ep["member_id"] and ep["guest_name"] and float(ep["fee"]) > 0:
            entry_id += 1
            journal_entries.append({"entry_id": entry_id, "date": event_dates.get(ep["event_id"], ""), "debit": "1000", "credit": "3200", "amount": ep["fee"], "text": f"Event {ep['event_id']} guest {ep['reg_id']}"})

    # Donations (event #8, same position as unmatched)
    for d in donations_list:
        entry_id += 1
        journal_entries.append({"entry_id": entry_id, "date": d["date"], "debit": "1020", "credit": "3300", "amount": d["amount"], "text": f"Donation {d['booking_id']}"})

    # Sort and renumber by date, event type priority, text
    event_type_order = {
        "Opening balance": 1,
        "Fee ": 2,
        "Reminder fee ": 3,
        "Return fee ": 3,
        "Event ": 4,
        "Payment ": 5,
        "Credit ": 6,
        "Credit used ": 7,
        "Unassigned ": 8,
        "Donation ": 8,
        "Return ": 9,
        "Receipt ": 10,
        "Event ": 11,
    }
    # Override: Event guest should come after Payment
    event_type_order["Event "] = 4
    # But "Event X guest" should come after Payment
    def get_event_type_num(text):
        if text.startswith("Event ") and "guest" in text:
            return 11
        for key, num in event_type_order.items():
            if text.startswith(key):
                return num
        return 50
    def journal_sort_key(e):
        date_val = e["date"]
        text = e["text"]
        # Check for Event guest first
        if text.startswith("Event ") and "guest" in text:
            type_num = 11
        else:
            type_num = 50
            for key, num in event_type_order.items():
                if text.startswith(key):
                    type_num = num
                    break
        return (date_val, type_num, text)

    journal_entries.sort(key=journal_sort_key)
    for i, e in enumerate(journal_entries):
        e["entry_id"] = i + 1

    # Trial balance
    account_debit, account_credit = defaultdict(float), defaultdict(float)
    for e in journal_entries:
        if e["debit"]: account_debit[e["debit"]] += float(e["amount"])
        if e["credit"]: account_credit[e["credit"]] += float(e["amount"])
    all_accounts = sorted(set(list(account_debit.keys()) + list(account_credit.keys())))
    trial_balance = []
    for acc in all_accounts:
        debit, credit = account_debit.get(acc, 0.0), account_credit.get(acc, 0.0)
        trial_balance.append({"account": acc, "debit": fmt(debit), "credit": fmt(credit), "balance": fmt(round2(debit - credit))})
    income = sum(account_credit[acc] for acc in account_credit if 3000 <= int(acc) <= 3999) - sum(account_debit[acc] for acc in account_debit if 3000 <= int(acc) <= 3999)
    expenses = sum(account_debit[acc] for acc in account_debit if 4000 <= int(acc) <= 4999) - sum(account_credit[acc] for acc in account_credit if 4000 <= int(acc) <= 4999)
    result = round2(income - expenses)
    balances = {acc: round2(account_debit.get(acc, 0.0) - account_credit.get(acc, 0.0)) for acc in ["1000", "1020", "1100", "2000", "2100"]}
    closing = {"year": year, "income": round2(income), "expenses": round2(expenses), "result": result, "balances": balances}

    # === Step 11: Privacy (R-90, R-91) ===
    privacy_log = []
    privacy_dir = os.path.join(output_dir, "privacy")
    os.makedirs(privacy_dir, exist_ok=True)
    privacy_requests_raw.sort(key=lambda r: (r.get("date", ""), r.get("request_id", "")))
    deleted_members = []
    for pr in privacy_requests_raw:
        req_id, mid, req_type, req_date = pr["request_id"], pr["member_id"], pr["type"], pr["date"]
        if mid in deleted_members:
            privacy_log.append({"request_id": req_id, "date": req_date, "member_id": mid, "type": req_type, "result": "deleted"})
            continue
        if mid not in members:
            privacy_log.append({"request_id": req_id, "date": req_date, "member_id": mid, "type": req_type, "result": "unknown_member"})
            continue
        if req_type == "access":
            member_data = {k: v for k, v in members[mid].items() if not k.startswith('_orig_')}
            changes_data = [a for a in audit_lines if a["member_id"] == mid]
            fees_data = [f for f in fees_rows if f["member_id"] == mid]
            alloc_data = [a for a in all_allocations if a["member_id"] == mid]
            open_items_data = [{"member_id": mid, "year": str(o["year"]), "kind": o["kind"], "date": o["date"], "amount_original": fmt(o["amount_original"]), "amount_open": fmt(o["amount_open"])} for o in open_items.get(mid, []) if o["amount_open"] > 0]
            rem_data = [r for r in reminders if r["member_id"] == mid]
            event_data = [{k: v for k, v in ep.items() if k not in ('registered_at', 'event_dates')} for ep in event_participants if ep.get('member_id') == mid]
            privacy_file = {"member": {k: str(v) for k, v in member_data.items()},
                           "changes": [{k: str(v) for k, v in c.items()} for c in changes_data],
                           "fees": [{k: str(v) for k, v in f.items()} for f in fees_data],
                           "allocations": [{k: str(v) for k, v in a.items()} for a in alloc_data],
                           "open_items": [{k: str(v) for k, v in o.items()} for o in open_items_data],
                           "reminders": [{k: str(v) for k, v in r.items()} for r in rem_data],
                           "events": [{k: str(v) for k, v in e.items()} for e in event_data]}
            write_json_file(os.path.join(privacy_dir, f"{mid}.json"), privacy_file)
            privacy_log.append({"request_id": req_id, "date": req_date, "member_id": mid, "type": req_type, "result": "done"})
        elif req_type == "delete":
            left = parse_date(members[mid].get("left", ""))
            req_date_parsed = parse_date(req_date)
            if left and left <= req_date_parsed:
                has_open = any(float(o["amount_open"]) > 0 for o in open_items.get(mid, []) if o["kind"] != "credit")
                has_credit = any(float(o["amount_open"]) > 0 for o in open_items.get(mid, []) if o["kind"] == "credit")
                if not has_open and not has_credit:
                    deleted_members.append(mid)
                    privacy_log.append({"request_id": req_id, "date": req_date, "member_id": mid, "type": req_type, "result": "done"})
                else:
                    privacy_log.append({"request_id": req_id, "date": req_date, "member_id": mid, "type": req_type, "result": "refused_open_items"})
            else:
                privacy_log.append({"request_id": req_id, "date": req_date, "member_id": mid, "type": req_type, "result": "refused_member_active"})
    for mid in deleted_members:
        if mid in members:
            members[mid]["first_name"] = "deleted"
            for col in ["last_name", "street", "zip", "city", "email", "iban"]:
                members[mid][col] = ""

    # === Step 12: Generate all outputs ===
    members_current = []
    for mid in sorted(members.keys()):
        m = members[mid]
        members_current.append({"member_id": mid, "first_name": m.get("first_name", ""), "last_name": m.get("last_name", ""),
                                "birth_date": m.get("birth_date", ""), "street": m.get("street", ""), "zip": m.get("zip", ""),
                                "city": m.get("city", ""), "email": m.get("email", ""), "iban": m.get("iban", ""),
                                "family_id": m.get("family_id", ""), "status": m.get("status", ""),
                                "joined": m.get("joined", ""), "left": m.get("left", "")})
    write_csv_file(os.path.join(output_dir, "members_current.csv"), members_current,
                   ["member_id", "first_name", "last_name", "birth_date", "street", "zip", "city", "email", "iban", "family_id", "status", "joined", "left"])
    write_csv_file(os.path.join(output_dir, "duplicates.csv"), duplicates, ["member_id_a", "member_id_b", "reason"])
    write_csv_file(os.path.join(output_dir, "rejected_changes.csv"), rejected_changes, ["change_id", "member_id", "field", "reason"])
    audit_output = list(audit_lines)
    for mid in deleted_members:
        req_id = ""
        req_date = ""
        for pr in privacy_requests_raw:
            if pr["member_id"] == mid and pr["type"] == "delete":
                req_id = pr["request_id"]
                req_date = pr["date"]
                break
        audit_output.append({"date": req_date, "change_id": req_id, "member_id": mid, "field": "*", "old_value": "", "new_value": "deleted"})
    write_csv_file(os.path.join(output_dir, "audit.csv"), audit_output, ["date", "change_id", "member_id", "field", "old_value", "new_value"])
    write_csv_file(os.path.join(output_dir, "fees.csv"), fees_rows, ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2", "discount", "family_reduction", "fee"])
    # Aggregate allocations by (booking_id, date, member_id, rule, item_year, item_kind)
    alloc_groups = {}
    for a in all_allocations:
        key = (a["booking_id"], a["date"], a["member_id"], a["rule"], a["item_year"], a["item_kind"])
        if key in alloc_groups:
            alloc_groups[key]["amount"] = fmt(round2(float(alloc_groups[key]["amount"]) + float(a["amount"])))
        else:
            alloc_groups[key] = dict(a)
    alloc_ko = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3, "credit": 99}
    alloc_output = sorted(alloc_groups.values(), key=lambda a: (a["date"], a["booking_id"], a["member_id"], a["item_year"], alloc_ko.get(a["item_kind"], 50), a["rule"]))
    write_csv_file(os.path.join(output_dir, "allocations.csv"), alloc_output, ["booking_id", "date", "member_id", "rule", "item_year", "item_kind", "amount"])
    write_csv_file(os.path.join(output_dir, "unmatched.csv"), unmatched, ["booking_id", "date", "amount", "sender", "reference", "reason"])
    # Credits from remaining credits_prev AND bank overpayments
    credit_totals = defaultdict(float)
    for cpr in credits_prev_raw:
        mid = cpr["member_id"]
        amt = float(cpr["amount"])
        remaining = amt - credits_used.get(mid, 0)
        if remaining > 0:
            credit_totals[mid] += remaining
    for alloc in all_allocations:
        if alloc["item_kind"] == "credit" and alloc["booking_id"]:
            credit_totals[alloc["member_id"]] += float(alloc["amount"])
    credits_output = []
    for mid in sorted(credit_totals.keys()):
        if credit_totals[mid] > 0:
            credits_output.append({"member_id": mid, "amount": fmt(credit_totals[mid])})
    write_csv_file(os.path.join(output_dir, "credits.csv"), credits_output, ["member_id", "amount"])
    owed_output = []
    for mid in sorted(open_items.keys()):
        total_owed = sum(item["amount_open"] for item in open_items[mid] if item["kind"] != "credit" and item["amount_open"] > 0)
        if total_owed > 0:
            owed_output.append({"member_id": mid, "amount": fmt(total_owed)})
    write_csv_file(os.path.join(output_dir, "owed.csv"), owed_output, ["member_id", "amount"])
    open_items_output = []
    for mid in sorted(open_items.keys()):
        for item in sort_items(open_items[mid]):
            if item["amount_open"] > 0:
                open_items_output.append({"member_id": mid, "year": str(item["year"]), "kind": item["kind"],
                                          "date": item["date"], "amount_original": fmt(item["amount_original"]),
                                          "amount_open": fmt(item["amount_open"])})
    write_csv_file(os.path.join(output_dir, "open_items.csv"), open_items_output, ["member_id", "year", "kind", "date", "amount_original", "amount_open"])
    write_csv_file(os.path.join(output_dir, "reminders.csv"), reminders, ["member_id", "year", "level", "open_amount", "fee"])
    write_csv_file(os.path.join(output_dir, "journal.csv"), journal_entries, ["entry_id", "date", "debit", "credit", "amount", "text"])
    write_csv_file(os.path.join(output_dir, "trial_balance.csv"), trial_balance, ["account", "debit", "credit", "balance"])
    write_json_file(os.path.join(output_dir, "closing.json"), closing)
    if collections:
        pain_xml = generate_pain008(collections, config, members, mandates_raw)
        write_text_file(os.path.join(output_dir, "pain008.xml"), pain_xml)
    write_csv_file(os.path.join(output_dir, "collections.csv"), collections, ["mandate_id", "member_id", "sequence", "amount"])
    event_participants.sort(key=lambda e: (e["event_id"], e.get("registered_at", ""), e["reg_id"]))
    write_csv_file(os.path.join(output_dir, "event_participants.csv"), event_participants, ["event_id", "reg_id", "member_id", "guest_name", "status", "fee"])
    events_summary.sort(key=lambda e: e["event_id"])
    write_csv_file(os.path.join(output_dir, "events_summary.csv"), events_summary, ["event_id", "name", "date", "capacity", "places_taken", "waitlist", "income_members", "income_guests"])
    # Report
    members_by_class = defaultdict(int)
    members_total = 0
    joined_in_year, left_in_year = 0, 0
    for mid, m in members.items():
        eff_left = get_field_at(m, changes_by_member.get(mid, []), "left", today)
        left = parse_date(eff_left)
        joined = parse_date(m.get("joined", ""))
        if joined and joined.year == year: joined_in_year += 1
        if left and left.year == year: left_in_year += 1
        if mid in deleted_members:
            continue
        if joined and joined > today:
            continue
        if not left or left >= today:
            members_total += 1
            eff_status = get_eff_status(m, changes_by_member.get(mid, []), today)
            cls = get_fee_class(eff_status, m, today, fees_config)
            members_by_class[cls] += 1
    fees_billed = sum(float(f["fee"]) for f in fees_rows)
    fees_collected = sum(float(a["amount"]) for a in all_allocations if a["item_kind"] == "fee" and a["item_year"] == str(year))
    open_total = sum(item["amount_open"] for mid in open_items for item in open_items[mid] if item["amount_open"] > 0 and item["kind"] != "credit")
    open_previous_years = sum(item["amount_open"] for mid in open_items for item in open_items[mid] if item["amount_open"] > 0 and item["kind"] != "credit" and int(item["year"]) < year)
    event_income = account_credit.get("3200", 0) - account_debit.get("3200", 0)
    unassigned_receipts = account_credit.get("2100", 0) - account_debit.get("2100", 0)
    report = {"year": year, "members_total": members_total,
              "members_by_class": {"adult": int(members_by_class.get("adult", 0)), "youth": int(members_by_class.get("youth", 0)),
                                   "student": int(members_by_class.get("student", 0)), "pensioner": int(members_by_class.get("pensioner", 0)),
                                   "honorary": int(members_by_class.get("honorary", 0)), "passive": int(members_by_class.get("passive", 0))},
              "joined_in_year": joined_in_year, "left_in_year": left_in_year,
              "fees_billed": round2(fees_billed), "fees_collected": round2(fees_collected),
              "open_total": round2(open_total), "open_previous_years": round2(open_previous_years),
              "event_income": round2(event_income), "unassigned_receipts": round2(unassigned_receipts),
              "donations": round2(sum(float(d["amount"]) for d in donations_list))}
    write_json_file(os.path.join(output_dir, "report.json"), report)
    write_csv_file(os.path.join(output_dir, "privacy_log.csv"), privacy_log, ["request_id", "date", "member_id", "type", "result"])
    write_csv_file(os.path.join(output_dir, "donations.csv"), donations_list, ["booking_id", "date", "amount", "sender"])
    print("Processing complete.", file=sys.stderr)

if __name__ == "__main__":
    main()
