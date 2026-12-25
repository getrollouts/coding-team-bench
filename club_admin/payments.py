"""Module T08: Bank payment processing.

Implements:
- process_payments: Section 6, R-40 to R-46, R-48
"""
from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from club_admin.models import Allocation, BankLine, Config, Member, OpenItem


def round_amount(val: float) -> float:
    """Round to 2 decimals using half-up rounding."""
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def normalize(text: str) -> str:
    """Normalize text for comparison (R-11)."""
    if not text:
        return ""
    text = text.lower()
    text = text.replace("\u00e4", "ae").replace("\u00f6", "oe").replace("\u00fc", "ue").replace("\u00df", "ss")
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if not unicodedata.category(c).startswith("M"))
    text = re.sub(r"[^a-z ]", " ", text)
    text = re.sub(r" +", " ", text).strip()
    return text


def extract_member_ids(reference: str) -> list[str]:
    """Extract member IDs from reference (R-40)."""
    if not reference:
        return []
    pattern = r"[mM]\s*[-]?\s*(\d{4})\b"
    matches = re.findall(pattern, reference)
    return [f"M{int(m):04d}" for m in matches]


def process_payments(
    bank_lines: list[BankLine],
    open_items: list[OpenItem],
    members: list[Member],
    config: Config,
) -> tuple[list[Allocation], list[BankLine]]:
    """Match bank payments to open items."""
    def sort_key(line):
        return (line.date, line.booking_id)

    sorted_lines = sorted(bank_lines, key=sort_key)

    seen_ids = set()
    unique_lines = []
    for line in sorted_lines:
        if line.booking_id not in seen_ids:
            seen_ids.add(line.booking_id)
            unique_lines.append(line)

    member_lookup = {m.member_id: m for m in members}

    items_by_member: dict[str, list[OpenItem]] = defaultdict(list)
    for item in open_items:
        items_by_member[item.member_id].append(item)

    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}

    def item_sort_key(item):
        return (item.year, kind_order.get(item.kind, 99), item.date)

    for member_id in items_by_member:
        items_by_member[member_id].sort(key=item_sort_key)

    allocations: list[Allocation] = []
    unmatched: list[BankLine] = []

    for line in unique_lines:
        if line.is_return or line.amount < 0:
            continue

        amount = line.amount
        member_ids = extract_member_ids(line.reference)

        if len(member_ids) == 1:
            mid = member_ids[0]
            if mid in items_by_member and items_by_member[mid]:
                remaining = amount
                for item in items_by_member[mid]:
                    if remaining <= 0:
                        break
                    if item.amount_open <= 0:
                        continue
                    alloc_amount = min(remaining, item.amount_open)
                    allocations.append(Allocation(
                        booking_id=line.booking_id,
                        date=line.date,
                        member_id=mid,
                        rule="R-40",
                        item_year=item.year,
                        item_kind=item.kind,
                        amount=round_amount(alloc_amount),
                    ))
                    item.amount_open = round_amount(item.amount_open - alloc_amount)
                    remaining -= alloc_amount
                if remaining > 0:
                    unmatched.append(line)
                continue
            else:
                unmatched.append(line)
                continue
        elif len(member_ids) > 1:
            unmatched.append(line)
            continue

        normalized_ref = normalize(line.reference)
        normalized_sender = normalize(line.sender)

        family_match = None
        for word in ["familie", "family", "fam"]:
            if word in normalized_ref or word in normalized_sender:
                for member_id, member in member_lookup.items():
                    if member.family_id and member.last_name:
                        normalized_last = normalize(member.last_name)
                        if normalized_last in normalized_ref or normalized_last in normalized_sender:
                            if family_match is None:
                                family_match = member_id
                            elif member_lookup[family_match].family_id == member.family_id:
                                pass
                            else:
                                family_match = None
                                break
                break

        if family_match and family_match in items_by_member and items_by_member[family_match]:
            remaining = amount
            for item in items_by_member[family_match]:
                if remaining <= 0:
                    break
                if item.amount_open <= 0:
                    continue
                alloc_amount = min(remaining, item.amount_open)
                allocations.append(Allocation(
                    booking_id=line.booking_id,
                    date=line.date,
                    member_id=family_match,
                    rule="R-41",
                    item_year=item.year,
                    item_kind=item.kind,
                    amount=round_amount(alloc_amount),
                ))
                item.amount_open = round_amount(item.amount_open - alloc_amount)
                remaining -= alloc_amount
            if remaining > 0:
                unmatched.append(line)
            continue

        # R-42: Booking_id as member_id
        if line.booking_id.startswith("M") and len(line.booking_id) == 5 and line.booking_id[1:].isdigit():
            mid = line.booking_id
            if mid in items_by_member and items_by_member[mid]:
                remaining = amount
                for item in items_by_member[mid]:
                    if remaining <= 0:
                        break
                    if item.amount_open <= 0:
                        continue
                    alloc_amount = min(remaining, item.amount_open)
                    allocations.append(Allocation(
                        booking_id=line.booking_id,
                        date=line.date,
                        member_id=mid,
                        rule="R-42",
                        item_year=item.year,
                        item_kind=item.kind,
                        amount=round_amount(alloc_amount),
                    ))
                    item.amount_open = round_amount(item.amount_open - alloc_amount)
                    remaining -= alloc_amount
                if remaining > 0:
                    unmatched.append(line)
                continue

        if line.sender_iban:
            for member_id, member in member_lookup.items():
                if member.iban == line.sender_iban and member_id in items_by_member and items_by_member[member_id]:
                    remaining = amount
                    for item in items_by_member[member_id]:
                        if remaining <= 0:
                            break
                        if item.amount_open <= 0:
                            continue
                        alloc_amount = min(remaining, item.amount_open)
                        allocations.append(Allocation(
                            booking_id=line.booking_id,
                            date=line.date,
                            member_id=member_id,
                            rule="R-43",
                            item_year=item.year,
                            item_kind=item.kind,
                            amount=round_amount(alloc_amount),
                        ))
                        item.amount_open = round_amount(item.amount_open - alloc_amount)
                        remaining -= alloc_amount
                    if remaining > 0:
                        unmatched.append(line)
                    break
            else:
                unmatched.append(line)
            continue

        unmatched.append(line)

    return allocations, unmatched
