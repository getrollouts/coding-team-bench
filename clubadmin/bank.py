"""Bank line reading (CSV and CAMT.053) (T06)."""
from __future__ import annotations

import os
import glob
import csv
import xml.etree.ElementTree as ET
from decimal import Decimal, ROUND_HALF_UP

from clubadmin.data_types import BankLine


def _round_amount(amount) -> float:
    """Round an amount to 2 decimal places, half up."""
    return float(Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def read_bank_csv(input_dir: str) -> list[BankLine]:
    """Read all bank_*.csv files.
    
    Columns: booking_id, date, amount, sender, sender_iban, reference.
    Deduplicate by booking_id (first in file name order).
    """
    pattern = os.path.join(input_dir, "bank_*.csv")
    files = sorted(glob.glob(pattern))
    
    seen_booking_ids = set()
    result = []
    
    for filepath in files:
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                booking_id = row["booking_id"].strip()
                if booking_id in seen_booking_ids:
                    continue
                seen_booking_ids.add(booking_id)
                
                amount = _round_amount(row["amount"].strip())
                
                bank_line = BankLine(
                    booking_id=booking_id,
                    date=row["date"].strip(),
                    amount=amount,
                    sender=row["sender"].strip(),
                    sender_iban=row["sender_iban"].strip(),
                    reference=row["reference"].strip(),
                    is_return=(amount < 0),
                )
                result.append(bank_line)
    
    return result


def _extract_namespace(root) -> str:
    """Extract the XML namespace from the root tag.
    
    Example: if root.tag is '{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}Document',
    returns '{urn:iso:std:iso:20022:tech:xsd:camt.053.001.08}'.
    """
    tag = root.tag
    if "}" in tag:
        parts = tag.split("}", 1)
        return parts[0] + "}"
    return ""


def read_camt_xml(input_dir: str) -> list[BankLine]:
    """Read all camt_*.xml files.
    
    Parse XML with namespace urn:iso:std:iso:20022:tech:xsd:camt.053.001.08 or .04.
    Extract Ntry details:
    - booking_id: AcctSvcrRef or NtryRef
    - date: BookgDt/Dt
    - amount: Amt (negative if CdtDbtInd = DBIT)
    - sender/sender_iban/reference from first Txn details
    - RvslInd = true marks a return
    """
    pattern = os.path.join(input_dir, "camt_*.xml")
    files = sorted(glob.glob(pattern))
    
    result = []
    
    for filepath in files:
        tree = ET.parse(filepath)
        root = tree.getroot()
        ns = _extract_namespace(root)
        
        for ntry in root.iter(ns + "Ntry"):
            # booking_id: AcctSvcrRef or NtryRef
            acct_svcr_ref = ntry.find(ns + "AcctSvcrRef")
            ntry_ref = ntry.find(ns + "NtryRef")
            
            if acct_svcr_ref is not None and acct_svcr_ref.text:
                booking_id = acct_svcr_ref.text.strip()
            elif ntry_ref is not None and ntry_ref.text:
                booking_id = ntry_ref.text.strip()
            else:
                continue
            
            # date: BookgDt/Dt
            bookg_dt = ntry.find(ns + "BookgDt")
            if bookg_dt is not None:
                dt_elem = bookg_dt.find(ns + "Dt")
                if dt_elem is not None and dt_elem.text:
                    date = dt_elem.text.strip()
                else:
                    continue
            else:
                continue
            
            # amount: Amt
            amt_elem = ntry.find(ns + "Amt")
            if amt_elem is None or amt_elem.text is None:
                continue
            amount = _round_amount(amt_elem.text)
            
            # Check CdtDbtInd
            cdt_dbt_ind = ntry.find(ns + "CdtDbtInd")
            if cdt_dbt_ind is not None and cdt_dbt_ind.text == "DBIT":
                amount = -abs(amount)
            
            # RvslInd: true marks a return
            rvsl_ind = ntry.find(ns + "RvslInd")
            is_return = rvsl_ind is not None and rvsl_ind.text.lower() == "true"
            
            # If amount is negative and not already marked as return, mark as return
            if amount < 0 and not is_return:
                is_return = True
            
            # sender/sender_iban/reference from first Txn details
            txn_dtls = ntry.find(ns + "NtryDtls")
            if txn_dtls is not None:
                txns = txn_dtls.findall(ns + "TxnDtls")
            else:
                txns = []
            
            sender = ""
            sender_iban = ""
            reference = ""
            
            if txns:
                txn = txns[0]
                
                # RltdPties/Dbtr/Nm or RltdPties/Dbtr/Pty/Nm
                rltd_pties = txn.find(ns + "RltdPties")
                if rltd_pties is not None:
                    dbtr = rltd_pties.find(ns + "Dbtr")
                    if dbtr is not None:
                        nm = dbtr.find(ns + "Nm")
                        if nm is not None and nm.text:
                            sender = nm.text.strip()
                        else:
                            # Try RltdPties/Dbtr/Pty/Nm
                            pty = dbtr.find(ns + "Pty")
                            if pty is not None:
                                nm = pty.find(ns + "Nm")
                                if nm is not None and nm.text:
                                    sender = nm.text.strip()
                
                # RltdPties/DbtrAcct/Id/IBAN
                rltd_pties = txn.find(ns + "RltdPties")
                if rltd_pties is not None:
                    dbtr_acct = rltd_pties.find(ns + "DbtrAcct")
                    if dbtr_acct is not None:
                        id_elem = dbtr_acct.find(ns + "Id")
                        if id_elem is not None:
                            iban_elem = id_elem.find(ns + "IBAN")
                            if iban_elem is not None and iban_elem.text:
                                sender_iban = iban_elem.text.strip()
                
                # RmtInf/Ustrd - all joined with space
                rmt_inf = txn.find(ns + "RmtInf")
                if rmt_inf is not None:
                    ustrd_list = rmt_inf.findall(ns + "Ustrd")
                    refs = [u.text.strip() for u in ustrd_list if u.text]
                    reference = " ".join(refs)
            
            bank_line = BankLine(
                booking_id=booking_id,
                date=date,
                amount=amount,
                sender=sender,
                sender_iban=sender_iban,
                reference=reference,
                is_return=is_return,
            )
            result.append(bank_line)
    
    return result


def merge_bank_lines(
    csv_lines: list[BankLine],
    camt_lines: list[BankLine],
) -> list[BankLine]:
    """Merge bank lines, CAMT wins over CSV for duplicate booking_ids.
    
    Result is sorted by date, then booking_id (R-02).
    """
    merged = {}
    
    for line in csv_lines:
        merged[line.booking_id] = line
    
    for line in camt_lines:
        merged[line.booking_id] = line  # CAMT wins
    
    # Sort by date, then booking_id (R-02)
    return sorted(merged.values(), key=lambda line: (line.date, line.booking_id))
