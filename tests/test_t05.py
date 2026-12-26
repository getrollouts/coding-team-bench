#!/usr/bin/env python3
"""Tests for T05: Bank line parsing: CSV and CAMT.053 XML."""

import os
import sys
import tempfile
import csv
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.bank import parse_bank_lines, _sort_key_booking_id
from club_admin.datatypes import BankLine


def test_sort_key_booking_id():
    """Test R-03 sorting: numeric if digits-only, else text."""
    # Numeric IDs should sort as numbers
    assert _sort_key_booking_id("100") < _sort_key_booking_id("200")
    assert _sort_key_booking_id("99") < _sort_key_booking_id("100")
    
    # Text IDs should sort as strings
    assert _sort_key_booking_id("ABC") < _sort_key_booking_id("DEF")
    
    # Numeric IDs sort before text IDs
    assert _sort_key_booking_id("100") < _sort_key_booking_id("A")
    assert _sort_key_booking_id("100") < _sort_key_booking_id("B")


def test_parse_csv_bank_files():
    """Test parsing of bank CSV files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create two bank CSV files
        csv1 = os.path.join(tmpdir, "bank_01.csv")
        csv2 = os.path.join(tmpdir, "bank_02.csv")
        
        with open(csv1, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["booking_id", "date", "amount", "sender", "sender_iban", "reference"])
            writer.writerow(["B001", "2026-01-15", "100.00", "Alice", "CH1234", "Ref1"])
            writer.writerow(["B002", "2026-02-20", "200.00", "Bob", "CH5678", "Ref2"])
        
        with open(csv2, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["booking_id", "date", "amount", "sender", "sender_iban", "reference"])
            writer.writerow(["B001", "2026-03-01", "999.00", "Different", "CH9999", "Different"])  # duplicate
            writer.writerow(["B003", "2026-03-10", "300.00", "Charlie", "CH0000", "Ref3"])
        
        data = {"bank_csv_files": [csv1, csv2], "camt_xml_files": []}
        result = parse_bank_lines(data)
        
        # Should have 3 unique booking_ids (B001 deduped)
        assert len(result) == 3
        
        # B001 should come from first file (bank_01.csv)
        b001 = [b for b in result if b.booking_id == "B001"][0]
        assert b001.amount == 100.00
        assert b001.sender == "Alice"
        assert b001.date == "2026-01-15"


def test_parse_camt_xml_files():
    """Test parsing of CAMT.053 XML files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_file = os.path.join(tmpdir, "camt_01.xml")
        
        ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"
        
        xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <FIToFIPmtStsRpt>
    <GrpHdr/>
    <Ntry>
      <AcctSvcrRef>REF001</AcctSvcrRef>
      <BookgDt><Dt>2026-05-15</Dt></BookgDt>
      <Amt CdtDbtInd="CRDT">500.00</Amt>
      <NtryDtls>
        <TxDtls>
          <RltdPties>
            <Dbtr><Nm>XML Sender</Nm></Dbtr>
            <DbtrAcct><Id><IBAN>CH1234567890</IBAN></Id></DbtrAcct>
          </RltdPties>
          <RmtInf><Ustrd>XML Reference</Ustrd></RmtInf>
        </TxDtls>
      </NtryDtls>
    </Ntry>
  </FIToFIPmtStsRpt>
</Document>"""
        
        with open(camt_file, "w", encoding="utf-8") as f:
            f.write(xml_content)
        
        data = {"bank_csv_files": [], "camt_xml_files": [camt_file]}
        result = parse_bank_lines(data)
        
        assert len(result) == 1
        line = result[0]
        assert line.booking_id == "REF001"
        assert line.date == "2026-05-15"
        assert line.amount == 500.00
        assert line.sender == "XML Sender"
        assert line.sender_iban == "CH1234567890"
        assert line.reference == "XML Reference"
        assert line.is_return is False


def test_camt_return():
    """Test that RvslInd=true marks a return."""
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_file = os.path.join(tmpdir, "camt_ret.xml")
        
        ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"
        
        xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <FIToFIPmtStsRpt>
    <GrpHdr/>
    <Ntry>
      <AcctSvcrRef>RET001</AcctSvcrRef>
      <BookgDt><Dt>2026-06-01</Dt></BookgDt>
      <Amt CdtDbtInd="DBIT">50.00</Amt>
      <RvslInd>true</RvslInd>
      <NtryDtls>
        <TxDtls>
          <RltdPties>
            <Dbtr><Nm>Return Sender</Nm></Dbtr>
          </RltdPties>
        </TxDtls>
      </NtryDtls>
    </Ntry>
  </FIToFIPmtStsRpt>
</Document>"""
        
        with open(camt_file, "w", encoding="utf-8") as f:
            f.write(xml_content)
        
        data = {"bank_csv_files": [], "camt_xml_files": [camt_file]}
        result = parse_bank_lines(data)
        
        assert len(result) == 1
        assert result[0].is_return is True


def test_camt_dbit_negative():
    """Test that DBIT makes amount negative."""
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_file = os.path.join(tmpdir, "camt_dbit.xml")
        
        ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"
        
        xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <FIToFIPmtStsRpt>
    <GrpHdr/>
    <Ntry>
      <AcctSvcrRef>DBIT001</AcctSvcrRef>
      <BookgDt><Dt>2026-07-01</Dt></BookgDt>
      <Amt CdtDbtInd="DBIT">75.00</Amt>
      <NtryDtls>
        <TxDtls>
          <RltdPties>
            <Dbtr><Nm>Debtor</Nm></Dbtr>
          </RltdPties>
        </TxDtls>
      </NtryDtls>
    </Ntry>
  </FIToFIPmtStsRpt>
</Document>"""
        
        with open(camt_file, "w", encoding="utf-8") as f:
            f.write(xml_content)
        
        data = {"bank_csv_files": [], "camt_xml_files": [camt_file]}
        result = parse_bank_lines(data)
        
        assert len(result) == 1
        assert result[0].amount == -75.00


def test_camt_wins_over_csv():
    """Test that CAMT data wins over CSV for same booking_id."""
    with tempfile.TemporaryDirectory() as tmpdir:
        csv_file = os.path.join(tmpdir, "bank_01.csv")
        camt_file = os.path.join(tmpdir, "camt_01.xml")
        
        # CSV file with booking_id B001
        with open(csv_file, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["booking_id", "date", "amount", "sender", "sender_iban", "reference"])
            writer.writerow(["B001", "2026-01-01", "100.00", "CSV Sender", "CH0000", "CSV Ref"])
        
        # CAMT file with same booking_id B001
        ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"
        xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <FIToFIPmtStsRpt>
    <GrpHdr/>
    <Ntry>
      <AcctSvcrRef>B001</AcctSvcrRef>
      <BookgDt><Dt>2026-12-31</Dt></BookgDt>
      <Amt CdtDbtInd="CRDT">200.00</Amt>
      <NtryDtls>
        <TxDtls>
          <RltdPties>
            <Dbtr><Nm>CAMT Sender</Nm></Dbtr>
            <DbtrAcct><Id><IBAN>CH1111</IBAN></Id></DbtrAcct>
          </RltdPties>
          <RmtInf><Ustrd>CAMT Ref</Ustrd>
<Ustrd>Second ref</Ustrd></RmtInf>
        </TxDtls>
      </NtryDtls>
    </Ntry>
  </FIToFIPmtStsRpt>
</Document>"""
        
        with open(camt_file, "w", encoding="utf-8") as f:
            f.write(xml_content)
        
        data = {"bank_csv_files": [csv_file], "camt_xml_files": [camt_file]}
        result = parse_bank_lines(data)
        
        assert len(result) == 1
        line = result[0]
        # CAMT should win
        assert line.amount == 200.00
        assert line.sender == "CAMT Sender"
        assert line.sender_iban == "CH1111"
        assert line.reference == "CAMT Ref Second ref"
        assert line.date == "2026-12-31"


def test_empty_files():
    """Test handling of empty/missing files."""
    data = {"bank_csv_files": [], "camt_xml_files": []}
    result = parse_bank_lines(data)
    assert result == []


def test_sorting_by_date_and_booking_id():
    """Test that bank lines are sorted by date then booking_id per R-03."""
    with tempfile.TemporaryDirectory() as tmpdir:
        csv_file = os.path.join(tmpdir, "bank_01.csv")
        
        with open(csv_file, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["booking_id", "date", "amount", "sender", "sender_iban", "reference"])
            writer.writerow(["B002", "2026-01-15", "100.00", "A", "", ""])
            writer.writerow(["B001", "2026-01-15", "200.00", "B", "", ""])
            writer.writerow(["B003", "2026-02-01", "300.00", "C", "", ""])
            writer.writerow(["B001", "2026-01-15", "999.00", "D", "", ""])  # duplicate, later in file
        
        data = {"bank_csv_files": [csv_file], "camt_xml_files": []}
        result = parse_bank_lines(data)
        
        # B001 should appear only once (from first row, amount 100)
        b001_count = sum(1 for b in result if b.booking_id == "B001")
        assert b001_count == 1
        
        # Check sorting: same date -> B001 before B002
        dates_booking_ids = [(b.date, b.booking_id) for b in result]
        assert dates_booking_ids[0] == ("2026-01-15", "B001")
        assert dates_booking_ids[1] == ("2026-01-15", "B002")
        assert dates_booking_ids[2] == ("2026-02-01", "B003")


def test_multiple_references_in_camt():
    """Test that multiple Ustrd elements are joined with space."""
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_file = os.path.join(tmpdir, "camt_multi.xml")
        
        ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"
        
        xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <FIToFIPmtStsRpt>
    <GrpHdr/>
    <Ntry>
      <AcctSvcrRef>REF001</AcctSvcrRef>
      <BookgDt><Dt>2026-05-15</Dt></BookgDt>
      <Amt CdtDbtInd="CRDT">100.00</Amt>
      <NtryDtls>
        <TxDtls>
          <RltdPties>
            <Dbtr><Nm>Sender</Nm></Dbtr>
          </RltdPties>
          <RmtInf><Ustrd>First part</Ustrd>
<Ustrd>Second part</Ustrd></RmtInf>
        </TxDtls>
      </NtryDtls>
    </Ntry>
  </FIToFIPmtStsRpt>
</Document>"""
        
        with open(camt_file, "w", encoding="utf-8") as f:
            f.write(xml_content)
        
        data = {"bank_csv_files": [], "camt_xml_files": [camt_file]}
        result = parse_bank_lines(data)
        
        assert len(result) == 1
        assert result[0].reference == "First part Second part"


def test_booking_id_from_ntry_ref():
    """Test that booking_id falls back to NtryRef when AcctSvcrRef is missing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_file = os.path.join(tmpdir, "camt_ntryref.xml")
        
        ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"
        
        xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <FIToFIPmtStsRpt>
    <GrpHdr/>
    <Ntry>
      <NtryRef>NTRY001</NtryRef>
      <BookgDt><Dt>2026-05-15</Dt></BookgDt>
      <Amt CdtDbtInd="CRDT">100.00</Amt>
      <NtryDtls>
        <TxDtls>
          <RltdPties>
            <Dbtr><Nm>Sender</Nm></Dbtr>
          </RltdPties>
        </TxDtls>
      </NtryDtls>
    </Ntry>
  </FIToFIPmtStsRpt>
</Document>"""
        
        with open(camt_file, "w", encoding="utf-8") as f:
            f.write(xml_content)
        
        data = {"bank_csv_files": [], "camt_xml_files": [camt_file]}
        result = parse_bank_lines(data)
        
        assert len(result) == 1
        assert result[0].booking_id == "NTRY001"


def test_camt04_namespace():
    """Test parsing with .04 namespace."""
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_file = os.path.join(tmpdir, "camt_04.xml")
        
        ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.04"
        
        xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.04">
  <FIToFIPmtStsRpt>
    <GrpHdr/>
    <Ntry>
      <AcctSvcrRef>REF04</AcctSvcrRef>
      <BookgDt><Dt>2026-05-15</Dt></BookgDt>
      <Amt CdtDbtInd="CRDT">100.00</Amt>
      <NtryDtls>
        <TxDtls>
          <RltdPties>
            <Dbtr><Nm>Sender04</Nm></Dbtr>
          </RltdPties>
        </TxDtls>
      </NtryDtls>
    </Ntry>
  </FIToFIPmtStsRpt>
</Document>"""
        
        with open(camt_file, "w", encoding="utf-8") as f:
            f.write(xml_content)
        
        data = {"bank_csv_files": [], "camt_xml_files": [camt_file]}
        result = parse_bank_lines(data)
        
        assert len(result) == 1
        assert result[0].booking_id == "REF04"
        assert result[0].sender == "Sender04"


if __name__ == "__main__":
    tests = [
        test_sort_key_booking_id,
        test_parse_csv_bank_files,
        test_parse_camt_xml_files,
        test_camt_return,
        test_camt_dbit_negative,
        test_camt_wins_over_csv,
        test_empty_files,
        test_sorting_by_date_and_booking_id,
        test_multiple_references_in_camt,
        test_booking_id_from_ntry_ref,
        test_camt04_namespace,
    ]
    
    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            failed += 1
    
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
