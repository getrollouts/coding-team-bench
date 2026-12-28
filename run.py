#!/usr/bin/env python3
"""Main processing script for club administration."""
import csv
import json
import os
import sys
import math
import re
import unicodedata
from datetime import datetime, date

# ---------- R-01 Rounding ----------
def round2(val):
    """Round to 2 decimals, half up."""
    if val is None:
        return 0.00
    sign = 1 if val >= 0 else -1
    abs_val = abs(val) * 100
    rounded = math.floor(abs_val + 0.5)
    return sign * rounded / 100.0

def fmt(val):
    """Format a number with exactly 2 decimal places."""
    return f"{round2(val):.2f}"

# ---------- R-11 Normalized names ----------
def normalize(text):
    """Normalize text per R-11."""
    if not text:
        return ""
    s = text.lower()
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("\u00df", "ss")
    s = re.sub(r"[^a-z]", " ", s)
    s = re.sub(r" +", " ", s).strip()
    return s

# ---------- Levenshtein distance ----------
def levenshtein(s1, s2):
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]

# ---------- Member loading ----------
MEMBER_COLUMNS = [
    "member_id", "first_name", "last_name", "birth_date", "street",
    "zip", "city", "email", "iban", "family_id", "status", "joined", "left"
]

def load_csv(path):
    """Load a CSV file, return list of dicts. Empty list if file missing."""
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return [dict(row) for row in reader]

def load_json(path):
    """Load a JSON file."""
    with open(path, "r") as f:
        return json.load(f)

def write_csv(path, header, rows):
    """Write CSV file. rows is a list of lists or tuples."""
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        for row in rows:
            writer.writerow(row)

# ---------- R-10 Apply changes ----------
VALID_FIELDS = set(MEMBER_COLUMNS)

def apply_changes(members, changes, today_str):
    """Apply changes to members."""
    today = datetime.strptime(today_str, "%Y-%m-%d").date()
    sorted_changes = sorted(changes, key=lambda c: (c["date"], c["change_id"]))
    audit_lines = []
    rejected = []
    status_changes = []
    initial_status_map = {}
    member_map = {m["member_id"]: m for m in members}
    for m in members:
        initial_status_map[m["member_id"]] = m.get("status", "regular")
    for ch in sorted_changes:
        ch_date = ch["date"]
        member_id = ch["member_id"]
        field = ch["field"]
        new_value = ch["new_value"]
        change_id = ch["change_id"]
        if ch_date > today_str:
            continue
        if member_id not in member_map:
            rejected.append({"change_id": change_id, "member_id": member_id, "field": field, "reason": "unknown_member"})
            continue
        member = member_map[member_id]
        old_value = member.get(field, "")
        if field not in VALID_FIELDS or field == "member_id":
            rejected.append({"change_id": change_id, "member_id": member_id, "field": field, "reason": "unknown_field"})
            continue
        if field == "status":
            status_changes.append({"member_id": member_id, "date": ch_date, "old_status": old_value, "new_status": new_value})
        member[field] = new_value
        audit_lines.append({"date": ch_date, "change_id": change_id, "member_id": member_id, "field": field, "old_value": old_value, "new_value": new_value})
    return members, audit_lines, rejected, status_changes, initial_status_map

def get_status_on_date(member_id, status_changes, initial_status, target_date_str):
    """Get the effective status of a member on a specific date."""
    target_date = datetime.strptime(target_date_str, "%Y-%m-%d").date()
    effective_status = initial_status
    for sc in status_changes:
        if sc["member_id"] != member_id:
            continue
        sc_date = datetime.strptime(sc["date"], "%Y-%m-%d").date()
        if sc_date <= target_date:
            effective_status = sc["new_status"]
    return effective_status

# ---------- R-12 Duplicates ----------
def find_duplicates(members):
    """Find probable duplicates per R-12."""
    duplicates = []
    n = len(members)
    email_map = {}
    for m in members:
        email = m.get("email", "").strip()
        if email:
            norm_email = email.lower()
            if norm_email not in email_map:
                email_map[norm_email] = []
            email_map[norm_email].append(m["member_id"])
    email_pairs = set()
    for norm_email, mids in email_map.items():
        if len(mids) > 1:
            sorted_mids = sorted(mids)
            for i in range(len(sorted_mids)):
                for j in range(i + 1, len(sorted_mids)):
                    a, b = sorted_mids[i], sorted_mids[j]
                    if a > b:
                        a, b = b, a
                    email_pairs.add((a, b))
    for a, b in email_pairs:
        duplicates.append((a, b, "email"))
    for i in range(n):
        for j in range(i + 1, n):
            m1 = members[i]
            m2 = members[j]
            bd1 = m1.get("birth_date", "").strip()
            bd2 = m2.get("birth_date", "").strip()
            if bd1 and bd2 and bd1 == bd2:
                n1 = normalize(m1["first_name"] + " " + m1["last_name"])
                n2 = normalize(m2["first_name"] + " " + m2["last_name"])
                if n1 and n2 and levenshtein(n1, n2) <= 2:
                    a, b = sorted([m1["member_id"], m2["member_id"]])
                    if (a, b) not in email_pairs:
                        duplicates.append((a, b, "name_birth"))
    duplicates.sort(key=lambda x: (x[0], x[1]))
    return duplicates

# ---------- R-20 Fee class ----------
def get_fee_class(member, date_obj, status_changes, initial_status_map):
    """Determine fee class for a member on a given date (R-20)."""
    member_id = member["member_id"]
    birth_str = member.get("birth_date", "")
    initial_status = initial_status_map.get(member_id, "regular")
    effective_status = get_status_on_date(member_id, status_changes, initial_status, date_obj.strftime("%Y-%m-%d"))
    if effective_status == "honorary":
        return "honorary"
    age = -1
    if birth_str:
        birth = datetime.strptime(birth_str, "%Y-%m-%d").date()
        age = date_obj.year - birth.year - (1 if (date_obj.month, date_obj.day) < (birth.month, birth.day) else 0)
    if age >= 0 and age < 18:
        return "youth"
    if effective_status == "student":
        return "student"
    if effective_status == "pensioner":
        return "pensioner"
    if age >= 65:
        return "pensioner"
    return "adult"

def owes_half(member, half_start, half_end):
    """Check if member owes a half-year period (R-21)."""
    joined_str = member.get("joined", "")
    left_str = member.get("left", "").strip()
    if not joined_str:
        return False
    joined = datetime.strptime(joined_str, "%Y-%m-%d").date()
    if joined > half_end:
        return False
    if left_str:
        left = datetime.strptime(left_str, "%Y-%m-%d").date()
        if left < half_start:
            return False
    return True

def get_first_day_in_half(member, half_start, half_end):
    """Get the first day of the half on which the member is a member (R-21)."""
    joined_str = member.get("joined", "")
    if not joined_str:
        return None
    joined = datetime.strptime(joined_str, "%Y-%m-%d").date()
    first_day = max(half_start, joined)
    return first_day

# ---------- R-23 Family cap ----------
def apply_family_cap(fee_records, config):
    """Apply family cap per R-23."""
    family_cap = config["family_cap"]
    families = {}
    for fr in fee_records:
        fid = fr["family_id"]
        if fid:
            families.setdefault(fid, []).append(fr)
    for family_id, members_fees in families.items():
        if not family_id:
            continue
        total = sum(fr["fee"] for fr in members_fees)
        if total <= family_cap:
            continue
        members_fees.sort(key=lambda fr: (fr["birth_date"], fr["member_id"]), reverse=True)
        reduction_needed = round2(total - family_cap)
        for fr in members_fees:
            if reduction_needed <= 0:
                break
            can_reduce = fr["fee"]
            actual_reduction = min(can_reduce, reduction_needed)
            fr["family_reduction"] = round2(fr["family_reduction"] + actual_reduction)
            fr["fee"] = round2(fr["fee"] - actual_reduction)
            reduction_needed = round2(reduction_needed - actual_reduction)

# ---------- Main processing ----------
def process(input_dir, output_dir):
    """Main processing function."""
    config_path = os.path.join(input_dir, "config.json")
    if not os.path.exists(config_path):
        print("Error: config.json not found", file=sys.stderr)
        sys.exit(2)
    config = load_json(config_path)
    year = config["year"]
    today_str = config["today"]
    members_path = os.path.join(input_dir, "members.csv")
    members = load_csv(members_path)
    if not members and not os.path.exists(members_path):
        print("Error: members.csv not found", file=sys.stderr)
        sys.exit(2)
    changes = load_csv(os.path.join(input_dir, "member_changes.csv"))
    discounts_data = load_csv(os.path.join(input_dir, "discounts.csv"))
    discounts = {}
    for d in discounts_data:
        mid = d["member_id"]
        yr = int(d["year"])
        pct = float(d["percent"])
        if mid not in discounts:
            discounts[mid] = {}
        discounts[mid][yr] = pct
    members, audit_lines, rejected, status_changes, initial_status_map = apply_changes(members, changes, today_str)
    fee_records = []
    H1_START = date(year, 1, 1)
    H1_END = date(year, 6, 30)
    H2_START = date(year, 7, 1)
    H2_END = date(year, 12, 31)
    for m in members:
        member_id = m["member_id"]
        owes_h1 = owes_half(m, H1_START, H1_END)
        owes_h2 = owes_half(m, H2_START, H2_END)
        if not owes_h1 and not owes_h2:
            continue
        if owes_h1:
            first_day_h1 = get_first_day_in_half(m, H1_START, H1_END)
            class_h1 = get_fee_class(m, first_day_h1, status_changes, initial_status_map)
            annual_fee = config["fees"].get(class_h1, 120)
            fee_h1 = round2(annual_fee / 2.0)
        else:
            class_h1 = ""
            fee_h1 = 0.00
        if owes_h2:
            first_day_h2 = get_first_day_in_half(m, H2_START, H2_END)
            class_h2 = get_fee_class(m, first_day_h2, status_changes, initial_status_map)
            annual_fee = config["fees"].get(class_h2, 120)
            fee_h2 = round2(annual_fee / 2.0)
        else:
            class_h2 = ""
            fee_h2 = 0.00
        disc_pct = 0.0
        if member_id in discounts and year in discounts[member_id]:
            disc_pct = float(discounts[member_id][year])
        year_fee = round2(fee_h1 + fee_h2)
        discount = round2(year_fee * disc_pct / 100.0)
        fee_after_disc = round2(year_fee - discount)
        fr = {
            "member_id": member_id, "year": year,
            "class_h1": class_h1, "class_h2": class_h2,
            "fee_h1": fee_h1, "fee_h2": fee_h2,
            "discount": discount, "family_reduction": 0.00,
            "fee": fee_after_disc,
            "family_id": m.get("family_id", ""),
            "birth_date": m.get("birth_date", ""),
        }
        fee_records.append(fr)
    apply_family_cap(fee_records, config)
    for fr in fee_records:
        fr["fee"] = round2(fr["fee_h1"] + fr["fee_h2"] - fr["discount"] - fr["family_reduction"])
    fee_records.sort(key=lambda fr: fr["member_id"])
    duplicates = find_duplicates(members)
    os.makedirs(output_dir, exist_ok=True)
    members.sort(key=lambda m: m["member_id"])
    member_rows = []
    for m in members:
        row = [m.get(col, "") for col in MEMBER_COLUMNS]
        member_rows.append(row)
    write_csv(os.path.join(output_dir, "members_current.csv"), MEMBER_COLUMNS, member_rows)
    dup_rows = [(a, b, r) for a, b, r in duplicates]
    write_csv(os.path.join(output_dir, "duplicates.csv"), ["member_id_a", "member_id_b", "reason"], dup_rows)
    rej_rows = [(r["change_id"], r["member_id"], r["field"], r["reason"]) for r in rejected]
    write_csv(os.path.join(output_dir, "rejected_changes.csv"), ["change_id", "member_id", "field", "reason"], rej_rows)
    aud_rows = [(a["date"], a["change_id"], a["member_id"], a["field"], a["old_value"], a["new_value"]) for a in audit_lines]
    write_csv(os.path.join(output_dir, "audit.csv"), ["date", "change_id", "member_id", "field", "old_value", "new_value"], aud_rows)
    fee_columns = ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2", "discount", "family_reduction", "fee"]
    fee_rows = []
    for fr in fee_records:
        fee_rows.append([fr["member_id"], fr["year"], fr["class_h1"], fr["class_h2"], fmt(fr["fee_h1"]), fmt(fr["fee_h2"]), fmt(fr["discount"]), fmt(fr["family_reduction"]), fmt(fr["fee"])])
    write_csv(os.path.join(output_dir, "fees.csv"), fee_columns, fee_rows)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: run.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(1)
    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    process(input_dir, output_dir)
