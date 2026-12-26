#!/usr/bin/env python3
"""T10: Direct debit: mandate checking, collection, and pain.008 XML generation.

Implements:
- R-80: Active mandate
- R-81: Collection
- R-82: Sequence type
- F-50: pain008.xml
- F-51: collections.csv
"""

from __future__ import annotations

import math
import pandas as pd
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from collections import defaultdict

from club_admin.datatypes import CollectionRecord
from club_admin.io import write_csv_file, write_text_file


def _round2(value: float) -> float:
    """Round a value to 2 decimal places using half-up rounding."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def _safe_str(val) -> str:
    """Convert a value to string, handling NaN and None."""
    if val is None:
        return ''
    if isinstance(val, float) and math.isnan(val):
        return ''
    return str(val).strip()


def _get_field(obj, field_name: str, default='') -> str:
    """Get a field from an object (dict or dataclass), handling both."""
    if isinstance(obj, dict):
        return _safe_str(obj.get(field_name, default))
    else:
        return _safe_str(getattr(obj, field_name, default))


def _get_member_owed_from_open_items(open_items: list) -> dict[str, float]:
    """Compute total owed amount per member from open_items.

    Sum amount_open for each member_id across all open items.
    """
    member_owed = defaultdict(float)
    for item in open_items:
        if isinstance(item, dict):
            member_id = item.get('member_id', '')
            amount_open = float(item.get('amount_open', 0))
        else:
            member_id = getattr(item, 'member_id', '')
            amount_open = float(getattr(item, 'amount_open', 0))
        if member_id:
            member_owed[member_id] += amount_open
    # Round each member's total
    return {k: _round2(v) for k, v in member_owed.items()}


def _get_member_owed_from_owed_df(owed_df: pd.DataFrame) -> dict[str, float]:
    """Compute total owed amount per member from owed DataFrame (F-23 format).

    Each row has member_id and amount.
    """
    member_owed = {}
    if isinstance(owed_df, pd.DataFrame) and not owed_df.empty:
        for _, row in owed_df.iterrows():
            mid = _safe_str(row.get('member_id', ''))
            amt = float(row.get('amount', 0))
            if mid and amt > 0:
                member_owed[mid] = _round2(amt)
    return member_owed


def _get_returned_members(allocations: list) -> set[str]:
    """Find members who were in a returned payment (R-48).

    R-48 allocations have rule='R-48'. The member_id field tells us
    which member the return fee was added for.
    """
    returned_members = set()
    if not allocations:
        return returned_members

    for alloc in allocations:
        if isinstance(alloc, dict):
            rule = alloc.get('rule', '')
            if rule == 'R-48':
                member_id = alloc.get('member_id', '')
                if member_id:
                    returned_members.add(member_id)
        else:
            if hasattr(alloc, 'rule') and alloc.rule == 'R-48':
                member_id = getattr(alloc, 'member_id', '')
                if member_id:
                    returned_members.add(member_id)
    return returned_members


def _build_member_lookup(members_current) -> dict:
    """Build a member lookup dict from members_current (list or DataFrame)."""
    member_lookup = {}
    if members_current is None:
        return member_lookup

    if isinstance(members_current, pd.DataFrame):
        if members_current.empty:
            return member_lookup
        for _, row in members_current.iterrows():
            mid = _safe_str(row.get('member_id', ''))
            if mid:
                member_lookup[mid] = row
    elif isinstance(members_current, list):
        for row in members_current:
            if isinstance(row, dict):
                mid = _safe_str(row.get('member_id', ''))
                if mid:
                    member_lookup[mid] = row
            elif hasattr(row, 'member_id'):
                mid = _safe_str(getattr(row, 'member_id', ''))
                if mid:
                    member_lookup[mid] = row
    return member_lookup


def _get_row_field(row, field_name: str, default='') -> str:
    """Get a field from a row (dict or dataclass)."""
    if isinstance(row, dict):
        return _safe_str(row.get(field_name, default))
    else:
        return _safe_str(getattr(row, field_name, default))


def process_direct_debit(data: dict) -> list[CollectionRecord]:
    """Process direct debit per R-80 to R-82.

    Returns a list of CollectionRecord sorted by member_id (R-02).
    """
    config = data.get('config', {})
    year = config.get('year', 2026)
    today_str = config.get('today', f'{year}-12-15')
    collection_date_str = config.get('collection_date', f'{year+1}-01-15')

    today = date.fromisoformat(today_str)
    collection_date = date.fromisoformat(collection_date_str)

    mandates_df = data.get('mandates', pd.DataFrame())
    collections_prev_df = data.get('collections_prev', pd.DataFrame())
    members_current = data.get('members_current', None)
    open_items = data.get('open_items', [])
    allocations = data.get('allocations', [])
    owed_df = data.get('owed', pd.DataFrame())

    # Get owed amounts - prefer explicit owed df (from tests), fall back to open_items
    if isinstance(owed_df, pd.DataFrame) and not owed_df.empty:
        member_owed = _get_member_owed_from_owed_df(owed_df)
    else:
        member_owed = _get_member_owed_from_open_items(open_items)

    # Find members who were in a returned payment (R-48)
    returned_members = _get_returned_members(allocations)

    # Build member lookup from members_current (handles both list and DataFrame)
    member_lookup = _build_member_lookup(members_current)

    # Build set of mandate_ids that have previous collections (R-82)
    collections_prev_ids = set()
    if isinstance(collections_prev_df, pd.DataFrame) and not collections_prev_df.empty:
        for _, row in collections_prev_df.iterrows():
            mid = _safe_str(row.get('mandate_id', ''))
            if mid:
                collections_prev_ids.add(mid)

    # Find active mandates per member (R-80)
    active_mandates = {}  # member_id -> mandate_info
    if isinstance(mandates_df, pd.DataFrame) and not mandates_df.empty:
        for _, row in mandates_df.iterrows():
            status = _safe_str(row.get('status', ''))
            if status != 'active':
                continue

            signed_str = _safe_str(row.get('signed', ''))
            if not signed_str:
                continue
            try:
                signed_date = date.fromisoformat(signed_str)
            except (ValueError, TypeError):
                continue
            if signed_date > today:
                continue

            member_id = _safe_str(row.get('member_id', ''))
            mandate_id = _safe_str(row.get('mandate_id', ''))
            if not member_id or not mandate_id:
                continue

            # Check if member has left before collection_date (R-80)
            if member_id in member_lookup:
                left_val = _get_row_field(member_lookup[member_id], 'left', '')
                if left_val and left_val < collection_date_str:
                    continue
            else:
                # Member not found in members_current, skip
                continue

            # Check if this is a better mandate for this member
            # R-80: latest signed (then highest mandate_id)
            if member_id not in active_mandates:
                active_mandates[member_id] = {
                    'mandate_id': mandate_id,
                    'signed': signed_date,
                    'signed_str': signed_str,
                    'iban': _safe_str(row.get('iban', '')),
                }
            else:
                existing = active_mandates[member_id]
                if (signed_date > existing['signed'] or
                    (signed_date == existing['signed'] and mandate_id > existing['mandate_id'])):
                    active_mandates[member_id] = {
                        'mandate_id': mandate_id,
                        'signed': signed_date,
                        'signed_str': signed_str,
                        'iban': _safe_str(row.get('iban', '')),
                    }

    # Build collections (R-81, R-82)
    collections = []
    for member_id in sorted(active_mandates.keys()):
        # Skip if member was returned (R-81)
        if member_id in returned_members:
            continue

        # Skip if no owed amount (R-81)
        open_amount = member_owed.get(member_id, 0.0)
        if open_amount <= 0:
            continue

        mandate_info = active_mandates[member_id]

        # Determine sequence type (R-82)
        sequence = 'RCUR' if mandate_info['mandate_id'] in collections_prev_ids else 'FRST'

        collections.append(CollectionRecord(
            mandate_id=mandate_info['mandate_id'],
            member_id=member_id,
            sequence=sequence,
            amount=_round2(open_amount),
        ))

    # Sort by member_id (R-02)
    collections.sort(key=lambda c: c.member_id)

    data['collections'] = collections
    return collections


def write_collections(data: dict) -> None:
    """Write collections.csv (F-51)."""
    collections = data.get('collections', [])
    output_dir = data['output_dirs']['output_dir']

    if not collections:
        df = pd.DataFrame(columns=['mandate_id', 'member_id', 'sequence', 'amount'])
    else:
        df = pd.DataFrame([
            {
                'mandate_id': c.mandate_id,
                'member_id': c.member_id,
                'sequence': c.sequence,
                'amount': f"{c.amount:.2f}",
            }
            for c in collections
        ])

    write_csv_file(output_dir, 'collections.csv', df)


def write_pain008(data: dict) -> None:
    """Write pain008.xml (F-50)."""
    collections = data.get('collections', [])
    config = data.get('config', {})
    creditor = config.get('creditor', {})

    if not collections:
        return

    today_str = config.get('today', '2026-12-15')
    year = config.get('year', 2026)
    collection_date_str = config.get('collection_date', '2027-01-15')

    creditor_name = creditor.get('name', 'SC Example')
    creditor_iban = creditor.get('iban', '')
    creditor_id = creditor.get('creditor_id', '')

    # Build member lookup for names and IBANs (handles both list and DataFrame)
    members_current = data.get('members_current', None)
    member_lookup = _build_member_lookup(members_current)

    # Build mandate lookup for IBANs and signed dates
    mandates_df = data.get('mandates', pd.DataFrame())
    mandate_lookup = {}
    if isinstance(mandates_df, pd.DataFrame) and not mandates_df.empty:
        for _, row in mandates_df.iterrows():
            mid = _safe_str(row.get('mandate_id', ''))
            if mid:
                mandate_lookup[mid] = row

    # Group collections by sequence type
    frst_collections = []
    rcurl_collections = []
    for c in collections:
        if c.sequence == 'FRST':
            frst_collections.append(c)
        else:
            rcurl_collections.append(c)

    frst_collections.sort(key=lambda c: c.member_id)
    rcurl_collections.sort(key=lambda c: c.member_id)

    total_txs = len(collections)
    ctrl_sum = _round2(sum(c.amount for c in collections))

    xml_lines = []
    xml_lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    xml_lines.append('<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08">')
    xml_lines.append('  <CstmrDrctDbtInitn>')
    xml_lines.append('    <GrpHdr>')
    xml_lines.append(f'      <MsgId>DD-{year}-{collection_date_str}</MsgId>')
    xml_lines.append(f'      <CreDtTm>{today_str}T00:00:00</CreDtTm>')
    xml_lines.append(f'      <NbOfTxs>{total_txs}</NbOfTxs>')
    xml_lines.append(f'      <CtrlSum>{ctrl_sum:.2f}</CtrlSum>')
    xml_lines.append('      <InitgPty>')
    xml_lines.append(f'        <Nm>{creditor_name}</Nm>')
    xml_lines.append('      </InitgPty>')
    xml_lines.append('    </GrpHdr>')

    # Write PmtInf for FRST first
    if frst_collections:
        frst_total = _round2(sum(c.amount for c in frst_collections))
        xml_lines.append('    <PmtInf>')
        xml_lines.append(f'      <PmtInfId>DD-{year}-FRST</PmtInfId>')
        xml_lines.append('      <PmtMtd>DD</PmtMtd>')
        xml_lines.append(f'      <NbOfTxs>{len(frst_collections)}</NbOfTxs>')
        xml_lines.append(f'      <CtrlSum>{frst_total:.2f}</CtrlSum>')
        xml_lines.append('      <PmtTpInf>')
        xml_lines.append('        <SvcLvl>')
        xml_lines.append('          <Cd>SEPA</Cd>')
        xml_lines.append('        </SvcLvl>')
        xml_lines.append('        <LclInstrm>')
        xml_lines.append('          <Cd>CORE</Cd>')
        xml_lines.append('        </LclInstrm>')
        xml_lines.append('        <SeqTp>FRST</SeqTp>')
        xml_lines.append('      </PmtTpInf>')
        xml_lines.append(f'      <ReqdColltnDt>{collection_date_str}</ReqdColltnDt>')
        xml_lines.append('      <Cdtr>')
        xml_lines.append(f'        <Nm>{creditor_name}</Nm>')
        xml_lines.append('      </Cdtr>')
        xml_lines.append('      <CdtrAcct>')
        xml_lines.append('        <Id>')
        xml_lines.append(f'          <IBAN>{creditor_iban}</IBAN>')
        xml_lines.append('        </Id>')
        xml_lines.append('      </CdtrAcct>')
        xml_lines.append('      <CdtrSchmeId>')
        xml_lines.append('        <Id>')
        xml_lines.append('          <PrvtId>')
        xml_lines.append('            <Othr>')
        xml_lines.append(f'              <Id>{creditor_id}</Id>')
        xml_lines.append('            </Othr>')
        xml_lines.append('          </PrvtId>')
        xml_lines.append('        </Id>')
        xml_lines.append('      </CdtrSchmeId>')

        for c in frst_collections:
            _add_tx_inf(xml_lines, c, member_lookup, mandate_lookup, year, today_str)

        xml_lines.append('    </PmtInf>')

    # Write PmtInf for RCUR
    if rcurl_collections:
        rcurl_total = _round2(sum(c.amount for c in rcurl_collections))
        xml_lines.append('    <PmtInf>')
        xml_lines.append(f'      <PmtInfId>DD-{year}-RCUR</PmtInfId>')
        xml_lines.append('      <PmtMtd>DD</PmtMtd>')
        xml_lines.append(f'      <NbOfTxs>{len(rcurl_collections)}</NbOfTxs>')
        xml_lines.append(f'      <CtrlSum>{rcurl_total:.2f}</CtrlSum>')
        xml_lines.append('      <PmtTpInf>')
        xml_lines.append('        <SvcLvl>')
        xml_lines.append('          <Cd>SEPA</Cd>')
        xml_lines.append('        </SvcLvl>')
        xml_lines.append('        <LclInstrm>')
        xml_lines.append('          <Cd>CORE</Cd>')
        xml_lines.append('        </LclInstrm>')
        xml_lines.append('        <SeqTp>RCUR</SeqTp>')
        xml_lines.append('      </PmtTpInf>')
        xml_lines.append(f'      <ReqdColltnDt>{collection_date_str}</ReqdColltnDt>')
        xml_lines.append('      <Cdtr>')
        xml_lines.append(f'        <Nm>{creditor_name}</Nm>')
        xml_lines.append('      </Cdtr>')
        xml_lines.append('      <CdtrAcct>')
        xml_lines.append('        <Id>')
        xml_lines.append(f'          <IBAN>{creditor_iban}</IBAN>')
        xml_lines.append('        </Id>')
        xml_lines.append('      </CdtrAcct>')
        xml_lines.append('      <CdtrSchmeId>')
        xml_lines.append('        <Id>')
        xml_lines.append('          <PrvtId>')
        xml_lines.append('            <Othr>')
        xml_lines.append(f'              <Id>{creditor_id}</Id>')
        xml_lines.append('            </Othr>')
        xml_lines.append('          </PrvtId>')
        xml_lines.append('        </Id>')
        xml_lines.append('      </CdtrSchmeId>')

        for c in rcurl_collections:
            _add_tx_inf(xml_lines, c, member_lookup, mandate_lookup, year, today_str)

        xml_lines.append('    </PmtInf>')

    xml_lines.append('  </CstmrDrctDbtInitn>')
    xml_lines.append('</Document>')

    xml_content = '\n'.join(xml_lines) + '\n'

    output_dir = data['output_dirs']['output_dir']
    write_text_file(output_dir, 'pain008.xml', xml_content)


def _add_tx_inf(xml_lines, col, member_lookup, mandate_lookup, year, today_str):
    """Add a DrctDbtTxInf element to the XML lines."""
    member_id = col.member_id
    mandate_id = col.mandate_id
    amount = col.amount

    # Get member name
    member_name = member_id
    if member_id in member_lookup:
        row = member_lookup[member_id]
        fn = _get_row_field(row, 'first_name', '')
        ln = _get_row_field(row, 'last_name', '')
        if fn or ln:
            member_name = f"{fn} {ln}".strip()

    # Get mandate IBAN
    member_iban = ""
    if mandate_id in mandate_lookup:
        mrow = mandate_lookup[mandate_id]
        member_iban = _get_row_field(mrow, 'iban', '')
    if not member_iban and member_id in member_lookup:
        row = member_lookup[member_id]
        member_iban = _get_row_field(row, 'iban', '')

    # Get signed date from mandate
    dt_of_sgntr = today_str
    if mandate_id in mandate_lookup:
        mrow = mandate_lookup[mandate_id]
        signed_str = _get_row_field(mrow, 'signed', '')
        if signed_str:
            dt_of_sgntr = signed_str

    xml_lines.append('      <DrctDbtTxInf>')
    xml_lines.append('        <PmtId>')
    xml_lines.append(f'          <EndToEndId>{member_id}-{year}</EndToEndId>')
    xml_lines.append('        </PmtId>')
    xml_lines.append(f'        <InstdAmt Ccy="CHF">{amount:.2f}</InstdAmt>')
    xml_lines.append('        <DrctDbtTx>')
    xml_lines.append('          <MndtRltdInf>')
    xml_lines.append(f'            <MndtId>{mandate_id}</MndtId>')
    xml_lines.append(f'            <DtOfSgntr>{dt_of_sgntr}</DtOfSgntr>')
    xml_lines.append('          </MndtRltdInf>')
    xml_lines.append('        </DrctDbtTx>')
    xml_lines.append('        <Dbtr>')
    xml_lines.append(f'          <Nm>{member_name}</Nm>')
    xml_lines.append('        </Dbtr>')
    xml_lines.append('        <DbtrAcct>')
    xml_lines.append('          <Id>')
    xml_lines.append(f'            <IBAN>{member_iban}</IBAN>')
    xml_lines.append('          </Id>')
    xml_lines.append('        </DbtrAcct>')
    xml_lines.append('      </DrctDbtTxInf>')
