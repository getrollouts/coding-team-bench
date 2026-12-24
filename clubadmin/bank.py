"""Bank line ingestion and CAMT parsing."""
import csv
import os
import glob
import re
import xml.etree.ElementTree as ET
from typing import List, Dict, Optional
from clubadmin.data_types import BankLine


def _sort_key_booking_id(bid: str):
    """Sort key for booking_id per R-02."""
    if bid.isdigit():
        return (0, int(bid), "")
    return (1, 0, bid)


def read_bank_csv(input_dir: str) -> List[BankLine]:
    """Read all bank_*.csv files from input_dir.

    Reads bank_*.csv files sorted by filename (file name order), deduplicates
    by booking_id (first occurrence wins).

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of BankLine objects (deduplicated by booking_id).
    """
    pattern = os.path.join(input_dir, "bank_*.csv")
    files = sorted(glob.glob(pattern))
    all_lines = []
    seen_ids = set()
    for filepath in files:
        with open(filepath, encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                bid = row["booking_id"]
                if bid not in seen_ids:
                    seen_ids.add(bid)
                    all_lines.append(BankLine(
                        booking_id=bid,
                        date=row["date"],
                        amount=float(row["amount"]),
                        sender=row["sender"],
                        sender_iban=row["sender_iban"],
                        reference=row["reference"],
                        is_return=False,
                    ))
    return all_lines


def _get_ns_uri(root) -> Optional[str]:
    """Determine the namespace URI from the root element tag."""
    tag = root.tag
    if "}" in tag:
        ns_uri = tag.rsplit("}", 1)[0][1:]
        if "camt.053.001.08" in ns_uri:
            return ns_uri
        elif "camt.053.001.04" in ns_uri:
            return ns_uri
    return None


def _make_tag(ns, tag_name):
    """Create a fully qualified tag with namespace."""
    return "{" + ns + "}" + tag_name


def _iter_tag(root, tag_pattern, ns):
    """Iterate over all elements with the given tag in the namespace."""
    full_tag = _make_tag(ns, tag_pattern)
    for elem in root.iter():
        if elem.tag == full_tag:
            yield elem


def _find(root, tag_pattern, ns):
    """Find the first direct child element matching tag_pattern with given namespace."""
    full_tag = _make_tag(ns, tag_pattern)
    return root.find(full_tag)


def _find_descendant(root, path_parts, ns):
    """Find an element by navigating through path parts (e.g., ['BookgDt', 'Dt'])."""
    current = root
    for part in path_parts:
        full_tag = _make_tag(ns, part)
        child = current.find(full_tag)
        if child is None:
            return None
        current = child
    return current


def _parse_ntry(ntry, ns) -> Optional[BankLine]:
    """Parse a single Ntry element from CAMT XML."""
    acct_svcr_ref = _find(ntry, "AcctSvcrRef", ns)
    ntry_ref = _find(ntry, "NtryRef", ns)
    if acct_svcr_ref is not None and acct_svcr_ref.text:
        booking_id = acct_svcr_ref.text.strip()
    elif ntry_ref is not None and ntry_ref.text:
        booking_id = ntry_ref.text.strip()
    else:
        return None

    bookg_dt_dt = _find_descendant(ntry, ["BookgDt", "Dt"], ns)
    if bookg_dt_dt is not None and bookg_dt_dt.text:
        date = bookg_dt_dt.text.strip()
    else:
        date = ""

    amt_elem = _find(ntry, "Amt", ns)
    cdt_dbt_ind = _find(ntry, "CdtDbtInd", ns)
    if amt_elem is not None:
        amount = float(amt_elem.text or "0")
        if cdt_dbt_ind is not None and cdt_dbt_ind.text == "DBIT":
            amount = -abs(amount)
    else:
        amount = 0.0

    rvsl_ind = _find(ntry, "RvslInd", ns)
    is_return = rvsl_ind is not None and rvsl_ind.text == "true"

    sender = ""
    sender_iban = ""
    reference = ""

    ntry_dtls = _find(ntry, "NtryDtls", ns)
    if ntry_dtls is not None:
        txdtls = _find(ntry_dtls, "TxDtls", ns)
        if txdtls is not None:
            rltd_pties = _find(txdtls, "RltdPties", ns)
            if rltd_pties is not None:
                dbtr = _find(rltd_pties, "Dbtr", ns)
                if dbtr is not None:
                    nm = _find(dbtr, "Nm", ns)
                    if nm is not None and nm.text:
                        sender = nm.text.strip()
                    else:
                        pty = _find(dbtr, "Pty", ns)
                        if pty is not None:
                            nm = _find(pty, "Nm", ns)
                            if nm is not None and nm.text:
                                sender = nm.text.strip()

                dbtr_acct = _find(rltd_pties, "DbtrAcct", ns)
                if dbtr_acct is not None:
                    acct_id = _find(dbtr_acct, "Id", ns)
                    if acct_id is not None:
                        iban_elem = _find(acct_id, "IBAN", ns)
                        if iban_elem is not None and iban_elem.text:
                            sender_iban = iban_elem.text.strip()

            rmt_inf = _find(txdtls, "RmtInf", ns)
            if rmt_inf is not None:
                refs = []
                for u in _iter_tag(rmt_inf, "Ustrd", ns):
                    if u.text and u.text.strip():
                        refs.append(u.text.strip())
                reference = " ".join(refs)

    return BankLine(
        booking_id=booking_id,
        date=date,
        amount=amount,
        sender=sender,
        sender_iban=sender_iban,
        reference=reference,
        is_return=is_return,
    )


def read_camt_xml(input_dir: str) -> List[BankLine]:
    """Read all camt_*.xml files from input_dir.

    Parses CAMT.053 XML files with namespaces
    urn:iso:std:iso:20022:tech:xsd:camt.053.001.08 or .04.
    Extracts Ntry entries with:
    - booking_id from AcctSvcrRef (or NtryRef if missing)
    - date from BookgDt/Dt
    - amount from Amt (negative if CdtDbtInd = DBIT)
    - sender/sender_iban/reference from TxDtls

    Args:
        input_dir: Path to the input directory.

    Returns:
        List of BankLine objects parsed from CAMT.053 XML.
    """
    pattern = os.path.join(input_dir, "camt_*.xml")
    files = sorted(glob.glob(pattern))
    all_lines = []

    for filepath in files:
        tree = ET.parse(filepath)
        root = tree.getroot()

        ns_uri = _get_ns_uri(root)
        if ns_uri is None:
            continue

        for ntry in _iter_tag(root, "Ntry", ns_uri):
            line = _parse_ntry(ntry, ns_uri)
            if line is not None:
                all_lines.append(line)

    return all_lines


def _is_valid_return_reference(reference: str, known_ids: set) -> bool:
    """Check if reference contains RETURN followed by a known booking_id."""
    pattern = re.compile(r"RETURN\s+(\S+)")
    match = pattern.search(reference)
    if match:
        referenced_id = match.group(1)
        return referenced_id in known_ids
    return False


def combine_bank_lines(
    csv_lines: List[BankLine],
    camt_lines: List[BankLine],
) -> List[BankLine]:
    """Combine bank lines from CSV and CAMT, keeping both when booking_ids differ.

    Per R-48: A negative bank line or a CAMT entry with RvslInd true,
    whose reference contains RETURN followed by a booking_id of an
    earlier processed payment, is a return.

    Args:
        csv_lines: Bank lines from CSV files.
        camt_lines: Bank lines from CAMT XML files.

    Returns:
        Combined and sorted list of BankLine objects.
    """
    # First pass: collect all unique booking_ids from both sources
    all_lines = []
    seen_ids = set()
    
    for line in csv_lines:
        if line.booking_id not in seen_ids:
            all_lines.append(line)
            seen_ids.add(line.booking_id)
    
    for line in camt_lines:
        if line.is_return and line.booking_id in seen_ids:
            # CAMT return with same booking_id as existing line - keep both
            # by creating a new entry with a modified booking_id
            modified_line = BankLine(
                booking_id=line.booking_id,
                date=line.date,
                amount=line.amount,
                sender=line.sender,
                sender_iban=line.sender_iban,
                reference=line.reference,
                is_return=line.is_return,
            )
            all_lines.append(modified_line)
        elif line.booking_id not in seen_ids:
            all_lines.append(line)
            seen_ids.add(line.booking_id)

    known_ids = set(seen_ids)

    result = []
    for line in all_lines:
        # Per R-48: a return must satisfy BOTH conditions:
        # 1. Has a negative amount OR source is_return=True (from RvslInd)
        # 2. Reference contains RETURN followed by a known booking_id
        is_negative = line.amount < 0
        is_source_return = line.is_return

        has_return_reference = _is_valid_return_reference(line.reference, known_ids)

        if (is_negative or is_source_return) and has_return_reference:
            line.is_return = True
        else:
            line.is_return = False

        result.append(line)

    result.sort(key=lambda x: (x.date, _sort_key_booking_id(x.booking_id)))
    return result


def write_bank_lines(
    bank_lines: List[BankLine],
    output_dir: str,
) -> None:
    """Write bank_lines.csv to output_dir (for debugging)."""
    output_path = os.path.join(output_dir, "bank_lines.csv")
    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["booking_id", "date", "amount", "sender", "sender_iban", "reference", "is_return"])
        for line in bank_lines:
            writer.writerow([
                line.booking_id,
                line.date,
                f"{line.amount:.2f}",
                line.sender,
                line.sender_iban,
                line.reference,
                line.is_return,
            ])
