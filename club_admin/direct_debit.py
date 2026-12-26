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

import pandas as pd
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from club_admin.datatypes import CollectionRecord
from club_admin.io import write_csv_file, write_xml_file


def _round2(value: float) -> float:
    """Round a value to 2 decimal places using half-up rounding."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def process_direct_debit(data: dict) -> list[CollectionRecord]:
    """Process direct debit per R-80 to R-82."""
    config = data.get('config', {})
    year = config.get('year', 2026)
    today_str = config.get('today', f'{year}-12-15')
    collection_date_str = config.get('collection_date', f'{year+1}-01-15')
    
    today = date.fromisoformat(today_str)
    collection_date = date.fromisoformat(collection_date_str)
    
    mandates_df = data.get('mandates', pd.DataFrame())
    collections_prev_df = data.get('collections_prev', pd.DataFrame())
    members_current = data.get('members_current', [])
    open_items = data.get('open_items', [])
    allocations = data.get('allocations', [])
    
    # Find members who had payments returned (R-48)
    returned_members = set()
    if allocations:
        for alloc in allocations:
            if alloc.get('rule') == 'R-48':
                returned_members.add(alloc.get('member_id', ''))
    
    # Find members with active mandates (R-80)
    active_mandates = {}
    if isinstance(mandates_df, pd.DataFrame) and not mandates_df.empty:
        for _, row in mandates_df.iterrows():
            status = str(row.get('status', '')).strip()
            if status != 'active':
                continue
            signed_str = str(row.get('signed', '')).strip()
            if not signed_str:
                continue
            try:
                signed_date = date.fromisoformat(signed_str)
            except (ValueError, TypeError):
                continue
            if signed_date > today:
                continue
            
            member_id = str(row.get('member_id', '')).strip()
            mandate_id = str(row.get('mandate_id', '')).strip()
            if not member_id or not mandate_id:
                continue
            
            # Check if member has left before collection_date
            if member_id not in active_mandates:
                active_mandates[member_id] = {
                    'mandate_id': mandate_id,
                    'signed': signed_date,
                    'iban': str(row.get('iban', '')),
                }
            else:
                # Use the one with latest signed date, then highest mandate_id
                existing = active_mandates[member_id]
                if signed_date > existing['signed'] or (
                    signed_date == existing['signed'] and mandate_id > existing['mandate_id']
                ):
                    active_mandates[member_id] = {
                        'mandate_id': mandate_id,
                        'signed': signed_date,
                        'iban': str(row.get('iban', '')),
                    }
    
    # Build open items per member
    member_open = {}
    for item in open_items:
        if item.amount_open > 0:
            mid = item.member_id
            member_open[mid] = _round2(member_open.get(mid, 0.0) + item.amount_open)
    
    # Build set of collections_prev mandate_ids
    collections_prev_ids = set()
    if isinstance(collections_prev_df, pd.DataFrame) and not collections_prev_df.empty:
        for _, row in collections_prev_df.iterrows():
            mid = str(row.get('mandate_id', '')).strip()
            if mid:
                collections_prev_ids.add(mid)
    
    # Build member lookup
    member_lookup = {}
    if isinstance(members_current, pd.DataFrame) and not members_current.empty:
        for _, row in members_current.iterrows():
            mid = str(row.get('member_id', '')).strip()
            if mid:
                member_lookup[mid] = row
    elif isinstance(members_current, list):
        for m in members_current:
            if hasattr(m, 'member_id'):
                member_lookup[m.member_id] = m
    
    collections = []
    for member_id, mandate_info in sorted(active_mandates.items()):
        # Skip if member was returned
        if member_id in returned_members:
            continue
        
        # Skip if no open amount
        open_amount = member_open.get(member_id, 0.0)
        if open_amount <= 0:
            continue
        
        # Determine sequence type
        sequence = 'RCUR' if mandate_info['mandate_id'] in collections_prev_ids else 'FRST'
        
        collections.append(CollectionRecord(
            mandate_id=mandate_info['mandate_id'],
            member_id=member_id,
            sequence=sequence,
            amount=_round2(open_amount),
            
        ))
    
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
    
    xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.001.001.03">
  <CstmrPmtInitn>
    <GrpId>GROUP001</GrpId>
    <CreDtTm>{today_str}T00:00:00</CreDtTm>
    <NbOfTxs>{len(collections)}</NbOfTxs>
    <CtrlSum>{sum(c.amount for c in collections):.2f}</CtrlSum>
    <InitgPty>
      <Nm>{creditor.get('name', 'SC Example')}</Nm>
    </InitgPty>
    <PmtInf>
      <PmtInfId>INF001</PmtInfId>
      <PmtMtd>DD</PmtMtd>
      <BtchBookg>true</BtchBookg>
      <NbOfTxs>{len(collections)}</NbOfTxs>
      <CtrlSum>{sum(c.amount for c in collections):.2f}</CtrlSum>
      <PmtTpInf>
        <SvcLvl>
          <Cd>SEPA</Cd>
        </SvcLvl>
        <LclInstrm>
          <Cd>CCRD</Cd>
        </LclInstrm>
        <SeqTp>{collections[0].sequence}</SeqTp>
      </PmtTpInf>
      <ReqdColltnDt>{today_str}</ReqdColltnDt>
      <Cdtr>
        <Nm>{creditor.get('name', 'SC Example')}</Nm>
      </Cdtr>
      <CdtrAcct>
        <Id>
          <IBAN>{creditor.get('iban', 'CH00000000000000000')}</IBAN>
        </Id>
      </CdtrAcct>
      <CdtrAgt>
        <FinInstnId>
          <BIC>COBACHZZ80A</BIC>
        </FinInstnId>
      </CdtrAgt>
      <CdtrSchmeId>
        <Id>
          <PrvtId>
            <Id>
              <CdtrSchmeId>{creditor.get('creditor_id', 'CH00ZZZ00000000000')}</CdtrSchmeId>
            </Id>
          </PrvtId>
        </Id>
      </CdtrSchmeId>
"""
    
    for i, col in enumerate(collections, 1):
        xml_content += f"""      <PmtInf>
        <PmtId>
          <EndToEndId>E2E{col.mandate_id}</EndToEndId>
        </PmtId>
        <Amt>
          <InstdAmt Ccy="CHF">{col.amount:.2f}</InstdAmt>
        </Amt>
        <DrctDbtDbtrInf>
          <MndtRltdInf>
            <MndtId>{col.mandate_id}</MndtId>
            <DtOfSgntr>{today_str}</DtOfSgntr>
            <SeqTp>{col.sequence}</SeqTp>
          </MndtRltdInf>
        </DrctDbtDbtrInf>
        <Dbtr>
          <Nm>{col.member_id}</Nm>
        </Dbtr>
        <DbtrAcct>
          <Id>
            <IBAN>{"CH00000000000000000"}</IBAN>
          </Id>
        </DbtrAcct>
        <DbtrAgt>
          <FinInstnId>
            <BIC>COBACHZZ80A</BIC>
          </FinInstnId>
        </DbtrAgt>
      </PmtInf>
"""
    
    xml_content += """    </PmtInf>
  </CstmrPmtInitn>
</Document>
"""
    
    write_xml_file(data['output_dirs']['output_dir'], 'pain008.xml', xml_content)
