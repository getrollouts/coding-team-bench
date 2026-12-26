"""Input reading utilities for the club administration system."""

import csv
import json
import os
from typing import List, Dict, Any, Optional


def read_config(input_dir: str) -> Dict[str, Any]:
    """Read config.json from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        Dictionary with configuration values.

    Raises:
        FileNotFoundError: If config.json does not exist.
    """
    path = os.path.join(input_dir, "config.json")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Required file config.json not found in {input_dir}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read_csv_file(input_dir: str, filename: str) -> List[Dict[str, str]]:
    """Read a CSV file from the input directory.

    Args:
        input_dir: Path to the input directory.
        filename: Name of the CSV file.

    Returns:
        List of dictionaries with column names as keys.
        Empty list if file does not exist.
    """
    path = os.path.join(input_dir, filename)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def read_members(input_dir: str) -> List[Dict[str, str]]:
    """Read members.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of member dictionaries.

    Raises:
        FileNotFoundError: If members.csv does not exist.
    """
    path = os.path.join(input_dir, "members.csv")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Required file members.csv not found in {input_dir}")
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def read_member_changes(input_dir: str) -> List[Dict[str, str]]:
    """Read member_changes.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of change dictionaries. Empty list if file does not exist.
    """
    return read_csv_file(input_dir, "member_changes.csv")


def read_open_items_prev(input_dir: str) -> List[Dict[str, str]]:
    """Read open_items_prev.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of open item dictionaries. Empty list if file does not exist.
    """
    return read_csv_file(input_dir, "open_items_prev.csv")


def read_credits_prev(input_dir: str) -> List[Dict[str, str]]:
    """Read credits_prev.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of credit dictionaries. Empty list if file does not exist.
    """
    return read_csv_file(input_dir, "credits_prev.csv")


def read_discounts(input_dir: str) -> List[Dict[str, str]]:
    """Read discounts.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of discount dictionaries. Empty list if file does not exist.
    """
    return read_csv_file(input_dir, "discounts.csv")


def read_bank_csv_files(input_dir: str) -> List[Dict[str, str]]:
    """Read all bank_*.csv files from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of bank line dictionaries, deduplicated by booking_id.
    """
    import glob
    files = sorted(glob.glob(os.path.join(input_dir, "bank_*.csv")))
    all_lines = []
    seen_ids = set()
    for filepath in files:
        with open(filepath, encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                bid = row.get("booking_id", "")
                if bid not in seen_ids:
                    seen_ids.add(bid)
                    all_lines.append(row)
    return all_lines


def read_camt_files(input_dir: str) -> List[Dict[str, str]]:
    """Read all camt_*.xml files from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of bank line dictionaries extracted from CAMT.053 files.
    """
    import glob
    files = sorted(glob.glob(os.path.join(input_dir, "camt_*.xml")))
    results = []
    for filepath in files:
        results.extend(_parse_camt(filepath))
    return results


def _parse_camt(filepath: str) -> List[Dict[str, str]]:
    """Parse a CAMT.053 XML file and extract bank lines.

    Args:
        filepath: Path to the XML file.

    Returns:
        List of bank line dictionaries.
    """
    import xml.etree.ElementTree as ET
    import os

    # Handle empty or missing files gracefully
    try:
        file_size = os.path.getsize(filepath)
        if file_size == 0:
            return []
        tree = ET.parse(filepath)
    except (ET.ParseError, ValueError):
        # Empty or malformed XML file - skip it
        return []

    root = tree.getroot()

    # Define namespaces
    ns = {
        "camt053_08": "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08",
        "camt053_04": "urn:iso:std:iso:20022:tech:xsd:camt.053.001.04",
    }

    # Try both namespaces
    entries = []
    for prefix, uri in ns.items():
        entries = root.findall(f".//{{{uri}}}Ntry")
        if entries:
            break

    lines = []
    for entry in entries:
        line = {}

        # booking_id: AcctSvcrRef or NtryRef
        acct_svc_ref = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}AcctSvcrRef")
        if acct_svc_ref is None:
            acct_svc_ref = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}AcctSvcrRef")
        if acct_svc_ref is None:
            acct_svc_ref = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}NtryRef")
        if acct_svc_ref is None:
            acct_svc_ref = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}NtryRef")
        line["booking_id"] = (acct_svc_ref.text or "").strip() if acct_svc_ref is not None else ""

        # date: BookgDt/Dt
        bookg_dt = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}BookgDt/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}Dt")
        if bookg_dt is None:
            bookg_dt = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}BookgDt/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}Dt")
        date_elem = bookg_dt.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}IsoDt") if bookg_dt is not None else None
        if date_elem is None and bookg_dt is not None:
            date_elem = bookg_dt.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}IsoDt")
        line["date"] = (date_elem.text or "").strip() if date_elem is not None else ""

        # amount: Amt (negative if DBIT)
        amt_elem = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}Amt")
        if amt_elem is None:
            amt_elem = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}Amt")
        amount_str = (amt_elem.text or "0").strip() if amt_elem is not None else "0"
        amount = float(amount_str)
        cdt_dbt = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}CdtDbtInd")
        if cdt_dbt is None:
            cdt_dbt = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}CdtDbtInd")
        if cdt_dbt is not None and (cdt_dbt.text or "").strip() == "DBIT":
            amount = -amount
        line["amount"] = amount

        # Sender info from first TxDtls
        txdtls = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}NtryDtls/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}TxDtls")
        if txdtls is None:
            txdtls = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}NtryDtls/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}TxDtls")

        if txdtls is not None:
            # Sender name: RltdPties/Dbtr/Nm or RltdPties/Dbtr/Pty/Nm
            dbtr_nm = txdtls.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}RltdPties/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}Dbtr/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}Nm")
            if dbtr_nm is None:
                dbtr_nm = txdtls.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}RltdPties/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}Dbtr/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}Pty/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}Nm")
            if dbtr_nm is None:
                dbtr_nm = txdtls.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}RltdPties/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}Dbtr")
            if dbtr_nm is None:
                dbtr_nm = txdtls.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}RltdPties/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}Dbtr")
            line["sender"] = (dbtr_nm.text or "").strip() if dbtr_nm is not None else ""

            # Sender IBAN
            dbtr_acct = txdtls.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}RltdPties/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}DbtrAcct/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}Id/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}IBAN")
            if dbtr_acct is None:
                dbtr_acct = txdtls.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}RltdPties/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}DbtrAcct/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}Id/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}IBAN")
            line["sender_iban"] = (dbtr_acct.text or "").strip() if dbtr_acct is not None else ""

            # Reference: all RmtInf/Ustrd joined with space
            rmt_inf = txdtls.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}RmtInf/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}Ustrd")
            if rmt_inf is None:
                rmt_inf = txdtls.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}RmtInf/{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}Ustrd")

            refs = []
            if rmt_inf is not None:
                refs.append((rmt_inf.text or "").strip())
            # Also check if there are multiple Ustrd elements
            if rmt_inf is not None:
                for ustrd in rmt_inf.itertext():
                    t = ustrd.strip()
                    if t and t not in refs:
                        refs.append(t)
            line["reference"] = " ".join(refs) if refs else ""
        else:
            line["sender"] = ""
            line["sender_iban"] = ""
            line["reference"] = ""

        # RvslInd for returns
        rvsl_ind = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}RvslInd")
        if rvsl_ind is None:
            rvsl_ind = entry.find(".//{urn:iso:std:iso:20022:tech:xsd:camt.053.001.04}RvslInd")
        line["is_return"] = (rvsl_ind.text or "").strip().lower() == "true" if rvsl_ind is not None else False

        lines.append(line)

    return lines


def read_expenses(input_dir: str) -> List[Dict[str, str]]:
    """Read expenses.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of expense dictionaries. Empty list if file does not exist.
    """
    return read_csv_file(input_dir, "expenses.csv")


def read_opening_balances(input_dir: str) -> List[Dict[str, str]]:
    """Read opening_balances.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of opening balance dictionaries. Empty list if file does not exist.
    """
    return read_csv_file(input_dir, "opening_balances.csv")


def read_reminders_prev(input_dir: str) -> List[Dict[str, str]]:
    """Read reminders_prev.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of previous reminder dictionaries. Empty list if file does not exist.
    """
    return read_csv_file(input_dir, "reminders_prev.csv")


def read_reminder_blocks(input_dir: str) -> List[Dict[str, str]]:
    """Read reminder_blocks.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of reminder block dictionaries. Empty list if file does not exist.
    """
    return read_csv_file(input_dir, "reminder_blocks.csv")


def read_mandates(input_dir: str) -> List[Dict[str, str]]:
    """Read mandates.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of mandate dictionaries. Empty list if file does not exist.
    """
    return read_csv_file(input_dir, "mandates.csv")


def read_collections_prev(input_dir: str) -> List[Dict[str, str]]:
    """Read collections_prev.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of previous collection dictionaries. Empty list if file does not exist.
    """
    return read_csv_file(input_dir, "collections_prev.csv")


def read_events(input_dir: str) -> List[Dict[str, str]]:
    """Read events.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of event dictionaries. Empty list if file does not exist.
    """
    return read_csv_file(input_dir, "events.csv")


def read_registrations(input_dir: str) -> List[Dict[str, str]]:
    """Read registrations.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of registration dictionaries. Empty list if file does not exist.
    """
    return read_csv_file(input_dir, "registrations.csv")


def read_privacy_requests(input_dir: str) -> List[Dict[str, str]]:
    """Read privacy_requests.csv from the input directory.

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of privacy request dictionaries. Empty list if file does not exist.
    """
    return read_csv_file(input_dir, "privacy_requests.csv")
