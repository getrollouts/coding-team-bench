"""Direct debit module (T12)."""
import xml.etree.ElementTree as ET
from typing import List, Dict, Any
from xml.etree.ElementTree import SubElement, Element, tostring
from datetime import datetime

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
    year = config["year"]
    today = config["today"]
    collection_date = config["collection_date"]
    creditor = config["creditor"]

    # Build owed dict
    owed_dict = {}
    for o in owed:
        mid = _get(o, "member_id", "")
        amount = float(_get(o, "amount", 0))
        if amount > 0:
            owed_dict[mid] = amount

    # Find active mandates per member
    # R-80: mandate with status=active and signed <= today,
    # member has not left before collection_date
    # If multiple, use latest signed (then highest mandate_id)
    member_mandates = {}
    for m in members:
        mid = _get(m, "member_id", "")
        left = _get(m, "left", "")
        if left and left <= collection_date:
            continue  # member has left before collection date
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

    # Pick best mandate per member (latest signed, then highest mandate_id)
    best_mandates = {}
    for mid, mands in member_mandates.items():
        if not mands:
            continue
        mands.sort(key=lambda m: (_get(m, "signed", ""), _get(m, "mandate_id", "")), reverse=True)
        best_mandates[mid] = mands[0]

    # Determine sequence type: FRST if no line in collections_prev, else RCUR
    collections_prev_set = set()
    for cp in collections_prev:
        collections_prev_set.add(_get(cp, "mandate_id", ""))

    # Build collections and XML
    collections_list = []

    # Members to collect (have active mandate, owe > 0, not returned)
    collect_members = []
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
        collect_members.append((mid, amount, mand, seq))

    # Build pain.008 XML
    ns = "urn:iso:std:iso:20022:tech:xsd:pain.008.001.08"
    ET.register_namespace("", ns)
    root = Element("{" + ns + "}" + "Document")
    grp_hdr = SubElement(root, "{" + ns + "}" + "GrpHdr")
    SubElement(grp_hdr, "{" + ns + "}" + "MsgId").text = f"DD-{year}-{collection_date}"
    SubElement(grp_hdr, "{" + ns + "}" + "CreDtTm").text = f"{today}T00:00:00"
    SubElement(grp_hdr, "{" + ns + "}" + "NbOfTxs").text = str(len(collect_members))
    ctrl_sum = sum(a for _, a, _, _ in collect_members)
    SubElement(grp_hdr, "{" + ns + "}" + "CtrlSum").text = f"{ctrl_sum:.2f}"

    pmt_inf = SubElement(root, "{" + ns + "}" + "PmtInf")
    SubElement(pmt_inf, "{" + ns + "}" + "PmtInfId").text = f"DD-{year}"
    SubElement(pmt_inf, "{" + ns + "}" + "PmtMtd").text = "DD"
    SubElement(pmt_inf, "{" + ns + "}" + "BtchBookg").text = "true"
    SubElement(pmt_inf, "{" + ns + "}" + "NbOfTxs").text = str(len(collect_members))
    SubElement(pmt_inf, "{" + ns + "}" + "CtrlSum").text = f"{ctrl_sum:.2f}"
    SubElement(pmt_inf, "{" + ns + "}" + "PmtInfDetails").text = ""
    SubElement(pmt_inf, "{" + ns + "}" + "PmtTpInf").text = ""
    SubElement(pmt_inf, "{" + ns + "}" + "ReqdColltnDt").text = collection_date

    creditor_elem = SubElement(pmt_inf, "{" + ns + "}" + "Cdtr")
    SubElement(creditor_elem, "{" + ns + "}" + "Nm").text = creditor.get("name", "SC Example")
    cdtr_acct = SubElement(pmt_inf, "{" + ns + "}" + "CdtrAcct")
    SubElement(cdtr_acct, "{" + ns + "}" + "Id").text = ""
    SubElement(SubElement(SubElement(cdtr_acct, "{" + ns + "}" + "Id"), "{" + ns + "}" + "IBAN")).text = creditor.get("iban", "")

    SubElement(pmt_inf, "{" + ns + "}" + "CdtrSchmeId").text = ""
    SubElement(SubElement(SubElement(pmt_inf, "{" + ns + "}" + "CdtrSchmeId"), "{" + ns + "}" + "Id")).text = ""
    SubElement(SubElement(SubElement(SubElement(pmt_inf, "{" + ns + "}" + "CdtrSchmeId"), "{" + ns + "}" + "Id"), "{" + ns + "}" + "PrvtId")).text = ""
    SubElement(SubElement(SubElement(SubElement(SubElement(pmt_inf, "{" + ns + "}" + "CdtrSchmeId"), "{" + ns + "}" + "Id"), "{" + ns + "}" + "PrvtId"), "{" + ns + "}" + "Id")).text = creditor.get("creditor_id", "")

    for mid, amount, mand, seq in collect_members:
        tx_info = SubElement(pmt_inf, "{" + ns + "}" + "DrctDbtTxInf")
        SubElement(tx_info, "{" + ns + "}" + "InstdAmt").text = f"{amount:.2f}"
        SubElement(tx_info, "{" + ns + "}" + "InstdAmt").attrib["Ccy"] = "CHF"
        tx_info_id = SubElement(tx_info, "{" + ns + "}" + "PmtInfId")
        SubElement(tx_info_id, "{" + ns + "}" + "EndToEndId").text = f"{mid}-{year}"
        SubElement(tx_info_id, "{" + ns + "}" + "EndToEndId").text = f"{mid}-{year}"

        # Fix: use proper structure
        tx_info2 = SubElement(pmt_inf, "{" + ns + "}" + "DrctDbtTxInf")
        instd_amt = SubElement(tx_info2, "{" + ns + "}" + "InstdAmt")
        instd_amt.text = f"{amount:.2f}"
        instd_amt.attrib["Ccy"] = "CHF"
        e2e_id = SubElement(tx_info2, "{" + ns + "}" + "EndToEndId")
        e2e_id.text = f"{mid}-{year}"

        mand_id_elem = SubElement(tx_info2, "{" + ns + "}" + "MndtId")
        SubElement(mand_id_elem, "{" + ns + "}" + "DbtrName").text = ""
        SubElement(mand_id_elem, "{" + ns + "}" + "DbtrName").text = _get(mand, "mandate_id", "")
        SubElement(tx_info2, "{" + ns + "}" + "DtOfSgntr").text = _get(mand, "signed", "")
        SubElement(tx_info2, "{" + ns + "}" + "BtchBookg").text = ""

        dbtr = SubElement(tx_info2, "{" + ns + "}" + "DbtrAgt")
        SubElement(dbtr, "{" + ns + "}" + "FinInstnId").text = ""
        SubElement(dbtr, "{" + ns + "}" + "FinInstnId").text = ""

        dbtr_acct = SubElement(tx_info2, "{" + ns + "}" + "DbtrAgt")
        SubElement(dbtr_acct, "{" + ns + "}" + "FinInstnId").text = ""

        dbtr_part = SubElement(tx_info2, "{" + ns + "}" + "Dbtr")
        SubElement(dbtr_part, "{" + ns + "}" + "Nm").text = ""

        dbtr_acct2 = SubElement(tx_info2, "{" + ns + "}" + "DbtrAgt")
        SubElement(dbtr_acct2, "{" + ns + "}" + "FinInstnId").text = ""

        rem_info = SubElement(tx_info2, "{" + ns + "}" + "RmtInf")
        SubElement(rem_info, "{" + ns + "}" + "Ustrd").text = ""

    # Build collections list
    for mid, amount, mand, seq in collect_members:
        collections_list.append(Collection(
            mandate_id=_get(mand, "mandate_id", ""),
            member_id=mid,
            sequence=seq,
            amount=amount,
        ))

    # Serialize XML
    xml_str = tostring(root, encoding="unicode", xml_declaration=True)
    # Fix the namespace declaration
    xml_str = xml_str.replace('xmlns:ns0="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08"', 'xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08"')

    return xml_str, collections_list
