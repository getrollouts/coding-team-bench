#!/usr/bin/env python3
"""Club administration program."""
import csv, json, os, sys, re, math, unicodedata
from collections import defaultdict, OrderedDict
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
import xml.etree.ElementTree as ET

def round2(val):
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def fmt(val):
    return f"{float(val):.2f}"

def normalize_name(name):
    s = name.lower()
    s = s.replace(chr(228), "ae").replace(chr(246), "oe").replace(chr(252), "ue").replace(chr(223), "ss")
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
    try: return datetime.strptime(s.strip(), "%Y-%m-%d").date()
    except: return None

def parse_datetime(s):
    if not s or not s.strip(): return None
    try: return datetime.strptime(s.strip(), "%Y-%m-%dT%H:%M:%S")
    except: return None

def read_csv_file(path):
    if not os.path.exists(path): return []
    with open(path, "r", encoding="utf-8") as f: return list(csv.DictReader(f))

def read_json_file(path):
    if not os.path.exists(path): return None
    with open(path, "r", encoding="utf-8") as f: return json.load(f)

def write_csv_file(path, rows, fieldnames):
    d = os.path.dirname(path)
    if d: os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for row in rows: w.writerow({k: row.get(k, "") for k in fieldnames})

def write_json_file(path, data):
    d = os.path.dirname(path)
    if d: os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")

def write_text_file(path, content):
    d = os.path.dirname(path)
    if d: os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(content)

def get_age(birth_date, on_date):
    if not birth_date: return 999
    age = on_date.year - birth_date.year
    if (on_date.month, on_date.day) < (birth_date.month, birth_date.day): age -= 1
    return age

def get_fee_class(member, eff_status, on_date, config):
    if eff_status == "honorary": return "honorary"
    if eff_status == "passive": return "passive"
    bd = parse_date(member.get("birth_date", ""))
    age = get_age(bd, on_date) if bd else 999
    if age < 18: return "youth"
    if eff_status == "student": return "student"
    if eff_status == "pensioner" or age >= 65: return "pensioner"
    return "adult"

def get_eff_status(member, changes, on_date):
    status = member.get("_orig_status", "regular")
    for ch in changes:
        if ch["field"] == "status":
            cd = parse_date(ch.get("date", ""))
            if cd and cd <= on_date: status = ch.get("new_value", status)
    return status

def get_field_at(member, changes, field, on_date):
    val = member.get("_orig_" + field, member.get(field, ""))
    for ch in changes:
        if ch["field"] == field:
            cd = parse_date(ch.get("date", ""))
            if cd and cd <= on_date: val = ch.get("new_value", val)
    return val

def sort_items(items):
    ko = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3, "credit": 99}
    return sorted(items, key=lambda i: (int(i["year"]), ko.get(i["kind"], 50), i.get("date", ""), i.get("event_id", "")))

def alloc_payment(remaining, line, mid, rule_label, open_items, all_allocations):
    items_sorted = sort_items(open_items.get(mid, []))
    for item in items_sorted:
        if remaining <= 0: break
        if item["amount_open"] <= 0: continue
        pay = min(remaining, item["amount_open"])
        item["amount_open"] = round2(item["amount_open"] - pay)
        remaining = round2(remaining - pay)
        all_allocations.append({"booking_id": line["booking_id"], "date": line["date"],
            "member_id": mid, "rule": rule_label, "item_year": str(item["year"]),
            "item_kind": item["kind"], "amount": fmt(pay)})
    return remaining

def alloc_r45(line, member_ids, open_items, all_allocations):
    has_open = any(float(item["amount_open"]) > 0 for mid in member_ids for item in open_items.get(mid, []))
    if not has_open: return
    remaining = float(line["amount"])
    for mid in sorted(member_ids):
        if remaining <= 0: break
        for item in sort_items(open_items.get(mid, [])):
            if remaining <= 0: break
            if item["amount_open"] <= 0: continue
            pay = min(remaining, item["amount_open"])
            item["amount_open"] = round2(item["amount_open"] - pay)
            remaining = round2(remaining - pay)
            all_allocations.append({"booking_id": line["booking_id"], "date": line["date"],
                "member_id": mid, "rule": "R-45", "item_year": str(item["year"]),
                "item_kind": item["kind"], "amount": fmt(pay)})
    if remaining > 0:
        all_allocations.append({"booking_id": line["booking_id"], "date": line["date"],
            "member_id": sorted(member_ids)[-1], "rule": "R-45",
            "item_year": line["date"][:4] if len(line["date"]) >= 4 else "",
            "item_kind": "credit", "amount": fmt(remaining)})

def r43_match(line, members, changes_by_member, payment_date):
    reference = line["reference"]
    sender = line["sender"]
    ref_norm = normalize_name(reference)
    ref_words = ref_norm.split()
    sender_norm = normalize_name(sender)
    sender_words = sender_norm.split() if sender_norm else []
    best_match = None
    best_dist = 999
    best_len = 0
    best_count = 0
    for mid, member in members.items():
        first_norm = normalize_name(member.get("first_name", ""))
        last_norm = normalize_name(member.get("last_name", ""))
        if len(first_norm) > 0 and len(last_norm) > 0:
            full_norm = first_norm + " " + last_norm
            lnfn_norm = last_norm + " " + first_norm
            for text_words in [ref_words, sender_words]:
                if len(full_norm.split()) <= len(text_words):
                    for i in range(len(text_words) - len(full_norm.split()) + 1):
                        ref_seq = " ".join(text_words[i:i+len(full_norm.split())])
                        if ref_seq:
                            dist1 = levenshtein(ref_seq, full_norm)
                            dist2 = levenshtein(ref_seq, lnfn_norm)
                            dist = min(dist1, dist2)
                            if dist <= 2 and (dist < best_dist or (dist == best_dist and len(full_norm) > best_len)):
                                best_dist = dist
                                best_len = len(full_norm)
                                best_match = mid
                                best_count = 1
                            elif dist == best_dist and len(full_norm) == best_len:
                                best_count += 1
    if best_match and best_count == 1: return best_match
    return None

def match_payment(line, members, open_items, changes_by_member, payment_date, year, amount):
    reference = line["reference"]
    sender = line["sender"]
    sender_iban = line["sender_iban"].replace(" ", "").upper()
    member_ids_in_ref = re.findall(r"(?<![A-Za-z0-9])M[\s-]?([0-9]{4})(?![A-Za-z0-9])", reference, re.IGNORECASE)
    found_mids = []
    seen = set()
    for num in member_ids_in_ref:
        full = f"M{num.zfill(4)}"
        if full in members and full not in seen:
            found_mids.append(full)
            seen.add(full)
    if len(found_mids) == 1: return (found_mids[0], "R-40")
    if len(found_mids) > 1: return ("R-45", found_mids)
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
                    mlast = get_field_at(member, changes_by_member.get(mid, []), "last_name", payment_date) if payment_date else member.get("last_name", "")
                    fid = member.get("family_id", "")
                    if fid and mlast and normalize_name(mlast) == last_norm:
                        family_groups[fid].append(mid)
                if len(family_groups) == 1:
                    return (sorted(family_groups[list(family_groups.keys())[0]]), "R-41")
                if len(family_groups) > 1:
                    r43_result = r43_match(line, members, changes_by_member, payment_date)
                    if r43_result:
                        fid = members[r43_result].get("family_id", "")
                        if fid and fid in family_groups:
                            return (sorted(family_groups[fid]), "R-41")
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
                    if candidates:
                        best = min(candidates, key=lambda c: abs(c[2] - amount))
                        if best[2] > 0 and best[2] >= amount * 0.5:
                            return (sorted(best[1]), "R-41")
    for mid, member in members.items():
        member_iban = member.get("iban", "").replace(" ", "").upper()
        if member_iban and member_iban == sender_iban:
            return (mid, "R-42")
    r43_result = r43_match(line, members, changes_by_member, payment_date)
    if r43_result: return (r43_result, "R-43")
    return None