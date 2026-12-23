"""
kasse.cli – Command line interface that wires all modules together.
"""
import os
import re
import csv
import unicodedata
from collections import defaultdict
from kasse.models import Member, BankPayment, MemberFee, FamilyInfo
from kasse.storage import load_members, load_bank_payments, write_owed


def normalize_name(name: str) -> str:
    """Normalize a name: lowercase, remove dots, replace German umlauts."""
    name = name.lower()
    name = name.replace(".", "")
    name = name.replace("ä", "a").replace("ö", "o").replace("ü", "u").replace("ß", "s")
    name = name.replace("Ä", "a").replace("Ö", "o").replace("Ü", "u")
    return name


def remove_titles(sender: str) -> str:
    """Remove German titles from sender name and strip dots from parts."""
    titles = {"hr", "herr", "fr", "frl", "dr", "hr.", "fr.", "dr."}
    parts = sender.lower().split()
    filtered = []
    for p in parts:
        p_stripped = p.strip(".")
        if p_stripped in titles:
            continue
        if p_stripped:
            filtered.append(p_stripped)
    return " ".join(filtered)


def _calculate_member_fee(member: Member, fee_year: int) -> float:
    """Calculate the fee for a single member."""
    if member.status == "honorary":
        return 0.0

    if member.status == "pensioner":
        base_fee = 80.0
    elif member.status == "student":
        base_fee = 80.0
    else:
        birth_year = int(member.birth_date.split("-")[0])
        if birth_year < fee_year - 18:
            base_fee = 120.0
        else:
            base_fee = 60.0

    joined_parts = member.joined.split("-")
    joined_year = int(joined_parts[0])
    joined_month = int(joined_parts[1])
    if joined_year == fee_year and joined_month > 6:
        base_fee = round(base_fee / 2.0, 2)

    return base_fee


def calculate_fees(members: list, fee_year: int = 2026) -> dict:
    """Calculate individual and family fees. Returns dict mapping member_id to MemberFee."""
    member_fees = {}
    for m in members:
        fee = _calculate_member_fee(m, fee_year)
        member_fees[m.member_id] = MemberFee(
            member_id=m.member_id,
            individual_fee=fee,
            actual_fee=fee,
            paid=0.0,
            owed=fee,
        )

    # Group by family
    families = defaultdict(list)
    for m in members:
        if m.family_id:
            families[m.family_id].append(m.member_id)

    # Apply family cap
    for family_id, member_ids in families.items():
        total_fee = sum(member_fees[mid].individual_fee for mid in member_ids)
        capped_total = min(total_fee, 260.0)
        if total_fee > 260.0:
            # Apply cap proportionally, adjusting last member to absorb rounding
            cumulative = 0.0
            for i, mid in enumerate(member_ids):
                if i < len(member_ids) - 1:
                    proportion = member_fees[mid].individual_fee / total_fee
                    member_fees[mid].actual_fee = round(capped_total * proportion, 2)
                    cumulative += member_fees[mid].actual_fee
                else:
                    # Last member gets the remainder to ensure exact total
                    member_fees[mid].actual_fee = round(capped_total - cumulative, 2)

    return member_fees


def _is_family_payment(reference: str) -> bool:
    """Check if reference indicates a family payment."""
    ref_lower = reference.lower()
    return "familie" in ref_lower or "fam." in ref_lower


def _extract_member_id(reference: str) -> str:
    """Extract member ID from reference text."""
    match = re.search(r'M(\d+)', reference)
    if match:
        return 'M' + match.group(1)
    return None


def _subsequence_match(a: str, b: str, min_len: int = 3) -> bool:
    """Check if a is a subsequence of b (characters in order)."""
    if len(a) > len(b):
        a, b = b, a
    if len(a) == 0:
        return True
    if len(a) < min_len:
        return False
    # Normalize case
    a = a.lower()
    b = b.lower()
    i = 0
    for ch in b:
        if i < len(a) and ch == a[i]:
            i += 1
    return i == len(a)


def _match_by_name(sender: str, members_by_id: dict, families: dict, family_names: dict) -> Member:
    """Try to match a sender name to a member."""
    sender_clean = remove_titles(sender)
    sender_norm = normalize_name(sender_clean)
    sender_parts = sender_clean.split()

    best_match = None
    best_score = 0

    for member_id, member in members_by_id.items():
        member_norm = normalize_name(member.name)
        member_parts = member.name.split()

        score = _name_match_score(sender_parts, sender_norm, member_parts, member_norm)
        if score > best_score:
            best_score = score
            best_match = member

    return best_match


def _name_match_score(sender_parts, sender_norm, member_parts, member_norm):
    """Calculate a match score between sender and member names."""
    if not sender_parts or not member_parts:
        return 0

    # Full name exact match (after normalization)
    if sender_norm == member_norm:
        return 100

    # Sorted words match (handles reversed names)
    if sorted(sender_norm.split()) == sorted(member_norm.split()):
        return 95

    # Last name exact match
    sender_last = sender_parts[-1] if sender_parts else ""
    member_last = member_parts[-1] if member_parts else ""
    if sender_last.lower() == member_last.lower():
        score = 80
        if len(sender_parts) >= 2 and len(member_parts) >= 2:
            if sender_parts[0].lower() == member_parts[0].lower():
                score = 90
        return score

    # Last name subsequence match (min 3 chars to avoid false positives)
    if _subsequence_match(sender_last, member_last):
        score = 60
        if len(sender_parts) >= 2 and len(member_parts) >= 2:
            if sender_parts[0].lower() == member_parts[0].lower():
                score = 75
        return score

    # Last name sorted chars match (handles transpositions) - compare normalized
    sender_last_norm = normalize_name(sender_last)
    member_last_norm = normalize_name(member_last)
    if sorted(sender_last_norm) == sorted(member_last_norm):
        return 55

    # First name exact match
    if len(sender_parts) >= 1 and len(member_parts) >= 1:
        if sender_parts[0].lower() == member_parts[0].lower():
            return 50

    # First name abbreviation match - only if last name also matches
    if len(sender_parts) >= 1 and len(member_parts) >= 2:
        if len(sender_parts[0]) <= 3 and member_parts[0].lower().startswith(sender_parts[0].lower()):
            # Check if last name also matches
            if sender_last.lower() == member_last.lower():
                return 48
            if _subsequence_match(sender_last, member_last):
                return 46
            if sorted(sender_last_norm) == sorted(member_last_norm):
                return 44
            # No last name match, don't match on first name abbreviation alone
            return 0

    # Sender is contained in member name or vice versa
    if sender_norm in member_norm or member_norm in sender_norm:
        return 40

    return 0


def _match_family_payment(reference: str, families: dict, family_names: dict, members_by_id: dict) -> str:
    """Match a family payment to a family."""
    ref_lower = reference.lower()

    # Extract family name from reference
    family_name_match = re.search(r'(?:familie|fam\.?)\s*([a-zäöüß][a-zäöüß]+)', ref_lower)
    if family_name_match:
        ref_family_name = family_name_match.group(1).strip()
        ref_norm = normalize_name(ref_family_name)
        best_match = None
        best_score = 0

        for fid, mems in families.items():
            for m in mems:
                name_parts = m.name.split()
                if name_parts:
                    last_name = normalize_name(name_parts[-1])
                    score = 0
                    if ref_norm == last_name:
                        score = 100
                    elif _subsequence_match(ref_norm, last_name):
                        score = 70
                    elif _subsequence_match(last_name, ref_norm):
                        score = 65
                    elif sorted(ref_norm) == sorted(last_name):
                        score = 60
                    if score > best_score:
                        best_score = score
                        best_match = fid

        if best_match and best_score >= 60:
            return best_match

    return None


def match_payments(members: list, payments: list, fees: dict) -> dict:
    """Match bank payments to members/families. Returns updated dict of MemberFee."""
    members_by_id = {m.member_id: m for m in members}

    # Group families
    families = defaultdict(list)
    for m in members:
        if m.family_id:
            families[m.family_id].append(m)

    family_names = {}
    for family_id, mems in families.items():
        family_names[family_id] = [normalize_name(m.name) for m in mems]

    # Track payments per member
    individual_paid = defaultdict(float)
    family_paid = defaultdict(float)
    unmatched = []

    # Separate individual and family payments
    individual_payments = []
    family_payments = []

    for p in payments:
        ref = p.reference
        if _is_family_payment(ref):
            family_payments.append(p)
        else:
            individual_payments.append(p)

    # Process individual payments first
    for p in individual_payments:
        matched = False

        # Check for member ID in reference
        member_id_match = _extract_member_id(p.reference)
        if member_id_match and member_id_match in fees:
            individual_paid[member_id_match] += p.amount
            matched = True

        if not matched:
            # Try sender name matching
            matched_member = _match_by_name(p.sender, members_by_id, families, family_names)
            if matched_member:
                individual_paid[matched_member.member_id] += p.amount
                matched = True

        if not matched:
            unmatched.append(p)

    # Process family payments
    for p in family_payments:
        matched_family = _match_family_payment(p.reference, families, family_names, members_by_id)
        if matched_family:
            family_paid[matched_family] += p.amount
        else:
            unmatched.append(p)

    # Apply family payments proportionally to family members
    for fid, amount in family_paid.items():
        if fid in families:
            member_ids = [m.member_id for m in families[fid]]
            total_individual_fee = sum(fees[mid].individual_fee for mid in member_ids)
            if total_individual_fee > 0:
                cumulative = 0.0
                for i, mid in enumerate(member_ids):
                    if i < len(member_ids) - 1:
                        proportion = fees[mid].individual_fee / total_individual_fee
                        share = round(amount * proportion, 2)
                        individual_paid[mid] += share
                        cumulative += share
                    else:
                        # Last member gets the remainder
                        share = round(amount - cumulative, 2)
                        individual_paid[mid] += share

    # Apply family cap: if family total paid >= family total fee, all members at 0
    for fid, mems in families.items():
        member_ids = [m.member_id for m in mems]
        family_total_fee = min(sum(fees[mid].individual_fee for mid in member_ids), 260.0)
        family_total_paid = sum(individual_paid.get(mid, 0.0) for mid in member_ids)
        if family_total_paid >= family_total_fee - 0.005:  # Allow small floating point tolerance
            for mid in member_ids:
                individual_paid[mid] = fees[mid].actual_fee

    # Calculate final owed amounts
    for m in members:
        mid = m.member_id
        if mid in fees:
            total_paid = individual_paid.get(mid, 0.0)
            fees[mid].paid = total_paid
            fees[mid].owed = round(max(0.0, fees[mid].actual_fee - total_paid), 2)

    return fees


def generate_reminders(owed_data: dict, members: list, output_dir: str) -> list:
    """Generate reminder letter files for members who owe money."""
    members_by_id = {m.member_id: m for m in members}
    generated_files = []

    for member_id, amount in owed_data.items():
        if amount > 0 and member_id in members_by_id:
            member = members_by_id[member_id]
            letter_content = f"Sehr geehrte(r) {member.name},\n\n"
            letter_content += f"Wir möchten Sie daran erinnern, dass Sie noch einen Betrag von {amount:.2f} CHF offen haben.\n\n"
            letter_content += f"Bitte überweisen Sie den Betrag bis spätestens 30 Tagen auf unser Konto.\n\n"
            letter_content += f"Mit freundlichen Grüßen\n"
            letter_content += f"Sportklub Kasse\n"

            letter_path = os.path.join(output_dir, f"reminder_{member_id}.txt")
            with open(letter_path, "w", encoding="utf-8") as f:
                f.write(letter_content)
            generated_files.append(letter_path)

    return generated_files


def generate_report(members: list, payments: list, fees: dict, unmatched_payments: list, output_dir: str) -> None:
    """Generate yearly summary: income per category, still open, unmatched payments."""
    report_path = os.path.join(output_dir, "report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("Jahresbericht 2026\n")
        f.write("=" * 40 + "\n\n")

        f.write("Einnahmen nach Kategorie:\n")
        categories = {"adult": 0.0, "child": 0.0, "student": 0.0, "pensioner": 0.0, "honorary": 0.0}
        for m in members:
            fee = fees.get(m.member_id)
            actual = fee.actual_fee if fee else 0.0
            if m.status == "honorary":
                categories["honorary"] += actual
            elif m.status == "student":
                categories["student"] += actual
            elif m.status == "pensioner":
                categories["pensioner"] += actual
            else:
                birth_year = int(m.birth_date.split("-")[0])
                if birth_year >= 2008:
                    categories["child"] += actual
                else:
                    categories["adult"] += actual

        for cat, amount in categories.items():
            f.write(f"  {cat}: {amount:.2f} CHF\n")

        f.write(f"\nGesamteinnahmen: {sum(categories.values()):.2f} CHF\n\n")

        f.write("Noch offene Beträge:\n")
        total_open = 0.0
        for m in members:
            fee = fees.get(m.member_id)
            if fee and fee.owed > 0:
                f.write(f"  {m.member_id} ({m.name}): {fee.owed:.2f} CHF\n")
                total_open += fee.owed
        f.write(f"\nGesamt offen: {total_open:.2f} CHF\n\n")

        f.write("Nicht zugeordnete Zahlungen:\n")
        for p in unmatched_payments:
            f.write(f"  {p.date}: {p.amount:.2f} CHF von {p.sender} ({p.reference})\n")


def main(members_path: str, bank_path: str, output_dir: str) -> None:
    """Main entry point: load data, calculate fees, match payments, generate outputs, write owed.csv."""
    os.makedirs(output_dir, exist_ok=True)

    members = load_members(members_path)
    payments = load_bank_payments(bank_path)

    fees = calculate_fees(members)
    fees = match_payments(members, payments, fees)

    owed_data = []
    for m in members:
        mid = m.member_id
        if mid in fees and fees[mid].owed > 0:
            owed_data.append((mid, round(fees[mid].owed, 2)))
    write_owed(os.path.join(output_dir, "owed.csv"), owed_data)

    owed_dict = {mid: fees[mid].owed for mid in fees if fees[mid].owed > 0}
    generate_reminders(owed_dict, members, output_dir)
    generate_report(members, payments, fees, [], output_dir)


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 4:
        print(f"Usage: {sys.argv[0]} <members.csv> <bank.csv> <output_dir>", file=sys.stderr)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
