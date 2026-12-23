#!/usr/bin/env python3
"""Club fee calculator - reads members.csv and bank.csv, outputs owed.csv."""

import csv
import sys
import os
import re
from datetime import datetime
from collections import defaultdict

REFERENCE_DATE = "2026-01-01"
FEE_YEAR = 2026


def parse_date(date_str):
    return datetime.strptime(date_str.strip(), "%Y-%m-%d").date()


def get_age(birth_date_str, ref_date_str=REFERENCE_DATE):
    birth = parse_date(birth_date_str)
    ref = parse_date(ref_date_str)
    age = ref.year - birth.year - ((ref.month, ref.day) < (birth.month, birth.day))
    return age


def get_base_due(status, birth_date_str):
    """Get the base fee for a member based on status and age."""
    if status == "honorary":
        return 0
    age = get_age(birth_date_str)
    if status == "student":
        return 80
    elif status == "pensioner":
        return 80
    elif age < 18:
        return 60
    else:
        return 120


def get_due(member):
    """Get the full due for a member, considering half-price for late joiners.
    
    Half-price applies only to members who joined in the current fee year
    after the end of June.
    """
    base = get_base_due(member["status"], member["birth_date"])
    if base == 0:
        return 0
    joined = parse_date(member["joined"])
    # Only apply half-price if joined in the current fee year after June
    if joined.year == FEE_YEAR and joined.month > 6:
        return base / 2
    return base


def normalize_name(name):
    """Normalize a name for matching: lowercase, remove special chars, collapse spaces."""
    name = name.lower().strip()
    # Remove common prefixes
    for prefix in ["hr.", "fr.", "herr", "frau", "dr.", "prof."]:
        if name.startswith(prefix + " ") or name.startswith(prefix + "."):
            name = name[len(prefix):].lstrip(" .")
    # Remove umlauts for matching
    name = name.replace("ä", "a").replace("ö", "o").replace("ü", "u")
    name = name.replace("Ä", "a").replace("Ö", "o").replace("Ü", "u")
    name = name.replace("ß", "ss")
    return name


def tokenize(name):
    """Split a name into tokens, keeping initials separate."""
    name = normalize_name(name)
    tokens = []
    for token in name.split():
        # Keep initials (single char followed by optional dot)
        if re.match(r'^[a-z]\.?$', token):
            tokens.append(token.rstrip('.'))
        else:
            tokens.append(token)
    return tokens


def levenshtein_distance(s1, s2):
    """Calculate the Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]


def name_similarity(name1, name2):
    """Calculate similarity between two names (0 to 1, higher is more similar)."""
    n1 = normalize_name(name1)
    n2 = normalize_name(name2)
    
    if n1 == n2:
        return 1.0
    
    # Check if one is contained in the other
    if n1 in n2 or n2 in n1:
        return 0.9
    
    # Compare token by token
    t1 = tokenize(name1)
    t2 = tokenize(name2)
    
    # Handle reversed name order
    if len(t1) == 2 and len(t2) == 2:
        # Check if last names match and first names are similar
        if t1[1] == t2[1]:
            # Same last name, check first name similarity
            sim = 1.0 - levenshtein_distance(t1[0], t2[0]) / max(len(t1[0]), len(t2[0]))
            return sim * 0.9
        if t1[0] == t2[1] and t1[1] == t2[0]:
            # Exact reversed match
            return 0.95
    
    # Compare last names
    if t1 and t2:
        last1 = t1[-1]
        last2 = t2[-1]
        if last1 == last2:
            # Last names match exactly
            if len(t1) == len(t2):
                # Same number of tokens, compare first names
                if len(t1) == 2:
                    sim = 1.0 - levenshtein_distance(t1[0], t2[0]) / max(len(t1[0]), len(t2[0]))
                    return sim * 0.85
                return 0.9
            elif len(t1) == 1 and len(t2) == 2:
                # Payment has first name too
                sim = 1.0 - levenshtein_distance(t1[0], t2[0]) / max(len(t1[0]), len(t2[0]))
                return sim * 0.8
            elif len(t1) == 2 and len(t2) == 1:
                sim = 1.0 - levenshtein_distance(t1[0], t2[0]) / max(len(t1[0]), len(t2[0]))
                return sim * 0.8
        else:
            # Last names don't match exactly, check similarity
            if len(last1) > 2 and len(last2) > 2:
                sim = 1.0 - levenshtein_distance(last1, last2) / max(len(last1), len(last2))
                if sim > 0.7:
                    return sim * 0.7
    
    return 0.0


def name_matches(member_name, payment_name):
    """Check if a payment sender/reference name matches a member name.
    Returns a similarity score (0 to 1) or 0 if no match."""
    if not payment_name or not member_name:
        return 0.0
    
    sim = name_similarity(member_name, payment_name)
    return sim


def extract_member_id(reference):
    """Extract a member ID from the reference text."""
    match = re.search(r'M\d+', reference)
    if match:
        return match.group()
    return None


def is_family_payment(reference):
    """Check if a payment reference indicates a family payment."""
    ref_lower = reference.lower()
    family_patterns = [
        r'familie\s+',
        r'beiträge\s+fam\.',
    ]
    for pattern in family_patterns:
        if re.search(pattern, ref_lower):
            return True
    return False


def extract_family_name(reference):
    """Extract the family name from a family payment reference."""
    ref_lower = reference.lower()
    # Try multiple patterns for family name extraction
    patterns = [
        r'familie\s+([a-zäöüß]+)',      # "Familie X"
        r'beiträge\s+fam\.\s+([a-zäöüß]+)',  # "Beiträge Fam. X"
        r'beiträge\s+familie\s+([a-zäöüß]+)',  # "Beiträge Familie X"
    ]
    for pattern in patterns:
        match = re.search(pattern, ref_lower)
        if match:
            return normalize_name(match.group(1))
    return None


def find_family_by_name(members_by_family, family_name):
    """Find a family_id that matches the given family name."""
    for family_id, family_members in members_by_family.items():
        if family_members:
            # Get the last name of the first member as the family name
            first_member = family_members[0]
            mname = normalize_name(first_member["name"])
            last_name = mname.split()[-1] if mname.split() else ""
            if last_name == family_name:
                return family_id
    return None


def find_member_by_name(members_list, sender_name):
    """Find the best matching member for the sender name."""
    best_match = None
    best_score = 0.0
    
    for member in members_list:
        score = name_matches(member["name"], sender_name)
        if score > best_score:
            best_score = score
            best_match = member
    
    # Only return a match if the score is above threshold
    if best_score > 0.5:
        return best_match
    return None


def process_members(members_file):
    """Parse the members CSV file."""
    members = []
    with open(members_file, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            members.append(row)
    return members


def process_bank(bank_file):
    """Parse the bank CSV file."""
    payments = []
    with open(bank_file, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            payments.append(row)
    return payments


def calculate_owed(members_file, bank_file, output_dir):
    """Main calculation logic."""
    members = process_members(members_file)
    payments = process_bank(bank_file)
    
    # Index members
    members_by_id = {m["member_id"]: m for m in members}
    
    # Index family members
    members_by_family = defaultdict(list)
    for m in members:
        if m["family_id"]:
            members_by_family[m["family_id"]].append(m)
    
    # Calculate individual dues
    individual_due = {}
    for m in members:
        individual_due[m["member_id"]] = get_due(m)
    
    # Calculate family cap
    family_cap = {}
    for fid, fam_members in members_by_family.items():
        total_due = sum(individual_due[mm["member_id"]] for mm in fam_members)
        family_cap[fid] = min(total_due, 260)
    
    # Track payments per member and family
    member_payments = defaultdict(float)  # member_id -> total paid
    family_payments = defaultdict(float)  # family_id -> total paid
    
    # Match payments - use a set to track matched payments
    matched_indices = set()
    
    for i, payment in enumerate(payments):
        amount = float(payment["amount"])
        mid = extract_member_id(payment["reference"])
        
        # Priority 1: match by member_id in reference
        if mid and mid in members_by_id:
            member_payments[mid] += amount
            matched_indices.add(i)
            continue
        
        # Priority 2: match by family name (Familie X or Fam. X)
        if is_family_payment(payment["reference"]):
            family_name = extract_family_name(payment["reference"])
            if family_name:
                fid = find_family_by_name(members_by_family, family_name)
                if fid:
                    family_payments[fid] += amount
                    matched_indices.add(i)
                    continue
        
        # Priority 3: match by name (only if not already matched)
        if i not in matched_indices:
            member = find_member_by_name(members, payment["sender"])
            if member:
                member_payments[member["member_id"]] += amount
                matched_indices.add(i)
                continue
    
    # Calculate owed amounts
    owed = {}
    
    for m in members:
        mid = m["member_id"]
        due = individual_due[mid]
        if due == 0:
            continue
        
        fid = m["family_id"]
        
        if fid and fid in members_by_family:
            # Family member
            family_total_due = family_cap[fid]
            family_paid = family_payments.get(fid, 0)
            
            # Individual payments for this member
            ind_paid = member_payments.get(mid, 0)
            
            # Total payments for this family
            total_paid = family_paid + ind_paid
            
            # Distribute the unpaid family amount proportionally
            remaining_family = max(0, family_total_due - total_paid)
            total_individual_due = sum(
                individual_due[mm["member_id"]] 
                for mm in members_by_family[fid]
            )
            
            if total_individual_due > 0:
                share = remaining_family / total_individual_due * individual_due[mid]
            else:
                share = 0
            
            member_owed = max(0, share)
        else:
            # Non-family member
            ind_paid = member_payments.get(mid, 0)
            member_owed = max(0, due - ind_paid)
        
        if member_owed > 0.005:  # Small threshold for floating point
            owed[mid] = round(member_owed, 2)
    
    # Write owed.csv
    os.makedirs(output_dir, exist_ok=True)
    owed_file = os.path.join(output_dir, "owed.csv")
    with open(owed_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["member_id", "amount"])
        for mid in sorted(owed.keys()):
            writer.writerow([mid, f"{owed[mid]:.2f}"])
    
    return owed


def main():
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} <members.csv> <bank.csv> <output_dir>", file=sys.stderr)
        sys.exit(1)
    
    members_file = sys.argv[1]
    bank_file = sys.argv[2]
    output_dir = sys.argv[3]
    
    owed = calculate_owed(members_file, bank_file, output_dir)
    print(f"Calculated owed for {len(owed)} members")


if __name__ == "__main__":
    main()
