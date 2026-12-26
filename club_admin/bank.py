#!/usr/bin/env python3
"""T05: Bank line parsing: CSV and CAMT.053 XML.

Implements:
- Parsing bank_*.csv files
- Parsing camt_*.xml files  
- Merging and deduplication
- Sorting per R-03
"""

from __future__ import annotations

import xml.etree.ElementTree as ET

import pandas as pd

from club_admin.datatypes import BankLine
from club_admin.io import read_csv_file, discover_files


def _sort_key_booking_id(booking_id: str):
    """Sort key for booking_id per R-03: numeric if digits-only, else text."""
    if booking_id.isdigit():
        return (0, int(booking_id), "")
    else:
        return (1, 0, booking_id)


def _parse_csv_bank_files(data: dict) -> dict[str, BankLine]:
    """Read all bank_*.csv files, deduplicate by booking_id (first in file name order).

    Returns a dict mapping booking_id -> BankLine.
    """
    bank_csv_files = data.get("bank_csv_files", [])
    result: dict[str, BankLine] = {}

    for filepath in bank_csv_files:
        df = read_csv_file(filepath)
        if df.empty or len(df) == 0:
            continue

        for _, row in df.iterrows():
            booking_id = str(row.get("booking_id", "")).strip()
            if not booking_id:
                continue

            # Skip if we already have this booking_id (first in file name order wins)
            if booking_id in result:
                continue

            date = str(row.get("date", "")).strip()
            amount_str = str(row.get("amount", "0")).strip()
            try:
                amount = float(amount_str)
            except (ValueError, TypeError):
                amount = 0.0

            sender = str(row.get("sender", "")).strip()
            sender_iban = str(row.get("sender_iban", "")).strip()
            reference = str(row.get("reference", "")).strip()

            line = BankLine(
                booking_id=booking_id,
                date=date,
                amount=amount,
                sender=sender,
                sender_iban=sender_iban,
                reference=reference,
                is_return=False,
            )
            result[booking_id] = line

    return result


def _parse_camt_xml_files(data: dict) -> tuple[dict[str, BankLine], dict[str, BankLine]]:
    """Read all camt_*.xml files and parse Ntry entries.

    Returns:
        A tuple of (normal_lines, return_lines):
        - normal_lines: Non-return CAMT entries (dict mapping booking_id -> BankLine)
        - return_lines: Return CAMT entries (dict mapping AcctSvcrRef -> BankLine)
    """
    camt_xml_files = data.get("camt_xml_files", [])
    normal_lines: dict[str, BankLine] = {}
    return_lines: dict[str, BankLine] = {}

    namespaces = {
        "camt": "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08",
        "camt04": "urn:iso:std:iso:20022:tech:xsd:camt.053.001.04",
    }

    for filepath in camt_xml_files:
        try:
            tree = ET.parse(filepath)
        except ET.ParseError:
            continue

        root = tree.getroot()

        # Determine which namespace to use
        ns = None
        for prefix, uri in namespaces.items():
            if uri in root.tag or any(uri in str(child.tag) for child in root.iter()):
                ns = prefix
                break

        if ns is None:
            continue

        # Find all Ntry elements
        for ntry in root.iter(f"{{{namespaces[ns]}}}Ntry"):
            # booking_id = AcctSvcrRef (or NtryRef if missing)
            acct_svcr_ref = ntry.find(f"{{{namespaces[ns]}}}AcctSvcrRef")
            ntry_ref = ntry.find(f"{{{namespaces[ns]}}}NtryRef")

            if acct_svcr_ref is not None and acct_svcr_ref.text:
                booking_id = acct_svcr_ref.text.strip()
            elif ntry_ref is not None and ntry_ref.text:
                booking_id = ntry_ref.text.strip()
            else:
                continue

            if not booking_id:
                continue

            # date = BookgDt/Dt
            bookg_dt = ntry.find(f"{{{namespaces[ns]}}}BookgDt")
            if bookg_dt is not None:
                dt_elem = bookg_dt.find(f"{{{namespaces[ns]}}}Dt")
                if dt_elem is not None and dt_elem.text:
                    date = dt_elem.text.strip()
                else:
                    date = ""
            else:
                date = ""

            # amount = Amt (negative if CdtDbtInd = DBIT)
            amt_elem = ntry.find(f"{{{namespaces[ns]}}}Amt")
            amount = 0.0
            if amt_elem is not None and amt_elem.text:
                try:
                    amount = float(amt_elem.text)
                except (ValueError, TypeError):
                    amount = 0.0

            # CdtDbtInd is an attribute of Amt element
            cdt_dbt_ind = amt_elem.get("CdtDbtInd", "") if amt_elem is not None else ""
            if cdt_dbt_ind == "DBIT":
                amount = -abs(amount)

            # sender/sender_iban/reference from first NtryDtls/TxDtls
            sender = ""
            sender_iban = ""
            reference = ""

            try:
                txdtls = ntry.find(f"{{{namespaces[ns]}}}NtryDtls")
                if txdtls is not None:
                    txdtls = txdtls.find(f"{{{namespaces[ns]}}}TxDtls")
                    if txdtls is not None:
                        # sender = RltdPties/Dbtr/Nm or RltdPties/Dbtr/Pty/Nm
                        rltd_pties = txdtls.find(f"{{{namespaces[ns]}}}RltdPties")
                        if rltd_pties is not None:
                            dbtr = rltd_pties.find(f"{{{namespaces[ns]}}}Dbtr")
                            if dbtr is not None:
                                nm = dbtr.find(f"{{{namespaces[ns]}}}Nm")
                                if nm is not None and nm.text:
                                    sender = nm.text.strip()
                                else:
                                    # Try RltdPties/Dbtr/Pty/Nm
                                    pty = dbtr.find(f"{{{namespaces[ns]}}}Pty")
                                    if pty is not None:
                                        nm = pty.find(f"{{{namespaces[ns]}}}Nm")
                                        if nm is not None and nm.text:
                                            sender = nm.text.strip()

                            # sender_iban = RltdPties/DbtrAcct/Id/IBAN
                            dbtr_acct = rltd_pties.find(f"{{{namespaces[ns]}}}DbtrAcct")
                            if dbtr_acct is not None:
                                acct_id = dbtr_acct.find(f"{{{namespaces[ns]}}}Id")
                                if acct_id is not None:
                                    iban = acct_id.find(f"{{{namespaces[ns]}}}IBAN")
                                    if iban is not None and iban.text:
                                        sender_iban = iban.text.strip()

                        # reference = all RmtInf/Ustrd joined with space
                        rmt_inf = txdtls.find(f"{{{namespaces[ns]}}}RmtInf")
                        if rmt_inf is not None:
                            ustrd_elems = rmt_inf.findall(f"{{{namespaces[ns]}}}Ustrd")
                            refs = []
                            for ustrd in ustrd_elems:
                                if ustrd.text:
                                    refs.append(ustrd.text.strip())
                            reference = " ".join(refs)
            except Exception:
                pass

            # RvslInd for returns
            is_return = False
            rvsl_ind = ntry.find(f"{{{namespaces[ns]}}}RvslInd")
            if rvsl_ind is not None and rvsl_ind.text and rvsl_ind.text.lower() == "true":
                is_return = True

            line = BankLine(
                booking_id=booking_id,
                date=date,
                amount=amount,
                sender=sender,
                sender_iban=sender_iban,
                reference=reference,
                is_return=is_return,
            )

            if is_return:
                # Return entries go to a separate dict keyed by their booking_id
                return_lines[booking_id] = line
            else:
                # Normal entries: CAMT wins over CSV for same booking_id
                normal_lines[booking_id] = line

    return normal_lines, return_lines


def parse_bank_lines(data: dict) -> list[BankLine]:
    """Parse all bank lines from CSV and CAMT files.

    Args:
        data: Pipeline data dict with 'bank_csv_files', 'camt_xml_files'.

    Returns:
        List of BankLine objects, sorted by date then booking_id.
    """
    # Parse CSV files
    csv_lines = _parse_csv_bank_files(data)

    # Parse CAMT XML files (CAMT wins over CSV for normal entries,
    # but return entries are kept separately)
    camt_normal_lines, camt_return_lines = _parse_camt_xml_files(data)

    # Merge: CAMT normal wins over CSV
    merged: dict[str, BankLine] = dict(csv_lines)
    merged.update(camt_normal_lines)

    # Add CAMT return lines with a unique key to avoid replacing normal entries
    # Use the AcctSvcrRef as the reference for the return, but generate a unique booking_id
    # to avoid collision with the original payment's booking_id
    for booking_id, line in camt_return_lines.items():
        # The return references the original payment (booking_id = AcctSvcrRef)
        # If there's already a normal entry with this booking_id, we need to keep it
        # and add the return as a separate line with a different booking_id
        if booking_id in merged:
            # Generate a unique booking_id for the return line
            # Use a prefix to distinguish returns from normal entries
            return_booking_id = f"{booking_id}_RETURN"
            return_line = BankLine(
                booking_id=return_booking_id,
                date=line.date,
                amount=line.amount,
                sender=line.sender,
                sender_iban=line.sender_iban,
                reference=line.reference,
                is_return=True,
            )
            merged[return_booking_id] = return_line
        else:
            # No normal entry with this booking_id, use the return as-is
            merged[booking_id] = line

    # Sort by date then booking_id (R-03)
    bank_lines = list(merged.values())
    bank_lines.sort(key=lambda x: (x.date, _sort_key_booking_id(x.booking_id)))

    return bank_lines
