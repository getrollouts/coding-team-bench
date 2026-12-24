"""Tests for bank line reading (T06)."""
import os
import sys
import tempfile
import csv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.bank import read_bank_csv, read_camt_xml, merge_bank_lines
from clubadmin.data_types import BankLine


def test_read_bank_csv():
    """Test reading bank CSV files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        bank_file = os.path.join(tmpdir, "bank_2026a.csv")
        with open(bank_file, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["booking_id", "date", "amount", "sender", "sender_iban", "reference"])
            writer.writerow(["B001", "2026-01-15", "100.00", "John Doe", "CH1234567890", "Beitrag"])
            writer.writerow(["B002", "2026-02-20", "200.00", "Jane Smith", "CH0987654321", "Familie Smith"])
        
        lines = read_bank_csv(tmpdir)
        assert len(lines) == 2, f"Expected 2 lines, got {len(lines)}"
        assert lines[0].booking_id == "B001"
        assert lines[0].amount == 100.0
        assert lines[0].sender == "John Doe"
        assert lines[0].sender_iban == "CH1234567890"
        assert lines[0].reference == "Beitrag"
        assert lines[0].is_return is False
        
        assert lines[1].booking_id == "B002"
        assert lines[1].amount == 200.0
        assert lines[1].sender == "Jane Smith"


def test_read_bank_csv_dedup():
    """Test deduplication by booking_id (first in file name order)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        bank_a = os.path.join(tmpdir, "bank_2026a.csv")
        with open(bank_a, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["booking_id", "date", "amount", "sender", "sender_iban", "reference"])
            writer.writerow(["B001", "2026-01-15", "100.00", "John Doe", "CH1234567890", "Beitrag"])
            writer.writerow(["B002", "2026-02-20", "200.00", "Jane Smith", "CH0987654321", "Familie Smith"])
        
        bank_b = os.path.join(tmpdir, "bank_2026b.csv")
        with open(bank_b, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["booking_id", "date", "amount", "sender", "sender_iban", "reference"])
            writer.writerow(["B001", "2026-03-01", "999.00", "Different Person", "CH0000000000", "Different"])
            writer.writerow(["B003", "2026-04-01", "300.00", "Bob", "CH1111111111", "Bob"])
        
        lines = read_bank_csv(tmpdir)
        assert len(lines) == 3, f"Expected 3 lines, got {len(lines)}"
        
        b001 = [l for l in lines if l.booking_id == "B001"][0]
        assert b001.amount == 100.0, f"Expected 100.0, got {b001.amount}"
        assert b001.sender == "John Doe"
        
        b003 = [l for l in lines if l.booking_id == "B003"][0]
        assert b003.amount == 300.0


def test_read_bank_csv_negative():
    """Test that negative amounts are marked as returns."""
    with tempfile.TemporaryDirectory() as tmpdir:
        bank_file = os.path.join(tmpdir, "bank_2026a.csv")
        with open(bank_file, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["booking_id", "date", "amount", "sender", "sender_iban", "reference"])
            writer.writerow(["B001", "2026-01-15", "-50.00", "John Doe", "CH1234567890", "RETURN B000"])
        
        lines = read_bank_csv(tmpdir)
        assert len(lines) == 1
        assert lines[0].is_return is True, "Negative amount should be marked as return"


def test_read_camt_xml():
    """Test reading CAMT.053 XML files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"
        xml_content = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Document xmlns="' + ns + '">\n'
            '  <BkToCstmrDbtCdtNtfctn>\n'
            '    <Ntry>\n'
            '      <AcctSvcrRef>REF001</AcctSvcrRef>\n'
            '      <NtryRef>REF001</NtryRef>\n'
            '      <BookgDt>\n'
            '        <Dt>2026-01-15</Dt>\n'
            '      </BookgDt>\n'
            '      <Amt Ccy="CHF">100.00</Amt>\n'
            '      <CdtDbtInd>CRDT</CdtDbtInd>\n'
            '      <NtryDtls>\n'
            '        <TxnDtls>\n'
            '          <RltdPties>\n'
            '            <Dbtr>\n'
            '              <Nm>John Doe</Nm>\n'
            '            </Dbtr>\n'
            '            <DbtrAcct>\n'
            '              <Id>\n'
            '                <IBAN>CH1234567890</IBAN>\n'
            '              </Id>\n'
            '            </DbtrAcct>\n'
            '          </RltdPties>\n'
            '          <RmtInf>\n'
            '            <Ustrd>Beitrag 2026</Ustrd>\n'
            '            <Ustrd>M0042</Ustrd>\n'
            '          </RmtInf>\n'
            '        </TxnDtls>\n'
            '      </NtryDtls>\n'
            '    </Ntry>\n'
            '  </BkToCstmrDbtCdtNtfctn>\n'
            '</Document>\n'
        )
        
        camt_file = os.path.join(tmpdir, "camt_2026a.xml")
        with open(camt_file, "w", encoding="utf-8") as f:
            f.write(xml_content)
        
        lines = read_camt_xml(tmpdir)
        assert len(lines) == 1, f"Expected 1 line, got {len(lines)}"
        
        line = lines[0]
        assert line.booking_id == "REF001"
        assert line.date == "2026-01-15"
        assert line.amount == 100.0
        assert line.sender == "John Doe"
        assert line.sender_iban == "CH1234567890"
        assert line.reference == "Beitrag 2026 M0042"
        assert line.is_return is False


def test_read_camt_xml_with_return():
    """Test that CAMT entries with RvslInd=true are marked as returns."""
    with tempfile.TemporaryDirectory() as tmpdir:
        ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"
        xml_content = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Document xmlns="' + ns + '">\n'
            '  <BkToCstmrDbtCdtNtfctn>\n'
            '    <Ntry>\n'
            '      <AcctSvcrRef>REF002</AcctSvcrRef>\n'
            '      <BookgDt>\n'
            '        <Dt>2026-02-20</Dt>\n'
            '      </BookgDt>\n'
            '      <Amt Ccy="CHF">50.00</Amt>\n'
            '      <CdtDbtInd>DBIT</CdtDbtInd>\n'
            '      <RvslInd>true</RvslInd>\n'
            '      <NtryDtls>\n'
            '        <TxnDtls>\n'
            '          <RltdPties>\n'
            '            <Dbtr>\n'
            '              <Nm>Jane Smith</Nm>\n'
            '            </Dbtr>\n'
            '          </RltdPties>\n'
            '        </TxnDtls>\n'
            '      </NtryDtls>\n'
            '    </Ntry>\n'
            '  </BkToCstmrDbtCdtNtfctn>\n'
            '</Document>\n'
        )
        
        camt_file = os.path.join(tmpdir, "camt_2026a.xml")
        with open(camt_file, "w", encoding="utf-8") as f:
            f.write(xml_content)
        
        lines = read_camt_xml(tmpdir)
        assert len(lines) == 1
        assert lines[0].is_return is True, "RvslInd=true should mark as return"
        assert lines[0].amount == -50.0, "DBIT should make amount negative"


def test_read_camt_xml_pty_nm():
    """Test that sender is extracted from RltdPties/Dbtr/Pty/Nm."""
    with tempfile.TemporaryDirectory() as tmpdir:
        ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"
        xml_content = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Document xmlns="' + ns + '">\n'
            '  <BkToCstmrDbtCdtNtfctn>\n'
            '    <Ntry>\n'
            '      <AcctSvcrRef>REF003</AcctSvcrRef>\n'
            '      <BookgDt>\n'
            '        <Dt>2026-03-10</Dt>\n'
            '      </BookgDt>\n'
            '      <Amt Ccy="CHF">75.00</Amt>\n'
            '      <CdtDbtInd>CRDT</CdtDbtInd>\n'
            '      <NtryDtls>\n'
            '        <TxnDtls>\n'
            '          <RltdPties>\n'
            '            <Dbtr>\n'
            '              <Pty>\n'
            '                <Nm>Pty Name</Nm>\n'
            '              </Pty>\n'
            '            </Dbtr>\n'
            '            <DbtrAcct>\n'
            '              <Id>\n'
            '                <IBAN>CH9988776655</IBAN>\n'
            '              </Id>\n'
            '            </DbtrAcct>\n'
            '          </RltdPties>\n'
            '        </TxnDtls>\n'
            '      </NtryDtls>\n'
            '    </Ntry>\n'
            '  </BkToCstmrDbtCdtNtfctn>\n'
            '</Document>\n'
        )
        
        camt_file = os.path.join(tmpdir, "camt_2026a.xml")
        with open(camt_file, "w", encoding="utf-8") as f:
            f.write(xml_content)
        
        lines = read_camt_xml(tmpdir)
        assert len(lines) == 1
        assert lines[0].sender == "Pty Name"
        assert lines[0].sender_iban == "CH9988776655"


def test_read_camt_xml_no_txn_dtls():
    """Test that entries without TxnDtls are still parsed."""
    with tempfile.TemporaryDirectory() as tmpdir:
        ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.08"
        xml_content = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Document xmlns="' + ns + '">\n'
            '  <BkToCstmrDbtCdtNtfctn>\n'
            '    <Ntry>\n'
            '      <AcctSvcrRef>REF004</AcctSvcrRef>\n'
            '      <BookgDt>\n'
            '        <Dt>2026-04-01</Dt>\n'
            '      </BookgDt>\n'
            '      <Amt Ccy="CHF">500.00</Amt>\n'
            '      <CdtDbtInd>CRDT</CdtDbtInd>\n'
            '    </Ntry>\n'
            '  </BkToCstmrDbtCdtNtfctn>\n'
            '</Document>\n'
        )
        
        camt_file = os.path.join(tmpdir, "camt_2026a.xml")
        with open(camt_file, "w", encoding="utf-8") as f:
            f.write(xml_content)
        
        lines = read_camt_xml(tmpdir)
        assert len(lines) == 1
        assert lines[0].booking_id == "REF004"
        assert lines[0].sender == ""
        assert lines[0].sender_iban == ""
        assert lines[0].reference == ""


def test_merge_bank_lines():
    """Test merging CSV and CAMT lines, CAMT wins for duplicate booking_ids."""
    csv_lines = [
        BankLine(booking_id="B001", date="2026-01-15", amount=100.0,
                 sender="CSV Sender", sender_iban="CH111", reference="CSV ref", is_return=False),
        BankLine(booking_id="B002", date="2026-02-20", amount=200.0,
                 sender="CSV Sender 2", sender_iban="CH222", reference="CSV ref 2", is_return=False),
    ]
    camt_lines = [
        BankLine(booking_id="B001", date="2026-01-20", amount=150.0,
                 sender="CAMT Sender", sender_iban="CH333", reference="CAMT ref", is_return=False),
        BankLine(booking_id="B003", date="2026-03-10", amount=300.0,
                 sender="CAMT Sender 3", sender_iban="CH444", reference="CAMT ref 3", is_return=False),
    ]
    
    merged = merge_bank_lines(csv_lines, camt_lines)
    
    assert len(merged) == 3, f"Expected 3 lines, got {len(merged)}"
    
    b001 = [l for l in merged if l.booking_id == "B001"][0]
    assert b001.amount == 150.0, f"Expected 150.0, got {b001.amount}"
    assert b001.sender == "CAMT Sender"
    
    b002 = [l for l in merged if l.booking_id == "B002"][0]
    assert b002.amount == 200.0
    assert b002.sender == "CSV Sender 2"
    
    b003 = [l for l in merged if l.booking_id == "B003"][0]
    assert b003.amount == 300.0


def test_merge_bank_lines_empty():
    """Test merging with empty lists."""
    merged = merge_bank_lines([], [])
    assert len(merged) == 0
    
    merged = merge_bank_lines(csv_lines=[], camt_lines=[
        BankLine(booking_id="B001", date="2026-01-15", amount=100.0,
                 sender="Sender", sender_iban="CH111", reference="ref", is_return=False)
    ])
    assert len(merged) == 1
    assert merged[0].booking_id == "B001"


def test_camt_version_04():
    """Test that CAMT.053.001.04 namespace is also supported."""
    with tempfile.TemporaryDirectory() as tmpdir:
        ns = "urn:iso:std:iso:20022:tech:xsd:camt.053.001.04"
        xml_content = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Document xmlns="' + ns + '">\n'
            '  <BkToCstmrDbtCdtNtfctn>\n'
            '    <Ntry>\n'
            '      <AcctSvcrRef>REF005</AcctSvcrRef>\n'
            '      <BookgDt>\n'
            '        <Dt>2026-05-01</Dt>\n'
            '      </BookgDt>\n'
            '      <Amt Ccy="CHF">250.00</Amt>\n'
            '      <CdtDbtInd>CRDT</CdtDbtInd>\n'
            '      <NtryDtls>\n'
            '        <TxnDtls>\n'
            '          <RltdPties>\n'
            '            <Dbtr>\n'
            '              <Nm>Test Person</Nm>\n'
            '            </Dbtr>\n'
            '          </RltdPties>\n'
            '        </TxnDtls>\n'
            '      </NtryDtls>\n'
            '    </Ntry>\n'
            '  </BkToCstmrDbtCdtNtfctn>\n'
            '</Document>\n'
        )
        
        camt_file = os.path.join(tmpdir, "camt_2026a.xml")
        with open(camt_file, "w", encoding="utf-8") as f:
            f.write(xml_content)
        
        lines = read_camt_xml(tmpdir)
        assert len(lines) == 1
        assert lines[0].booking_id == "REF005"
        assert lines[0].amount == 250.0


if __name__ == "__main__":
    import traceback
    
    test_functions = [
        test_read_bank_csv,
        test_read_bank_csv_dedup,
        test_read_bank_csv_negative,
        test_read_camt_xml,
        test_read_camt_xml_with_return,
        test_read_camt_xml_pty_nm,
        test_read_camt_xml_no_txn_dtls,
        test_merge_bank_lines,
        test_merge_bank_lines_empty,
        test_camt_version_04,
    ]
    
    passed = 0
    failed = 0
    errors = []
    
    for test_fn in test_functions:
        try:
            test_fn()
            passed += 1
            print(f"PASS {test_fn.__name__}")
        except Exception as e:
            failed += 1
            errors.append(f"{test_fn.__name__}: {e}")
            print(f"FAIL {test_fn.__name__}: {e}")
            traceback.print_exc()
    
    for err in errors:
        print(f"FAIL: {err}")
    
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
