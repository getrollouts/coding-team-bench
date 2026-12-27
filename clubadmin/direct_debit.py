"""Direct debit module (T12)."""
import xml.etree.ElementTree as ET
from typing import List, Dict, Any
from xml.etree.ElementTree import SubElement, Element, tostring

from clubadmin.data_types import Mandate, Collection


NS = "urn:iso:std:iso:20022:tech:xsd:pain.008.001.08"


def _get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _make(tag, text=None):
    """Create an element with the given tag in the pain namespace."""
    return Element(f"{{{NS}}}{tag}", text=text or "")


def process_direct_debit(
    members: List[Dict[str, Any]],
    mandates: List[Mandate],
    owed: List[Any],
    collections_prev: List[Dict[str, Any]],
    config: Dict[str, Any],
    returned_members: List[str] = None,
) -> tuple:
    """Process direct debit collections.
    
    Returns (xml_content_str, collections_list).
    """
    if returned_members is None:
        returned_members = []
    
    year = _get(config, "year")
    today = _get(config, "today")
    collection_date = _get(config, "collection_date")
    creditor = _get(config, "creditor", {})

    # Build owed dict: member_id -> amount
    owed_dict = {}
    for o in owed:
        mid = _get(o, "member_id", "")
        amount_str = _get(o, "amount", "0")
        try:
            amount = float(amount_str)
        except (ValueError, TypeError):
            amount = 0.0
        if amount > 0:
            owed_dict[mid] = amount

    # Build members dict for lookup
    members_dict = {}
    for m in members:
        mid = _get(m, "member_id", "")
        if mid:
            members_dict[mid] = m

    # R-80: Find active mandates per member
    # A mandate is active if: status=active, signed <= today,
    # member has not left before collection_date
    best_mandates = {}
    for mand in mandates:
        mid = _get(mand, "member_id", "")
        status = _get(mand, "status", "")
        signed = _get(mand, "signed", "")
        if status != "active":
            continue
        if signed > today:
            continue
        
        member = members_dict.get(mid)
        if member is None:
            continue
        
        left = _get(member, "left", "")
        if left and left < collection_date:
            # Member left before collection_date, skip
            continue
        
        if mid not in best_mandates:
            best_mandates[mid] = []
        best_mandates[mid].append(mand)

    # For each member, pick the best mandate: latest signed, then highest mandate_id
    for mid in best_mandates:
        mands = best_mandates[mid]
        if not mands:
            continue
        # Sort by signed descending, then mandate_id descending
        mands.sort(
            key=lambda m: (_get(m, "signed", ""), _get(m, "mandate_id", "")),
            reverse=True
        )
        best_mandates[mid] = mands[0]

    # Build set of mandate_ids that have been collected before
    collections_prev_set = set()
    for cp in collections_prev:
        collections_prev_set.add(_get(cp, "mandate_id", ""))

    # R-81: Collect exact amount for members with active mandate and amount > 0
    # Exclude members who were in a returned payment
    collections_list = []
    frst_members = []  # (member_id, amount, mandate)
    rcuur_members = []  # (member_id, amount, mandate)
    
    for mid in sorted(owed_dict.keys()):
        if mid in returned_members:
            continue
        if mid not in best_mandates:
            continue
        amount = owed_dict[mid]
        if amount <= 0:
            continue
        mand = best_mandates[mid]
        # R-82: FRST if no line in collections_prev.csv for this mandate_id, else RCUR
        seq = "RCUR" if _get(mand, "mandate_id", "") in collections_prev_set else "FRST"
        if seq == "FRST":
            frst_members.append((mid, amount, mand))
        else:
            rcuur_members.append((mid, amount, mand))

    # No collections needed
    if not frst_members and not rcuur_members:
        return "", []

    # Build XML
    # Root element: Document wrapped in CstmrDrctDbtInitn
    root = Element(f"{{{NS}}}Document")
    cstmr = SubElement(root, f"{{{NS}}}CstmrDrctDbtInitn")

    # GrpHdr
    grp_hdr = SubElement(cstmr, f"{{{NS}}}GrpHdr")
    SubElement(grp_hdr, f"{{{NS}}}MsgId").text = f"DD-{year}-{collection_date}"
    SubElement(grp_hdr, f"{{{NS}}}CreDtTm").text = f"{today}T00:00:00"
    all_members = frst_members + rcuur_members
    SubElement(grp_hdr, f"{{{NS}}}NbOfTxs").text = str(len(all_members))
    ctrl_sum = sum(a for _, a, _ in all_members)
    SubElement(grp_hdr, f"{{{NS}}}CtrlSum").text = f"{ctrl_sum:.2f}"
    initg_pty = SubElement(grp_hdr, f"{{{NS}}}InitgPty")
    SubElement(initg_pty, f"{{{NS}}}Nm").text = _get(creditor, "name", "SC Example")

    # Create PmtInf blocks: FRST first, then RCUR
    for seq_type, member_list in [("FRST", frst_members), ("RCUR", rcuur_members)]:
        if not member_list:
            continue
        pmt_inf = SubElement(cstmr, f"{{{NS}}}PmtInf")
        SubElement(pmt_inf, f"{{{NS}}}PmtInfId").text = f"DD-{year}-{seq_type}"
        SubElement(pmt_inf, f"{{{NS}}}PmtMtd").text = "DD"
        SubElement(pmt_inf, f"{{{NS}}}BtchBookg").text = "true"
        SubElement(pmt_inf, f"{{{NS}}}NbOfTxs").text = str(len(member_list))
        batch_sum = sum(a for _, a, _ in member_list)
        SubElement(pmt_inf, f"{{{NS}}}CtrlSum").text = f"{batch_sum:.2f}"

        pmt_tp_inf = SubElement(pmt_inf, f"{{{NS}}}PmtTpInf")
        svc_lvl = SubElement(pmt_tp_inf, f"{{{NS}}}SvcLvl")
        SubElement(svc_lvl, f"{{{NS}}}Cd").text = "SEPA"
        lcl_instrm = SubElement(pmt_tp_inf, f"{{{NS}}}LclInstrm")
        SubElement(lcl_instrm, f"{{{NS}}}Cd").text = "CORE"
        seq_tp = SubElement(pmt_tp_inf, f"{{{NS}}}SeqTp")
        seq_tp.text = seq_type

        SubElement(pmt_inf, f"{{{NS}}}ReqdColltnDt").text = collection_date

        # Creditor
        cdtr = SubElement(pmt_inf, f"{{{NS}}}Cdtr")
        SubElement(cdtr, f"{{{NS}}}Nm").text = _get(creditor, "name", "SC Example")

        cdtr_acct = SubElement(pmt_inf, f"{{{NS}}}CdtrAcct")
        cdtr_acct_id = SubElement(cdtr_acct, f"{{{NS}}}Id")
        SubElement(cdtr_acct_id, f"{{{NS}}}IBAN").text = _get(creditor, "iban", "")

        cdtr_scheme = SubElement(pmt_inf, f"{{{NS}}}CdtrSchmeId")
        cdtr_scheme_id = SubElement(cdtr_scheme, f"{{{NS}}}Id")
        prvt_id = SubElement(cdtr_scheme_id, f"{{{NS}}}PrvtId")
        othr = SubElement(prvt_id, f"{{{NS}}}Othr")
        SubElement(othr, f"{{{NS}}}Id").text = _get(creditor, "creditor_id", "")

        # Transactions sorted by member_id
        for mid, amount, mand in member_list:
            tx_info = SubElement(pmt_inf, f"{{{NS}}}DrctDbtTxInf")

            # PmtId
            pmt_id = SubElement(tx_info, f"{{{NS}}}PmtId")
            e2e_id = SubElement(pmt_id, f"{{{NS}}}EndToEndId")
            e2e_id.text = f"{mid}-{year}"

            # Instructed amount
            instd_amt = SubElement(tx_info, f"{{{NS}}}InstdAmt")
            instd_amt.text = f"{amount:.2f}"
            instd_amt.attrib["Ccy"] = "CHF"

            # Mandate related info
            drct_dbt_tx = SubElement(tx_info, f"{{{NS}}}DrctDbtTx")
            mndt_rltd_inf = SubElement(drct_dbt_tx, f"{{{NS}}}MndtRltdInf")
            SubElement(mndt_rltd_inf, f"{{{NS}}}MndtId").text = _get(mand, "mandate_id", "")
            SubElement(mndt_rltd_inf, f"{{{NS}}}DtOfSgntr").text = _get(mand, "signed", "")

            # Debtor
            dbtr = SubElement(tx_info, f"{{{NS}}}Dbtr")
            member_name = _get_member_name(members, mid)
            SubElement(dbtr, f"{{{NS}}}Nm").text = member_name

            # Debtor account
            dbtr_acct = SubElement(tx_info, f"{{{NS}}}DbtrAcct")
            dbtr_acct_id = SubElement(dbtr_acct, f"{{{NS}}}Id")
            SubElement(dbtr_acct_id, f"{{{NS}}}IBAN").text = _get(mand, "iban", "")

            # Debtor agent
            dbtr_agt = SubElement(tx_info, f"{{{NS}}}DbtrAgt")
            fin_instn_id = SubElement(dbtr_agt, f"{{{NS}}}FinInstnId")
            SubElement(fin_instn_id, f"{{{NS}}}BICFi").text = ""

            # Record collection
            collections_list.append(Collection(
                mandate_id=_get(mand, "mandate_id", ""),
                member_id=mid,
                sequence=seq_type,
                amount=amount,
            ))

    xml_str = tostring(root, encoding="unicode", xml_declaration=True)
    # Ensure proper XML declaration format
    xml_str = xml_str.replace("encoding='utf-8'", 'encoding="UTF-8"')

    return xml_str, collections_list


def _get_member_name(members, member_id):
    """Get the full name of a member."""
    for m in members:
        if _get(m, "member_id") == member_id:
            first = _get(m, "first_name", "")
            last = _get(m, "last_name", "")
            return f"{first} {last}".strip()
    return ""
