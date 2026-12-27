"""Tests for T07: Bank input reading (CSV and CAMT.053)."""
import csv
import os
import tempfile
from clubadmin.data_types import BankLine
from clubadmin.payments import read_and_merge_bank_lines


def test_read_bank_csv_basic():
    from clubadmin.input_reader import read_bank_csv
    with tempfile.TemporaryDirectory() as tmpdir:
        with open(os.path.join(tmpdir, "bank_01.csv"), "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["booking_id", "date", "amount", "sender", "sender_iban", "reference"])
            writer.writerow(["B001", "2026-01-15", "100.00", "Alice", "CH12345", "Test ref"])
            writer.writerow(["B002", "2026-02-20", "-50.00", "Bob", "CH67890", "Return"])
        lines = read_bank_csv(tmpdir)
        assert len(lines) == 2
        assert lines[0].booking_id == "B001"
        assert lines[0].amount == 100.0
        assert lines[1].booking_id == "B002"
        assert lines[1].amount == -50.0


def test_read_bank_csv_dedup():
    from clubadmin.input_reader import read_bank_csv
    with tempfile.TemporaryDirectory() as tmpdir:
        with open(os.path.join(tmpdir, "bank_01.csv"), "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["booking_id", "date", "amount", "sender", "sender_iban", "reference"])
            writer.writerow(["B001", "2026-01-15", "100.00", "Alice", "CH12345", "First"])
        with open(os.path.join(tmpdir, "bank_02.csv"), "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["booking_id", "date", "amount", "sender", "sender_iban", "reference"])
            writer.writerow(["B001", "2026-02-20", "200.00", "Bob", "CH67890", "Second"])
        lines = read_bank_csv(tmpdir)
        assert len(lines) == 1
        assert lines[0].amount == 100.0


def test_read_bank_csv_no_files():
    from clubadmin.input_reader import read_bank_csv
    with tempfile.TemporaryDirectory() as tmpdir:
        lines = read_bank_csv(tmpdir)
        assert len(lines) == 0


def test_read_bank_camt():
    from clubadmin.input_reader import read_bank_camt
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <BkToCstmrDbtCdtNtfctn>
    <Ntry>
      <AcctSvcrRef>CAMT001</AcctSvcrRef>
      <BookgDt><Dt>2026-03-15</Dt></BookgDt>
      <Amt Ccy="CHF">150.00</Amt>
      <CdtDbtInd>CRDT</CdtDbtInd>
      <NtryDtls><TxDtls>
        <RltdPties><Dbtr><Nm>Test Sender</Nm></Dbtr></RltdPties>
        <RltdPties><DbtrAcct><Id><IBAN>CH9300762011623852957</IBAN></Id></DbtrAcct></RltdPties>
        <RmtInf><Ustrd>Test reference</Ustrd></RmtInf>
      </TxDtls></NtryDtls>
    </Ntry>
  </BkToCstmrDbtCdtNtfctn>
</Document>"""
        with open(os.path.join(tmpdir, "camt_01.xml"), "w") as f:
            f.write(camt_xml)
        lines = read_bank_camt(tmpdir)
        assert len(lines) == 1
        assert lines[0].booking_id == "CAMT001"
        assert lines[0].date == "2026-03-15"
        assert lines[0].amount == 150.0
        assert lines[0].sender == "Test Sender"
        assert lines[0].sender_iban == "CH9300762011623852957"
        assert lines[0].reference == "Test reference"


def test_read_bank_camt_dbit():
    from clubadmin.input_reader import read_bank_camt
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <BkToCstmrDbtCdtNtfctn>
    <Ntry>
      <AcctSvcrRef>CAMT002</AcctSvcrRef>
      <BookgDt><Dt>2026-04-01</Dt></BookgDt>
      <Amt Ccy="CHF">75.00</Amt>
      <CdtDbtInd>DBIT</CdtDbtInd>
      <NtryDtls><TxDtls>
        <RltdPties><Dbtr><Nm>Debtor</Nm></Dbtr></RltdPties>
        <RmtInf><Ustrd>Debit ref</Ustrd></RmtInf>
      </TxDtls></NtryDtls>
    </Ntry>
  </BkToCstmrDbtCdtNtfctn>
</Document>"""
        with open(os.path.join(tmpdir, "camt_02.xml"), "w") as f:
            f.write(camt_xml)
        lines = read_bank_camt(tmpdir)
        assert len(lines) == 1
        assert lines[0].amount == -75.0


def test_read_bank_camt_return():
    from clubadmin.input_reader import read_bank_camt
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <BkToCstmrDbtCdtNtfctn>
    <Ntry>
      <AcctSvcrRef>CAMT003</AcctSvcrRef>
      <BookgDt><Dt>2026-05-01</Dt></BookgDt>
      <Amt Ccy="CHF">200.00</Amt>
      <CdtDbtInd>CRDT</CdtDbtInd>
      <RvslInd>true</RvslInd>
      <NtryDtls><TxDtls>
        <RltdPties><Dbtr><Nm>Returner</Nm></Dbtr></RltdPties>
        <RmtInf><Ustrd>Return ref</Ustrd></RmtInf>
      </TxDtls></NtryDtls>
    </Ntry>
  </BkToCstmrDbtCdtNtfctn>
</Document>"""
        with open(os.path.join(tmpdir, "camt_03.xml"), "w") as f:
            f.write(camt_xml)
        lines = read_bank_camt(tmpdir)
        assert len(lines) == 1
        assert lines[0].is_return == True


def test_read_bank_camt_ntryref():
    from clubadmin.input_reader import read_bank_camt
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <BkToCstmrDbtCdtNtfctn>
    <Ntry>
      <NtryRef>NTRY001</NtryRef>
      <BookgDt><Dt>2026-06-01</Dt></BookgDt>
      <Amt Ccy="CHF">300.00</Amt>
      <CdtDbtInd>CRDT</CdtDbtInd>
      <NtryDtls><TxDtls>
        <RmtInf><Ustrd>Ntry ref test</Ustrd></RmtInf>
      </TxDtls></NtryDtls>
    </Ntry>
  </BkToCstmrDbtCdtNtfctn>
</Document>"""
        with open(os.path.join(tmpdir, "camt_04.xml"), "w") as f:
            f.write(camt_xml)
        lines = read_bank_camt(tmpdir)
        assert len(lines) == 1
        assert lines[0].booking_id == "NTRY001"


def test_read_bank_camt_pty():
    from clubadmin.input_reader import read_bank_camt
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <BkToCstmrDbtCdtNtfctn>
    <Ntry>
      <AcctSvcrRef>CAMT005</AcctSvcrRef>
      <BookgDt><Dt>2026-07-01</Dt></BookgDt>
      <Amt Ccy="CHF">400.00</Amt>
      <CdtDbtInd>CRDT</CdtDbtInd>
      <NtryDtls><TxDtls>
        <RltdPties><Dbtr><Pty><Nm>Pty Sender</Nm></Pty></Dbtr></RltdPties>
        <RmtInf><Ustrd>Pty test</Ustrd></RmtInf>
      </TxDtls></NtryDtls>
    </Ntry>
  </BkToCstmrDbtCdtNtfctn>
</Document>"""
        with open(os.path.join(tmpdir, "camt_05.xml"), "w") as f:
            f.write(camt_xml)
        lines = read_bank_camt(tmpdir)
        assert len(lines) == 1
        assert lines[0].sender == "Pty Sender"


def test_read_bank_camt_multiple_ntry():
    from clubadmin.input_reader import read_bank_camt
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <BkToCstmrDbtCdtNtfctn>
    <Ntry>
      <AcctSvcrRef>CAMT100</AcctSvcrRef>
      <BookgDt><Dt>2026-01-01</Dt></BookgDt>
      <Amt Ccy="CHF">100.00</Amt>
      <CdtDbtInd>CRDT</CdtDbtInd>
      <NtryDtls><TxDtls><RmtInf><Ustrd>First</Ustrd></RmtInf></TxDtls></NtryDtls>
    </Ntry>
    <Ntry>
      <AcctSvcrRef>CAMT101</AcctSvcrRef>
      <BookgDt><Dt>2026-02-01</Dt></BookgDt>
      <Amt Ccy="CHF">200.00</Amt>
      <CdtDbtInd>CRDT</CdtDbtInd>
      <NtryDtls><TxDtls><RmtInf><Ustrd>Second</Ustrd></RmtInf></TxDtls></NtryDtls>
    </Ntry>
  </BkToCstmrDbtCdtNtfctn>
</Document>"""
        with open(os.path.join(tmpdir, "camt_multi.xml"), "w") as f:
            f.write(camt_xml)
        lines = read_bank_camt(tmpdir)
        assert len(lines) == 2


def test_read_bank_camt_dedup():
    from clubadmin.input_reader import read_bank_camt
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <BkToCstmrDbtCdtNtfctn>
    <Ntry>
      <AcctSvcrRef>DUP001</AcctSvcrRef>
      <BookgDt><Dt>2026-01-01</Dt></BookgDt>
      <Amt Ccy="CHF">100.00</Amt>
      <CdtDbtInd>CRDT</CdtDbtInd>
      <NtryDtls><TxDtls><RmtInf><Ustrd>First</Ustrd></RmtInf></TxDtls></NtryDtls>
    </Ntry>
    <Ntry>
      <AcctSvcrRef>DUP001</AcctSvcrRef>
      <BookgDt><Dt>2026-02-01</Dt></BookgDt>
      <Amt Ccy="CHF">200.00</Amt>
      <CdtDbtInd>CRDT</CdtDbtInd>
      <NtryDtls><TxDtls><RmtInf><Ustrd>Second</Ustrd></RmtInf></TxDtls></NtryDtls>
    </Ntry>
  </BkToCstmrDbtCdtNtfctn>
</Document>"""
        with open(os.path.join(tmpdir, "camt_dup.xml"), "w") as f:
            f.write(camt_xml)
        lines = read_bank_camt(tmpdir)
        assert len(lines) == 1
        assert lines[0].amount == 100.0


def test_read_bank_camt_multiple_files():
    from clubadmin.input_reader import read_bank_camt
    with tempfile.TemporaryDirectory() as tmpdir:
        camt1 = """<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <BkToCstmrDbtCdtNtfctn>
    <Ntry>
      <AcctSvcrRef>MULT001</AcctSvcrRef>
      <BookgDt><Dt>2026-01-01</Dt></BookgDt>
      <Amt Ccy="CHF">100.00</Amt>
      <CdtDbtInd>CRDT</CdtDbtInd>
      <NtryDtls><TxDtls><RmtInf><Ustrd>File1</Ustrd></RmtInf></TxDtls></NtryDtls>
    </Ntry>
  </BkToCstmrDbtCdtNtfctn>
</Document>"""
        camt2 = """<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <BkToCstmrDbtCdtNtfctn>
    <Ntry>
      <AcctSvcrRef>MULT002</AcctSvcrRef>
      <BookgDt><Dt>2026-02-01</Dt></BookgDt>
      <Amt Ccy="CHF">200.00</Amt>
      <CdtDbtInd>CRDT</CdtDbtInd>
      <NtryDtls><TxDtls><RmtInf><Ustrd>File2</Ustrd></RmtInf></TxDtls></NtryDtls>
    </Ntry>
    <Ntry>
      <AcctSvcrRef>MULT001</AcctSvcrRef>
      <BookgDt><Dt>2026-03-01</Dt></BookgDt>
      <Amt Ccy="CHF">300.00</Amt>
      <CdtDbtInd>CRDT</CdtDbtInd>
      <NtryDtls><TxDtls><RmtInf><Ustrd>Duplicate</Ustrd></RmtInf></TxDtls></NtryDtls>
    </Ntry>
  </BkToCstmrDbtCdtNtfctn>
</Document>"""
        with open(os.path.join(tmpdir, "camt_01.xml"), "w") as f:
            f.write(camt1)
        with open(os.path.join(tmpdir, "camt_02.xml"), "w") as f:
            f.write(camt2)
        lines = read_bank_camt(tmpdir)
        assert len(lines) == 2


def test_read_bank_camt_empty():
    from clubadmin.input_reader import read_bank_camt
    with tempfile.TemporaryDirectory() as tmpdir:
        lines = read_bank_camt(tmpdir)
        assert len(lines) == 0


def test_read_and_merge_bank_lines():
    csv_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=100.0,
                 sender="CSV Sender", sender_iban="CH111", reference="CSV ref"),
        BankLine(booking_id="B002", date="2026-02-01", amount=200.0,
                 sender="CSV Sender2", sender_iban="CH222", reference="CSV ref2"),
    ]
    camt_lines = [
        BankLine(booking_id="B002", date="2026-03-01", amount=250.0,
                 sender="CAMT Sender", sender_iban="CH333", reference="CAMT ref"),
        BankLine(booking_id="B003", date="2026-04-01", amount=300.0,
                 sender="CAMT Sender2", sender_iban="CH444", reference="CAMT ref2"),
    ]
    result = read_and_merge_bank_lines(csv_lines, camt_lines)
    assert len(result) == 3
    b001 = [l for l in result if l.booking_id == "B001"][0]
    assert b001.amount == 100.0
    assert b001.sender == "CSV Sender"
    b002 = [l for l in result if l.booking_id == "B002"][0]
    assert b002.amount == 250.0
    assert b002.sender == "CAMT Sender"
    b003 = [l for l in result if l.booking_id == "B003"][0]
    assert b003.amount == 300.0


def test_read_and_merge_bank_lines_no_csv():
    csv_lines = []
    camt_lines = [
        BankLine(booking_id="C001", date="2026-01-01", amount=100.0,
                 sender="CAMT", sender_iban="CH111", reference="ref"),
    ]
    result = read_and_merge_bank_lines(csv_lines, camt_lines)
    assert len(result) == 1


def test_read_and_merge_bank_lines_no_camt():
    csv_lines = [
        BankLine(booking_id="B001", date="2026-01-01", amount=100.0,
                 sender="CSV", sender_iban="CH111", reference="ref"),
    ]
    camt_lines = []
    result = read_and_merge_bank_lines(csv_lines, camt_lines)
    assert len(result) == 1
    assert result[0].sender == "CSV"


def test_read_bank_camt_no_ns():
    from clubadmin.input_reader import _parse_camt
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Document>
  <Ntry>
    <AcctSvcrRef>NONNS001</AcctSvcrRef>
    <Amt>50.00</Amt>
    <CdtDbtInd>CRDT</CdtDbtInd>
    <NtryDtls><TxDtls><RmtInf><Ustrd>No NS ref</Ustrd></RmtInf></TxDtls></NtryDtls>
  </Ntry>
</Document>"""
        with open(os.path.join(tmpdir, "camt_nonns.xml"), "w") as f:
            f.write(camt_xml)
        lines = _parse_camt(os.path.join(tmpdir, "camt_nonns.xml"), set())
        assert len(lines) == 1


def test_camt_053_v04():
    from clubadmin.input_reader import read_bank_camt
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.04">
  <BkToCstmrDbtCdtNtfctn>
    <Ntry>
      <AcctSvcrRef>VER04</AcctSvcrRef>
      <BookgDt><Dt>2026-01-01</Dt></BookgDt>
      <Amt Ccy="CHF">50.00</Amt>
      <CdtDbtInd>CRDT</CdtDbtInd>
      <NtryDtls><TxDtls><RmtInf><Ustrd>V04 test</Ustrd></RmtInf></TxDtls></NtryDtls>
    </Ntry>
  </BkToCstmrDbtCdtNtfctn>
</Document>"""
        with open(os.path.join(tmpdir, "camt_04.xml"), "w") as f:
            f.write(camt_xml)
        lines = read_bank_camt(tmpdir)
        assert len(lines) == 1
        assert lines[0].booking_id == "VER04"


def test_multiple_reference_parts():
    from clubadmin.input_reader import read_bank_camt
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Document xmlns="urn:iso:std:iso:20022:tech:xsd:camt.053.001.08">
  <BkToCstmrDbtCdtNtfctn>
    <Ntry>
      <AcctSvcrRef>MULTREF</AcctSvcrRef>
      <BookgDt><Dt>2026-01-01</Dt></BookgDt>
      <Amt Ccy="CHF">100.00</Amt>
      <CdtDbtInd>CRDT</CdtDbtInd>
      <NtryDtls><TxDtls>
        <RmtInf><Ustrd>Part1</Ustrd><Ustrd>Part2</Ustrd></RmtInf>
        <RmtInf><Ustrd>Part3</Ustrd></RmtInf>
      </TxDtls></NtryDtls>
    </Ntry>
  </BkToCstmrDbtCdtNtfctn>
</Document>"""
        with open(os.path.join(tmpdir, "camt_ref.xml"), "w") as f:
            f.write(camt_xml)
        lines = read_bank_camt(tmpdir)
        assert len(lines) == 1
        assert lines[0].reference == "Part1 Part2 Part3"


def run_tests():
    import inspect
    passed = 0
    failed = 0
    for name, obj in list(globals().items()):
        if name.startswith("test_") and callable(obj):
            try:
                obj()
                print(f"  PASS {name}")
                passed += 1
            except Exception as e:
                print(f"  FAIL {name}: {e}")
                failed += 1
    print(f"RESULT passed={passed} failed={failed}")
    return failed == 0
