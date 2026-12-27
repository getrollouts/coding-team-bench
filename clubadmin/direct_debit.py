"""Direct debit module (T12)."""
import xml.etree.ElementTree as ET
from typing import List, Dict, Any
from xml.etree.ElementTree import SubElement, Element, tostring

from clubadmin.data_types import Mandate, Collection


def _get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def process_direct_debit(
    members: List[Dict[str, Any]],
    mandates: List[Mandate],
    owed: List[Any],
    collections_prev: List[Dict[str, Any]],
    config: Dict[str, Any],
    returned_members: List[str],
) -> tuple:
    """Process direct debit collections."""
    year = _get(config, "year")
    today = _get(config, "today")
    collection_date = _get(config, "collection_date")
    creditor = _get(config, "creditor", {})

    # Build owed dict
    owed_dict = {}
    for o in owed:
        mid = _get(o, "member_id", "")
        amount = float(_get(o, "amount", 0))
        if amount > 0:
            owed_dict[mid] = amount

    # Find active mandates per member
    member_mandates = {}
    for m in members:
        mid = _get(m, "member_id", "")
        left = _get(m, "left", "")
        if left and left <= collection_date:
            continue
        member_mandates[mid] = []

    for mand in mandates:
        mid = _get(mand, "member_id", "")
        status = _get(mand, "status", "")
        signed = _get(mand, "signed", "")
        if status != "active":
            continue
        if signed > today:
            continue
        if mid not in member_mandates:
            continue
        member_mandates[mid].append(mand)

    best_mandates = {}
    for mid, mands in member_mandates.items():
        if not mands:
            continue
        mands.sort(key=lambda m: (_get(m, "signed", ""), _get(m, "mandate_id", "")), reverse=True)
        best_mandates[mid] = mands[0]

    collections_prev_set = set()
    for cp in collections_prev:
        collections_prev_set.add(_get(cp, "mandate_id", ""))

    collections_list = []
    frst_members = []
    rcuur_members = []
    for mid in sorted(owed_dict.keys()):
        if mid in returned_members:
            continue
        if mid not in best_mandates:
            continue
        amount = owed_dict[mid]
        if amount <= 0:
            continue
        mand = best_mandates[mid]
        seq = "RCUR" if _get(mand, "mandate_id", "") in collections_prev_set else "FRST"
        if seq == "FRST":
            frst_members.append((mid, amount, mand, seq))
        else:
            rcuur_members.append((mid, amount, mand, seq))

    ns = "urn:iso:std:iso:20022:tech:xsd:pain.008.001.08"
    ET.register_namespace("", ns)
    root = Element("{" + ns + "}" + "Document")
    grp_hdr = SubElement(root, "{" + ns + "}" + "GrpHdr")
    SubElement(grp_hdr, "{" + ns + "}" + "MsgId").text = f"DD-{year}-{collection_date}"
    SubElement(grp_hdr, "{" + ns + "}" + "CreDtTm").text = f"{today}T00:00:00"
    all_members = frst_members + rcuur_members
    SubElement(grp_hdr, "{" + ns + "}" + "NbOfTxs").text = str(len(all_members))
    ctrl_sum = sum(a for _, a, _, _ in all_members)
    SubElement(grp_hdr, "{" + ns + "}" + "CtrlSum").text = f"{ctrl_sum:.2f}"

    # Create PmtInf blocks for FRST and RCUR separately
    for seq_type, member_list, pmt_inf_id in [("FRST", frst_members, f"DD-{year}-FRST"),
                                                 ("RCUR", rcuur_members, f"DD-{year}-RCUR")]:
        if not member_list:
            continue
        pmt_inf = SubElement(root, "{" + ns + "}" + "PmtInf")
        SubElement(pmt_inf, "{" + ns + "}" + "PmtInfId").text = pmt_inf_id
        SubElement(pmt_inf, "{" + ns + "}" + "PmtMtd").text = "DD"
        SubElement(pmt_inf, "{" + ns + "}" + "BtchBookg").text = "true"
        SubElement(pmt_inf, "{" + ns + "}" + "NbOfTxs").text = str(len(member_list))
        batch_sum = sum(a for _, a, _, _ in member_list)
        SubElement(pmt_inf, "{" + ns + "}" + "CtrlSum").text = f"{batch_sum:.2f}"
        SubElement(pmt_inf, "{" + ns + "}" + "PmtInfDetails").text = ""
        pmt_tp_inf = SubElement(pmt_inf, "{" + ns + "}" + "PmtTpInf")
        SubElement(pmt_tp_inf, "{" + ns + "}" + "SvcLvl").text = ""
        seq_tp = SubElement(pmt_tp_inf, "{" + ns + "}" + "SeqTp")
        seq_tp.text = seq_type
        SubElement(pmt_inf, "{" + ns + "}" + "ReqdColltnDt").text = collection_date

        cdtr = SubElement(pmt_inf, "{" + ns + "}" + "Cdtr")
        SubElement(cdtr, "{" + ns + "}" + "Nm").text = _get(creditor, "name", "SC Example")
        cdtr_acct = SubElement(pmt_inf, "{" + ns + "}" + "CdtrAcct")
        SubElement(cdtr_acct, "{" + ns + "}" + "IBAN").text = _get(creditor, "iban", "")

        cdtr_scheme = SubElement(pmt_inf, "{" + ns + "}" + "CdtrSchmeId")
        prvt_id = SubElement(cdtr_scheme, "{" + ns + "}" + "Id")
        prvt_id_prvt = SubElement(prvt_id, "{" + ns + "}" + "PrvtId")
        SubElement(prvt_id_prvt, "{" + ns + "}" + "Id").text = _get(creditor, "creditor_id", "")

        for mid, amount, mand, seq in member_list:
            tx_info = SubElement(pmt_inf, "{" + ns + "}" + "DrctDbtTxInf")
            instd_amt = SubElement(tx_info, "{" + ns + "}" + "InstdAmt")
            instd_amt.text = f"{amount:.2f}"
            instd_amt.attrib["Ccy"] = "CHF"
            e2e_id = SubElement(tx_info, "{" + ns + "}" + "EndToEndId")
            e2e_id.text = f"{mid}-{year}"

            mand_id_elem = SubElement(tx_info, "{" + ns + "}" + "MndtId")
            SubElement(mand_id_elem, "{" + ns + "}" + "MndtId").text = _get(mand, "mandate_id", "")
            SubElement(tx_info, "{" + ns + "}" + "DtOfSgntr").text = _get(mand, "signed", "")
            SubElement(tx_info, "{" + ns + "}" + "BtchBookg").text = "true"

            dbtr = SubElement(tx_info, "{" + ns + "}" + "Dbtr")
            member_name = _get_member_name(members, mid)
            SubElement(dbtr, "{" + ns + "}" + "Nm").text = member_name

            dbtr_acct = SubElement(tx_info, "{" + ns + "}" + "DbtrAcct")
            SubElement(dbtr_acct, "{" + ns + "}" + "IBAN").text = _get(mand, "iban", "")

            dbtr_agt = SubElement(tx_info, "{" + ns + "}" + "DbtrAgt")
            SubElement(dbtr_agt, "{" + ns + "}" + "FinInstnId").text = ""

            collections_list.append(Collection(
                mandate_id=_get(mand, "mandate_id", ""),
                member_id=mid,
                sequence=seq,
                amount=amount,
            ))

    xml_str = tostring(root, encoding="unicode", xml_declaration=True)

    return xml_str, collections_list


def _get_member_name(members, member_id):
    for m in members:
        if _get(m, "member_id") == member_id:
            return f"{_get(m, 'first_name', '')} {_get(m, 'last_name', '')}".strip()
    return ""
