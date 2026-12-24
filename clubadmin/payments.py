"""Payment processing module (T06, T07, T08, T09)."""
from __future__ import annotations
from typing import Optional
from decimal import Decimal
from .data_types import Allocation, OpenItem, round_half_up


# Module-level variables to track state across credit usage
_current_allocations = []
_current_credits = {}


def _sort_key_for_open_item(item):
    """Sort key for open items per R-30."""
    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}
    return (
        item.member_id,
        item.year,
        kind_order.get(item.kind, 99),
        item.date,
        item.event_id,
    )


def use_credits_before_bank(
    credits_prev: list[dict],
    open_items: list[OpenItem],
    year: int,
) -> tuple[list[OpenItem], list[dict]]:
    """Use previous credits to pay open items before bank lines (R-47)."""
    global _current_credits
    # Initialize current credits from credits_prev
    _current_credits = {}
    for c in credits_prev:
        mid = c["member_id"]
        amount = Decimal(str(c["amount"]))
        _current_credits[mid] = _current_credits.get(mid, Decimal("0")) + amount

    sorted_items = sorted(open_items, key=_sort_key_for_open_item)

    credit_allocations = []
    date_str = f"{year}-01-01"

    for mid in sorted(_current_credits.keys()):
        remaining_credit = _current_credits[mid]
        if remaining_credit <= 0:
            continue
        member_items = [item for item in sorted_items if item.member_id == mid]
        for item in member_items:
            if remaining_credit <= 0:
                break
            if item.amount_open <= 0:
                continue
            use = min(remaining_credit, item.amount_open)
            use = round_half_up(use)
            item.amount_open -= use
            item.amount_open = round_half_up(item.amount_open)
            remaining_credit -= use
            remaining_credit = round_half_up(remaining_credit)
            _current_credits[mid] = remaining_credit
            credit_allocations.append({
                "booking_id": "",
                "date": date_str,
                "member_id": mid,
                "item_year": item.year,
                "item_kind": item.kind,
                "rule": "R-47",
                "amount": use,
            })

    return sorted_items, credit_allocations


def process_bank_lines(
    bank_files: list[str],
    camt_files: list[str],
    members: list[dict],
    open_items: list[OpenItem],
    config,
) -> tuple[list[dict], list[OpenItem], list[dict]]:
    """Process bank lines (CSV and CAMT) and apply matching rules (R-40 to R-45)."""
    raise NotImplementedError


def process_returns(
    bank_lines: list[dict],
    allocations: list[dict],
    open_items: list[OpenItem],
    config,
    matched_payments: list[dict],
) -> tuple[list[dict], list[OpenItem], list[dict]]:
    """Process returns (R-48) and update unmatched list."""
    raise NotImplementedError


def use_credits_after_bank(
    credits_prev: list[dict],
    open_items: list[OpenItem],
    today: str,
) -> tuple[list[OpenItem], list[dict]]:
    """Use credits again after bank lines (R-47)."""
    global _current_credits
    # Use module-level allocations to add credits from bank payments
    for alloc in _current_allocations:
        if alloc.get("item_kind") == "credit" and alloc.get("member_id"):
            mid = alloc["member_id"]
            amt = alloc["amount"]
            if isinstance(amt, str):
                amt = Decimal(amt)
            _current_credits[mid] = _current_credits.get(mid, Decimal("0")) + amt

    sorted_items = sorted(open_items, key=_sort_key_for_open_item)

    credit_allocations = []

    for mid in sorted(_current_credits.keys()):
        remaining_credit = _current_credits[mid]
        if remaining_credit <= 0:
            continue
        member_items = [item for item in sorted_items if item.member_id == mid]
        for item in member_items:
            if remaining_credit <= 0:
                break
            if item.amount_open <= 0:
                continue
            use = min(remaining_credit, item.amount_open)
            use = round_half_up(use)
            item.amount_open -= use
            item.amount_open = round_half_up(item.amount_open)
            remaining_credit -= use
            remaining_credit = round_half_up(remaining_credit)
            _current_credits[mid] = remaining_credit
            credit_allocations.append({
                "booking_id": "",
                "date": today,
                "member_id": mid,
                "item_year": item.year,
                "item_kind": item.kind,
                "rule": "R-47",
                "amount": use,
            })

    return sorted_items, credit_allocations


def compute_current_credits(
    credits_prev: list[dict],
    allocations: list[dict],
) -> dict[str, Decimal]:
    """Compute the current credit balance per member."""
    credits = {}
    for c in credits_prev:
        mid = c["member_id"]
        amount = Decimal(str(c["amount"]))
        credits[mid] = credits.get(mid, Decimal("0")) + amount

    for alloc in allocations:
        rule = alloc.get("rule", "")
        item_kind = alloc.get("item_kind", "")
        mid = alloc.get("member_id", "")
        amount = alloc.get("amount", Decimal("0"))
        if isinstance(amount, str):
            amount = Decimal(amount)

        if rule == "R-47" and item_kind != "credit":
            if mid in credits:
                credits[mid] = credits[mid] - amount
        elif item_kind == "credit":
            credits[mid] = credits.get(mid, Decimal("0")) + amount

    return credits


def produce_payment_outputs(
    allocations: list[dict],
    open_items: list[OpenItem],
    credits: list[dict],
) -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    """Produce final payment output files (F-20, F-22, F-23, F-24)."""
    from .data_types import fmt_amount

    def alloc_sort_key(a):
        return (a.get("member_id", ""), a.get("date", ""), a.get("booking_id", ""),
                a.get("item_year", 0), a.get("item_kind", ""), a.get("rule", ""),
                a.get("amount", 0))

    sorted_allocations = sorted(allocations, key=alloc_sort_key)
    allocations_out = sorted_allocations

    current_credits = compute_current_credits(credits, allocations)

    credits_out = []
    for mid in sorted(current_credits.keys()):
        amount = current_credits[mid]
        if amount > 0:
            credits_out.append({
                "member_id": mid,
                "amount": amount,
            })

    owed_map = {}
    for item in open_items:
        if item.amount_open > 0:
            mid = item.member_id
            owed_map[mid] = owed_map.get(mid, Decimal("0")) + item.amount_open

    owed_out = []
    for mid in sorted(owed_map.keys()):
        owed_out.append({
            "member_id": mid,
            "amount": owed_map[mid],
        })

    open_items_out = [item for item in open_items if item.amount_open > 0]
    open_items_out.sort(key=_sort_key_for_open_item)

    return allocations_out, credits_out, owed_out, open_items_out
