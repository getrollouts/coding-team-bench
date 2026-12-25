"""Module T10: Direct debit (SEPA).

Implements:
- collect_direct_debit: Section 9, R-80, R-81, R-82
"""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime

from club_admin.models import Collection, CollectionPrev, Mandate, Member


def collect_direct_debit(
    mandates: list[Mandate],
    collections_prev: list[CollectionPrev],
    owed: dict[str, float],
    returned_members: set[str],
    config: Config,
    members: list[Member],
) -> tuple[list[Collection], str]:
    """Process direct debit collections."""
    collection_date = config.collection_date
    today = config.today
    year = config.year
    creditor = config.creditor

    # Build member lookup
    member_lookup = {m.member_id: m for m in members}

    # Build previous collections by mandate
    prev_collections: set[str] = set()
    for c in collections_prev:
        prev_collections.add(c.mandate_id)

    # Find active mandates (R-80)
    # A mandate with status=active and signed <= today,
    # whose member has not left before collection_date
    active_mandates: list[Mandate] = []
    for m in mandates:
        if m.status != "active":
            continue
        if m.signed > today:
            continue
        member = member_lookup.get(m.member_id)
        if member and member.left and member.left < collection_date:
            continue
        active_mandates.append(m)

    # Group by member_id, keep the one with latest signed (then highest mandate_id)
    member_best_mandate: dict[str, Mandate] = {}
    for m in active_mandates:
        mid = m.member_id
        if mid not in member_best_mandate:
            member_best_mandate[mid] = m
        else:
            existing = member_best_mandate[mid]
            if m.signed > existing.signed or (m.signed == existing.signed and m.mandate_id > existing.mandate_id):
                member_best_mandate[mid] = m

    # Collect for members with active mandate and amount > 0
    collections: list[Collection] = []

    for member_id in sorted(owed.keys()):
        if member_id not in member_best_mandate:
            continue
        if member_id in returned_members:
            continue
        amount = owed.get(member_id, 0)
        if amount <= 0:
            continue

        mandate = member_best_mandate[member_id]

        # R-82: Sequence type
        if mandate.mandate_id in prev_collections:
            sequence = "RCUR"
        else:
            sequence = "FRST"

        collections.append(Collection(
            mandate_id=mandate.mandate_id,
            member_id=member_id,
            sequence=sequence,
            amount=amount,
        ))

    # Generate pain.008 XML
    if collections:
        xml = generate_pain008(collections, member_lookup, config, member_best_mandate)
    else:
        xml = None

    return collections, xml


def generate_pain008(collections, member_lookup, config, member_best_mandate):
    """Generate pain.008.001.08 XML."""
    today = config.today
    collection_date = config.collection_date
    year = config.year
    creditor = config.creditor

    # Group by sequence type (FRST first)
    frst = [c for c in collections if c.sequence == "FRST"]
    rcurl = [c for c in collections if c.sequence == "RCUR"]

    xml_parts = []
    xml_parts.append('<?xml version="1.0" encoding="UTF-8"?>')
    xml_parts.append('<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08">')
    xml_parts.append('  <CstmrDrctDbtInitn>')
    xml_parts.append('    <GrpHdr>')
    xml_parts.append(f'      <MsgId>DD-{year}-{collection_date}</MsgId>')
    xml_parts.append(f'      <CreDtTm>{today}T00:00:00</CreDtTm>')
    xml_parts.append(f'      <NbOfTxs>{len(collections)}</NbOfTxs>')
    ctrl_sum = sum(c.amount for c in collections)
    xml_parts.append(f'      <CtrlSum>{ctrl_sum:.2f}</CtrlSum>')
    xml_parts.append('      <InitgPty>')
    xml_parts.append(f'        <Nm>{creditor.get("name", "")}</Nm>')
    xml_parts.append('      </InitgPty>')
    xml_parts.append('    </GrpHdr>')

    # FRST first
    for seq_type, colls in [("FRST", frst), ("RCUR", rcurl)]:
        if not colls:
            continue
        xml_parts.append('    <PmtInf>')
        xml_parts.append(f'      <PmtInfId>DD-{year}-{seq_type}</PmtInfId>')
        xml_parts.append('      <PmtMtd>DD</PmtMtd>')
        xml_parts.append(f'      <NbOfTxs>{len(colls)}</NbOfTxs>')
        ctrl_sum = sum(c.amount for c in colls)
        xml_parts.append(f'      <CtrlSum>{ctrl_sum:.2f}</CtrlSum>')
        xml_parts.append('      <PmtTpInf>')
        xml_parts.append('        <SvcLvl>')
        xml_parts.append('          <Cd>SEPA</Cd>')
        xml_parts.append('        </SvcLvl>')
        xml_parts.append('        <LclInstrm>')
        xml_parts.append('          <Cd>CORE</Cd>')
        xml_parts.append('        </LclInstrm>')
        xml_parts.append(f'        <SeqTp>{seq_type}</SeqTp>')
        xml_parts.append('      </PmtTpInf>')
        xml_parts.append('      <ReqdColltnDt>{}</ReqdColltnDt>'.format(collection_date))
        xml_parts.append('      <Cdtr>')
        xml_parts.append(f'        <Nm>{creditor.get("name", "")}</Nm>')
        xml_parts.append('      </Cdtr>')
        xml_parts.append('      <CdtrAcct>')
        xml_parts.append('        <Id>')
        xml_parts.append(f'          <IBAN>{creditor.get("iban", "")}</IBAN>')
        xml_parts.append('        </Id>')
        xml_parts.append('      </CdtrAcct>')
        xml_parts.append('      <CdtrSchmeId>')
        xml_parts.append('        <Id>')
        xml_parts.append('          <PrvtId>')
        xml_parts.append('            <Other>')
        xml_parts.append(f'              <Id>{creditor.get("creditor_id", "")}</Id>')
        xml_parts.append('            </Other>')
        xml_parts.append('          </PrvtId>')
        xml_parts.append('        </Id>')
        xml_parts.append('      </CdtrSchmeId>')

        for c in colls:
            member = member_lookup.get(c.member_id, None)
            first_name = member.first_name if member else ""
            last_name = member.last_name if member else ""
            name = f"{first_name} {last_name}".strip()
            mandate = member_best_mandate.get(c.member_id)
            iban = mandate.iban if mandate else ""
            signed = mandate.signed if mandate else ""

            xml_parts.append('      <DrctDbtTxInf>')
            xml_parts.append('        <PmtId>')
            xml_parts.append(f'          <EndToEndId>{c.member_id}-{year}</EndToEndId>')
            xml_parts.append('        </PmtId>')
            xml_parts.append(f'        <InstdAmt Ccy="CHF">{c.amount:.2f}</InstdAmt>')
            xml_parts.append('        <DrctDbtTx>')
            xml_parts.append('          <MndtRltdInf>')
            xml_parts.append(f'            <MndtId>{c.mandate_id}</MndtId>')
            xml_parts.append(f'            <DtOfSgntr>{signed}</DtOfSgntr>')
            xml_parts.append('          </MndtRltdInf>')
            xml_parts.append('        </DrctDbtTx>')
            xml_parts.append('        <CdtrAgt>')
            xml_parts.append('          <FinInstnId>')
            xml_parts.append('            <BIC>FIXME</BIC>')
            xml_parts.append('          </FinInstnId>')
            xml_parts.append('        </CdtrAgt>')
            xml_parts.append('        <Cdtr>')
            xml_parts.append(f'          <Nm>{creditor.get("name", "")}</Nm>')
            xml_parts.append('        </Cdtr>')
            xml_parts.append('        <CdtrAcct>')
            xml_parts.append('          <Id>')
            xml_parts.append(f'            <IBAN>{creditor.get("iban", "")}</IBAN>')
            xml_parts.append('          </Id>')
            xml_parts.append('        </CdtrAcct>')
            xml_parts.append('        <CdtrSchmeId>')
            xml_parts.append('          <Id>')
            xml_parts.append('            <PrvtId>')
            xml_parts.append('              <Othr>')
            xml_parts.append(f'                <Id>{creditor.get("creditor_id", "")}</Id>')
            xml_parts.append('              </Othr>')
            xml_parts.append('            </PrvtId>')
            xml_parts.append('          </Id>')
            xml_parts.append('        </CdtrSchmeId>')
            xml_parts.append('        <Dbtr>')
            xml_parts.append(f'          <Nm>{name}</Nm>')
            xml_parts.append('        </Dbtr>')
            xml_parts.append('        <DbtrAcct>')
            xml_parts.append('          <Id>')
            xml_parts.append(f'            <IBAN>{iban}</IBAN>')
            xml_parts.append('          </Id>')
            xml_parts.append('        </DbtrAcct>')
            xml_parts.append('        <DbtrAgt>')
            xml_parts.append('          <FinInstnId>')
            xml_parts.append('            <BIC>FIXME</BIC>')
            xml_parts.append('          </FinInstnId>')
            xml_parts.append('        </DbtrAgt>')
            xml_parts.append('      </DrctDbtTxInf>')

        xml_parts.append('    </PmtInf>')

    xml_parts.append('  </CstmrDrctDbtInitn>')
    xml_parts.append('</Document>')

    return "\n".join(xml_parts)
