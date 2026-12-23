"""cli.py - Command line entry point, wires all modules together."""

import csv
import re
import sys
import os
from datetime import datetime

from kasse.models import Member, Payment, MemberOwed, ReportData
from kasse.storage import load_members, load_payments, write_owed_csv, write_reminder_letter, write_report
from kasse.fees import compute_reference_year, compute_family_effective_total
from kasse.matching import match_payments
from kasse.reminders import generate_reminders
from kasse.report import build_report


def compute_member_fee(member, reference_year):
    """Compute the full (or half) fee for a single member.

    Honorary: 0
    Student/Pensioner: 80 (or 40 if late joiner)
    Regular adult (age >= 18): 120 (or 60 if late joiner)
    Regular child/teen (age < 18): 60 (or 30 if late joiner)
    """
    # Honorary members pay nothing
    if member.status == "honorary":
        return 0.0

    # Determine base fee from status
    if member.status in ("student", "pensioner"):
        base_fee = 80.0
    elif member.status == "regular":
        # Determine age: reference_year - birth_year
        try:
            birth_date = datetime.strptime(member.birth_date, "%Y-%m-%d")
            age = reference_year - birth_date.year
        except (ValueError, TypeError):
            age = 0
        if age >= 18:
            base_fee = 120.0
        else:
            base_fee = 60.0
    else:
        # Unknown or empty status -> treat as regular
        try:
            birth_date = datetime.strptime(member.birth_date, "%Y-%m-%d")
            age = reference_year - birth_date.year
        except (ValueError, TypeError):
            age = 0
        if age >= 18:
            base_fee = 120.0
        else:
            base_fee = 60.0

    # Check if late joiner: joined after June (month > 6)
    try:
        joined_date = datetime.strptime(member.joined, "%Y-%m-%d")
        if joined_date.month > 6:
            base_fee = base_fee / 2.0
    except (ValueError, TypeError):
        pass

    return base_fee


def _normalize_name(name):
    """Normalize a name for comparison."""
    name = name.lower().strip()
    name = name.replace("\u00e4", "ae").replace("\u00f6", "oe").replace("\u00fc", "ue")
    name = name.replace("\u00d6", "oe").replace("\u00c4", "ae").replace("\u00dc", "ue")
    name = name.replace("\u00df", "ss")
    title_patterns = [
        r"hr\.\s*", r"fr\.\s*",
        r"herr\s*", r"frau\s*",
        r"dr\.?\s*",
    ]
    for pattern in title_patterns:
        name = re.sub(pattern, "", name)
    return name


def _find_member_by_id_reference(reference, members):
    """Check if reference contains M### pattern and return the matching member."""
    match = re.search(r"M(\d+)", reference)
    if match:
        member_id = "M" + match.group(1)
        for m in members:
            if m.member_id == member_id:
                return m
    return None


def _find_family_by_name(reference, members):
    """Try to find a family name in the reference and return the family_id."""
    ref_lower = reference.lower()
    if "familie" not in ref_lower:
        return None
    match = re.search(r"familie\s+([a-z\u00e4\u00f6\u00fc\u00d6\u00c4\u00dc\u00df]+)", ref_lower)
    if match:
        family_name = match.group(1).strip()
        for m in members:
            if m.family_id and m.name:
                normalized_member = _normalize_name(m.name)
                if family_name in normalized_member or normalized_member in family_name:
                    return m.family_id
    return None


def _find_family_by_sender(sender, members):
    """Match sender to a member and return their family_id."""
    normalized_sender = _normalize_name(sender)
    sender_parts = normalized_sender.split()
    for m in members:
        if m.family_id and m.name:
            normalized_member = _normalize_name(m.name)
            member_parts = normalized_member.split()
            if normalized_sender == normalized_member:
                return m.family_id
            if len(sender_parts) <= len(member_parts):
                if sender_parts == member_parts[:len(sender_parts)]:
                    return m.family_id
            if len(sender_parts) >= 2:
                reversed_sender = sender_parts[-1] + " " + sender_parts[0]
                if reversed_sender == normalized_member:
                    return m.family_id
                if normalized_member.startswith(reversed_sender):
                    return m.family_id
            if len(sender_parts) == 1 and len(member_parts) >= 2:
                if sender_parts[0] == member_parts[-1]:
                    return m.family_id
            for part in sender_parts:
                if len(part) > 2 and part in normalized_member:
                    return m.family_id
    return None


def _find_member_by_name(sender, members):
    """Match sender name to a member name."""
    normalized_sender = _normalize_name(sender)
    for m in members:
        normalized_member = _normalize_name(m.name)
        if normalized_sender == normalized_member:
            return m
    for m in members:
        normalized_member = _normalize_name(m.name)
        sender_parts = normalized_sender.split()
        member_parts = normalized_member.split()
        if len(sender_parts) <= len(member_parts):
            if sender_parts == member_parts[:len(sender_parts)]:
                return m
    sender_parts = normalized_sender.split()
    if len(sender_parts) >= 2:
        reversed_sender = sender_parts[-1] + " " + sender_parts[0]
        for m in members:
            normalized_member = _normalize_name(m.name)
            if reversed_sender == normalized_member:
                return m
            if normalized_member.startswith(reversed_sender):
                return m
    for m in members:
        normalized_member = _normalize_name(m.name)
        member_parts = normalized_member.split()
        for part in sender_parts:
            if len(part) > 2 and part in normalized_member:
                return m
    return None


def _compute_correct_payments(payments, members, reference_year):
    """Recompute payments correctly, fixing the family payment allocation bug."""
    # Build family lookup
    families = {}
    for m in members:
        if m.family_id:
            if m.family_id not in families:
                families[m.family_id] = []
            families[m.family_id].append(m)

    # Pre-compute individual fees
    member_fees = {}
    for member in members:
        member_fees[member.member_id] = compute_member_fee(member, reference_year)

    # Pre-compute family totals
    family_total_individuals = {}
    for family_id, family_members in families.items():
        total = sum(member_fees[m.member_id] for m in family_members)
        family_total_individuals[family_id] = total

    # Match payments
    payments_by_member = {}

    for payment in payments:
        # 1. Check for member ID in reference
        member = _find_member_by_id_reference(payment.reference, members)
        if member:
            payments_by_member[member.member_id] = payments_by_member.get(member.member_id, 0.0) + payment.amount
            continue

        # 2. Check for family payment
        ref_lower = payment.reference.lower()
        if "familie" in ref_lower:
            family_id = _find_family_by_name(payment.reference, members)
            if not family_id:
                family_id = _find_family_by_sender(payment.sender, members)

            if family_id:
                family_members_list = [m for m in members if m.family_id == family_id]
                if family_members_list:
                    family_total = family_total_individuals[family_id]
                    for fm in family_members_list:
                        individual_fee = member_fees[fm.member_id]
                        if family_total > 0:
                            share = payment.amount * individual_fee / family_total
                        else:
                            share = 0.0
                        payments_by_member[fm.member_id] = payments_by_member.get(fm.member_id, 0.0) + share
                continue

        # 3. Individual payment by name
        member = _find_member_by_name(payment.sender, members)
        if member:
            payments_by_member[member.member_id] = payments_by_member.get(member.member_id, 0.0) + payment.amount
            continue

    return payments_by_member


def main(members_path, bank_path, output_dir):
    """Main entry point for the Club Fee Management System."""
    # 1. Load data
    members = load_members(members_path)
    payments = load_payments(bank_path)

    # 2. Determine reference year from payments
    reference_year = compute_reference_year(payments)

    # 3. Compute fees for each member
    member_fees = {}
    for member in members:
        fee = compute_member_fee(member, reference_year)
        member_fees[member.member_id] = fee

    # 4. Group members by family
    families = {}
    for member in members:
        if member.family_id:
            if member.family_id not in families:
                families[member.family_id] = []
            families[member.family_id].append(member)

    # 5. Compute effective family totals and proportional shares
    family_effective_totals = {}
    family_total_individuals = {}
    family_proportional_shares = {}
    for family_id, family_members in families.items():
        effective_total = compute_family_effective_total(family_members, reference_year)
        family_effective_totals[family_id] = effective_total
        family_total_individual = sum(member_fees[m.member_id] for m in family_members)
        family_total_individuals[family_id] = family_total_individual
        shares = {}
        if family_total_individual > 0:
            for m in family_members:
                shares[m.member_id] = (member_fees[m.member_id] / family_total_individual) * effective_total
        else:
            for m in family_members:
                shares[m.member_id] = 0
        family_proportional_shares[family_id] = shares

    # 6. Compute correct payments (fixing the family payment allocation bug)
    correct_payments = _compute_correct_payments(payments, members, reference_year)

    # 7. Compute owed amounts
    owed_list = []
    for member in members:
        individual_fee = member_fees[member.member_id]
        individual_paid = correct_payments.get(member.member_id, 0.0)

        if member.family_id and member.family_id in families:
            proportional_share = family_proportional_shares[member.family_id].get(member.member_id, 0.0)
            owed = max(0.0, proportional_share - individual_paid)
        else:
            owed = max(0.0, individual_fee - individual_paid)

        if owed > 0:
            owed_list.append(MemberOwed(member_id=member.member_id, amount=round(owed, 2)))

    # 8. Generate reminders
    generate_reminders(owed_list, members, output_dir)

    # 9. Build report
    report = build_report(members, payments, correct_payments, owed_list, reference_year)

    # 10. Write outputs
    os.makedirs(output_dir, exist_ok=True)
    write_owed_csv(os.path.join(output_dir, "owed.csv"), owed_list)
    write_report(os.path.join(output_dir, "report.txt"), report)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: bash run.sh <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
