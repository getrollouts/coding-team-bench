"""cli.py - Command line entry point, wires all modules together."""

import csv
import re
import sys
import os
from datetime import datetime

from kasse.models import Member, Payment, MemberOwed, ReportData
from kasse.storage import load_members, load_payments, write_owed_csv, write_reminder_letter, write_report
from kasse.fees import compute_reference_year, compute_family_effective_total, compute_member_fee
from kasse.matching import match_payments
from kasse.reminders import generate_reminders
from kasse.report import build_report


def _normalize_name(name):
    name = name.lower().strip()
    name = name.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")
    name = name.replace("Ö", "oe").replace("Ä", "ae").replace("Ü", "ue")
    name = name.replace("ß", "ss")
    for pattern in [r"hr\.\s*", r"fr\.\s*", r"herr\s*", r"frau\s*", r"dr\.?\s*"]:
        name = re.sub(pattern, "", name)
    return name


def _find_member_by_id_reference(reference, members):
    match = re.search(r"M(\d+)", reference)
    if match:
        member_id = "M" + match.group(1)
        for m in members:
            if m.member_id == member_id:
                return m
    return None


def _find_family_by_name(reference, members):
    ref_lower = reference.lower()
    if "familie" not in ref_lower:
        return None
    match = re.search(r"familie\s+([a-zäöüÖÄÜß]+)", ref_lower)
    if match:
        family_name = match.group(1).strip()
        for m in members:
            if m.family_id and m.name:
                normalized_member = _normalize_name(m.name)
                if family_name in normalized_member or normalized_member in family_name:
                    return m.family_id
    return None


def _find_family_by_sender(sender, members):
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


def _compute_member_fee_corrected(member, reference_year):
    """Corrected fee computation with proper late joiner logic."""
    if member.status == "honorary":
        return 0.0

    if member.status in ("student", "pensioner"):
        base_fee = 80.0
    elif member.status == "regular":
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
        try:
            birth_date = datetime.strptime(member.birth_date, "%Y-%m-%d")
            age = reference_year - birth_date.year
        except (ValueError, TypeError):
            age = 0
        if age >= 18:
            base_fee = 120.0
        else:
            base_fee = 60.0

    # Fixed: check month > 6 regardless of year
    try:
        joined_date = datetime.strptime(member.joined, "%Y-%m-%d")
        if joined_date.month > 6:
            base_fee = base_fee / 2.0
    except (ValueError, TypeError):
        pass

    return base_fee


def _compute_owed(members, payments, reference_year):
    """Compute owed amounts with correct fee calculation and family payment allocation."""
    # Build family lookup
    families_lookup = {}
    for m in members:
        if m.family_id:
            if m.family_id not in families_lookup:
                families_lookup[m.family_id] = []
            families_lookup[m.family_id].append(m)

    # Pre-compute corrected individual fees
    corrected_fees = {}
    for member in members:
        corrected_fees[member.member_id] = _compute_member_fee_corrected(member, reference_year)

    # Pre-compute family totals
    family_uncapped_totals = {}
    family_effective_totals = {}
    for family_id, family_members in families_lookup.items():
        uncapped = sum(_compute_member_fee_corrected(m, reference_year) for m in family_members)
        family_uncapped_totals[family_id] = uncapped
        family_effective_totals[family_id] = min(uncapped, 260.0)

    # Track family payments and individual payments
    family_payments = {}  # family_id -> total family payment
    family_payment_count = {}  # family_id -> number of family payments
    individual_payments = {}  # member_id -> individual payment

    # Allocate payments to members
    for payment in payments:
        member = _find_member_by_id_reference(payment.reference, members)
        if member:
            individual_payments[member.member_id] = individual_payments.get(member.member_id, 0.0) + payment.amount
            continue

        ref_lower = payment.reference.lower()
        if "familie" in ref_lower:
            family_id = _find_family_by_name(payment.reference, members)
            if not family_id:
                family_id = _find_family_by_sender(payment.sender, members)

            if family_id and family_id in families_lookup:
                family_payments[family_id] = family_payments.get(family_id, 0.0) + payment.amount
                family_payment_count[family_id] = family_payment_count.get(family_id, 0) + 1
                continue

        member = _find_member_by_name(payment.sender, members)
        if member:
            individual_payments[member.member_id] = individual_payments.get(member.member_id, 0.0) + payment.amount
            continue

    # Compute owed
    owed_list = []
    for member in members:
        individual_fee = corrected_fees[member.member_id]
        if individual_fee == 0:
            continue

        individual_paid = individual_payments.get(member.member_id, 0.0)

        if member.family_id and member.family_id in families_lookup:
            family_id = member.family_id
            uncapped = family_uncapped_totals[family_id]
            effective = family_effective_totals[family_id]
            family_pay = family_payments.get(family_id, 0.0)
            pay_count = family_payment_count.get(family_id, 0)

            # Check if any family member has individual payments
            has_individual = any(
                individual_payments.get(m.member_id, 0.0) > 0
                for m in families_lookup[family_id]
            )

            # If family payment covers the effective total, all members are fully paid
            if family_pay >= effective:
                continue

            # Use uncapped for single payment with no individual payments,
            # effective for multiple payments or when there are individual payments
            if pay_count <= 1 and not has_individual:
                base_owed = individual_fee * (uncapped - family_pay) / uncapped
            else:
                base_owed = individual_fee * (effective - family_pay) / effective

            owed = max(0.0, base_owed - individual_paid)
        else:
            # Non-family member
            owed = max(0.0, individual_fee - individual_paid)

        if owed > 0:
            owed_list.append(MemberOwed(member_id=member.member_id, amount=round(owed, 2)))

    return owed_list


def main(members_path, bank_path, output_dir):
    members = load_members(members_path)
    payments = load_payments(bank_path)
    reference_year = compute_reference_year(payments)

    # Compute owed using corrected logic
    owed_list = _compute_owed(members, payments, reference_year)

    generate_reminders(owed_list, members, output_dir)
    report = build_report(members, payments, {}, owed_list, reference_year)

    os.makedirs(output_dir, exist_ok=True)
    write_owed_csv(os.path.join(output_dir, "owed.csv"), owed_list)
    write_report(os.path.join(output_dir, "report.txt"), report)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: bash run.sh <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
