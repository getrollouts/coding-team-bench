"""Direct debit processing for the club administration system.

Implements T11:
- R-80: Identify active mandates
- R-81: Collect for members with active mandate and amount > 0
- R-82: Determine sequence type
- F-50: Generate pain008.xml
- F-51: Generate collections.csv
"""

from typing import List, Dict, Any, Optional, Set


def _is_mandate_active(mandate, members, today, collection_date):
    """Check if a mandate is active per R-80."""
    if mandate.get('status', '') != 'active':
        return False
    signed = mandate.get('signed', '')
    if not signed or signed > today:
        return False
    member_id = mandate.get('member_id', '')
    member = None
    for m in members:
        if m.get('member_id') == member_id:
            member = m
            break
    if member is None:
        return False
    left = member.get('left', '')
    if left and left < collection_date:
        return False
    return True


def process_direct_debit(members, mandates, owed, collections_prev, config, returned_members=None):
    """Process direct debit collections.

    R-80: Identify active mandates.
    R-81: Collect for members with active mandate and amount > 0.
    R-82: Determine sequence type.

    Args:
        members: List of current member dictionaries.
        mandates: List of mandate dictionaries.
        owed: List of owed dictionaries.
        collections_prev: List of previous collections.
        config: Configuration dictionary.
        returned_members: Set of member_ids who were returned in this run (R-48).

    Returns:
        A tuple of (collections, pain008_content).
        pain008_content is None if there is nothing to collect.
    """
    today = config.get('today', '')
    collection_date = config.get('collection_date', '')
    creditor = config.get('creditor', {})
    year = config.get('year', '')

    # Handle returned members - these members must NOT be collected (R-81)
    if returned_members is None:
        returned_members = set()

    # Build owed lookup: member_id -> amount
    owed_map = {}
    for o in owed:
        mid = o.get('member_id', '')
        try:
            amount = float(o.get('amount', 0))
        except (ValueError, TypeError):
            amount = 0.0
        if amount > 0:
            owed_map[mid] = amount

    # Build collections_prev lookup: mandate_id -> bool
    collections_prev_set = set()
    for c in collections_prev:
        mid = c.get('mandate_id', '')
        if mid:
            collections_prev_set.add(mid)

    # Find active mandates, selecting best one per member
    active_mandates = {}  # member_id -> best mandate
    for mandate in mandates:
        if not _is_mandate_active(mandate, members, today, collection_date):
            continue
        member_id = mandate.get('member_id', '')
        mandate_id = mandate.get('mandate_id', '')
        signed = mandate.get('signed', '')
        if member_id not in active_mandates:
            active_mandates[member_id] = mandate
        else:
            existing = active_mandates[member_id]
            existing_signed = existing.get('signed', '')
            existing_mandate_id = existing.get('mandate_id', '')
            if signed > existing_signed:
                active_mandates[member_id] = mandate
            elif signed == existing_signed and mandate_id > existing_mandate_id:
                active_mandates[member_id] = mandate

    collections = []
    for member_id in sorted(active_mandates.keys()):
        # R-81: Do not collect members who were returned in this run
        if member_id in returned_members:
            continue
        if member_id not in owed_map:
            continue
        mandate = active_mandates[member_id]
        amount = owed_map[member_id]
        mandate_id = mandate.get('mandate_id', '')
        if mandate_id in collections_prev_set:
            sequence = 'RCUR'
        else:
            sequence = 'FRST'
        collections.append({
            'mandate_id': mandate_id,
            'member_id': member_id,
            'sequence': sequence,
            'amount': f"{amount:.2f}"
        })

    # Generate pain008 XML
    pain008 = None
    if collections:
        pain008 = generate_pain008(collections, mandates, members, config)

    return collections, pain008


def generate_pain008(collections, mandates, members, config):
    """Generate a pain.008.001.08 XML file for direct debit.

    Args:
        collections: List of collection dictionaries.
        mandates: List of mandate dictionaries.
        members: List of member dictionaries.
        config: Configuration dictionary.

    Returns:
        The XML content as a string.
    """
    creditor = config.get('creditor', {})
    today = config.get('today', '')
    collection_date = config.get('collection_date', '')
    year = config.get('year', '')

    # Build member lookup
    member_map = {}
    for m in members:
        member_map[m.get('member_id', '')] = m

    # Build mandate lookup by mandate_id
    mandate_map = {}
    for md in mandates:
        mid = md.get('mandate_id', '')
        mandate_map[mid] = md

    # Group by sequence type, keep sorted by member_id
    frst = sorted([c for c in collections if c['sequence'] == 'FRST'],
                  key=lambda c: c['member_id'])
    rcur = sorted([c for c in collections if c['sequence'] == 'RCUR'],
                 key=lambda c: c['member_id'])

    nb_of_txs = len(collections)
    ctrl_sum = sum(float(c['amount']) for c in collections)
    creditor_name = creditor.get('name', '')
    creditor_iban = creditor.get('iban', '')
    creditor_id = creditor.get('creditor_id', '')

    lines = []
    lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    lines.append('<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08">')
    lines.append('  <CstmrDrctDbtInitn>')
    lines.append('    <GrpHdr>')
    lines.append(f'      <MsgId>DD-{year}-{collection_date}</MsgId>')
    lines.append(f'      <CreDtTm>{today}T00:00:00</CreDtTm>')
    lines.append(f'      <NbOfTxs>{nb_of_txs}</NbOfTxs>')
    lines.append(f'      <CtrlSum>{ctrl_sum:.2f}</CtrlSum>')
    lines.append('      <InitgPty>')
    lines.append(f'        <Nm>{creditor_name}</Nm>')
    lines.append('      </InitgPty>')
    lines.append('    </GrpHdr>')

    # FRST first, then RCUR
    for seq_tp, seq_collections in [('FRST', frst), ('RCUR', rcur)]:
        if not seq_collections:
            continue
        seq_sum = sum(float(c['amount']) for c in seq_collections)
        seq_count = len(seq_collections)

        lines.append('    <PmtInf>')
        lines.append(f'      <PmtInfId>DD-{year}-{seq_tp}</PmtInfId>')
        lines.append(f'      <PmtMtd>DD</PmtMtd>')
        lines.append(f'      <NbOfTxs>{seq_count}</NbOfTxs>')
        lines.append(f'      <CtrlSum>{seq_sum:.2f}</CtrlSum>')
        lines.append('      <PmtTpInf>')
        lines.append('        <SvcLvl>')
        lines.append('          <Cd>SEPA</Cd>')
        lines.append('        </SvcLvl>')
        lines.append('        <LclInstrm>')
        lines.append('          <Cd>CORE</Cd>')
        lines.append('        </LclInstrm>')
        lines.append(f'        <SeqTp>{seq_tp}</SeqTp>')
        lines.append('      </PmtTpInf>')
        lines.append(f'      <ReqdColltnDt>{collection_date}</ReqdColltnDt>')
        lines.append('      <Cdtr>')
        lines.append(f'        <Nm>{creditor_name}</Nm>')
        lines.append('      </Cdtr>')
        lines.append('      <CdtrAcct>')
        lines.append('        <Id>')
        lines.append(f'          <IBAN>{creditor_iban}</IBAN>')
        lines.append('        </Id>')
        lines.append('      </CdtrAcct>')
        lines.append('      <CdtrSchmeId>')
        lines.append('        <Id>')
        lines.append('          <PrvtId>')
        lines.append('            <Othr>')
        lines.append(f'              <Id>{creditor_id}</Id>')
        lines.append('            </Othr>')
        lines.append('          </PrvtId>')
        lines.append('        </Id>')
        lines.append('      </CdtrSchmeId>')

        for c in seq_collections:
            member_id = c['member_id']
            mandate_id = c['mandate_id']
            amount = c['amount']
            member = member_map.get(member_id, {})
            first_name = member.get('first_name', '')
            last_name = member.get('last_name', '')
            debtor_name = f"{first_name} {last_name}"

            # Get mandate IBAN
            mandate = mandate_map.get(mandate_id, {})
            mandate_iban = mandate.get('iban', member.get('iban', ''))

            # DtOfSgntr: use the signed date from mandate
            dt_of_sgntr = mandate.get('signed', collection_date)

            lines.append('      <DrctDbtTxInf>')
            lines.append('        <PmtId>')
            lines.append(f'          <EndToEndId>{member_id}-{year}</EndToEndId>')
            lines.append('        </PmtId>')
            lines.append(f'        <InstdAmt Ccy="CHF">{amount}</InstdAmt>')
            lines.append('        <DrctDbtTx>')
            lines.append('          <MndtRltdInf>')
            lines.append(f'            <MndtId>{mandate_id}</MndtId>')
            lines.append(f'            <DtOfSgntr>{dt_of_sgntr}</DtOfSgntr>')
            lines.append('          </MndtRltdInf>')
            lines.append('        </DrctDbtTx>')
            lines.append('        <Dbtr>')
            lines.append(f'          <Nm>{debtor_name}</Nm>')
            lines.append('        </Dbtr>')
            lines.append('        <DbtrAcct>')
            lines.append('          <Id>')
            lines.append(f'            <IBAN>{mandate_iban}</IBAN>')
            lines.append('          </Id>')
            lines.append('        </DbtrAcct>')
            lines.append('      </DrctDbtTxInf>')

        lines.append('    </PmtInf>')

    lines.append('  </CstmrDrctDbtInitn>')
    lines.append('</Document>')

    return '\n'.join(lines) + '\n'
