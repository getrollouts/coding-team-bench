"""Open items management (F-24)."""
import csv
import os
from typing import List, Dict
from clubadmin.data_types import Member, Config, FeeRecord, OpenItem


def create_open_items(
    members: List[Member],
    config: Config,
    fee_records: List[FeeRecord],
    open_items_prev: List[Dict[str, str]],
) -> List[OpenItem]:
    """Create open items for all members.

    Args:
        members: List of Member objects.
        config: Program configuration.
        fee_records: List of FeeRecord objects from fee computation.
        open_items_prev: Previous year open items from input.

    Returns:
        List of OpenItem objects.
    """
    open_items = []

    # Build a lookup for member join dates
    member_joined = {}
    for m in members:
        member_joined[m.member_id] = m.joined

    # 1. Add previous year open items from open_items_prev.csv
    #    These are dated 01-01 of their year
    for row in open_items_prev:
        member_id = row["member_id"]
        year = int(row["year"])
        kind = row["kind"]
        amount = float(row["amount"])

        item_date = f"{year}-01-01"

        open_items.append(OpenItem(
            member_id=member_id,
            year=year,
            kind=kind,
            date=item_date,
            amount_original=amount,
            amount_open=amount,
        ))

    # 2. Add fee items for the billed year (from F-10, if fee > 0)
    #    Dated 01-01 of the year or the join date if later
    billed_year = config.year
    for fr in fee_records:
        if fr.fee > 0:
            member_id = fr.member_id
            # Determine the date: 01-01 of the year or join date if later
            join_date = member_joined.get(member_id, "")
            if join_date and join_date > f"{billed_year}-01-01":
                item_date = join_date
            else:
                item_date = f"{billed_year}-01-01"

            open_items.append(OpenItem(
                member_id=member_id,
                year=billed_year,
                kind="fee",
                date=item_date,
                amount_original=fr.fee,
                amount_open=fr.fee,
            ))

    # 3. Sort items according to R-30 order within each member:
    #    - older year first
    #    - within a year: fee, event, return_fee, reminder_fee
    #    - then by date
    #    - then by event_id
    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3}

    def sort_key(item):
        ko = kind_order.get(item.kind, 99)
        event_id = item.event_id if item.event_id is not None else ""
        return (item.member_id, item.year, ko, item.date, event_id)

    open_items.sort(key=sort_key)

    return open_items


def write_open_items(
    open_items: List[OpenItem],
    output_dir: str,
) -> None:
    """Write open_items.csv to output_dir.

    Args:
        open_items: List of OpenItem objects.
        output_dir: Path to the output directory.
    """
    output_path = os.path.join(output_dir, "open_items.csv")
    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["member_id", "year", "kind", "date",
                         "amount_original", "amount_open"])
        for item in open_items:
            # Only include items with amount_open > 0
            if item.amount_open > 0:
                writer.writerow([
                    item.member_id,
                    item.year,
                    item.kind,
                    item.date,
                    f"{item.amount_original:.2f}",
                    f"{item.amount_open:.2f}",
                ])
