"""Tests for T06: Bank line ingestion and CAMT parsing."""
import os
import sys
import tempfile
import shutil
import csv

# Ensure the repository root is in PYTHONPATH
repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from clubadmin.bank import read_bank_csv, read_camt_xml, combine_bank_lines, write_bank_lines
from clubadmin.data_types import BankLine


def run_test():
    """Run tests for T06 bank line ingestion."""
    # Test 1: read_bank_csv reads all bank_*.csv files
    examples_dir = os.path.join(repo_root, "examples")
    csv_lines = read_bank_csv(examples_dir)
    assert len(csv_lines) > 0, "Should find bank lines from examples"
    
    # Test 2: Deduplication by booking_id
    # In bank_2026b.csv, B1015 and B1005 appear twice
    booking_ids = [line.booking_id for line in csv_lines]
    assert len(booking_ids) == len(set(booking_ids)), "Should deduplicate by booking_id"
    
    # Test 3: First in file name order wins
    # B1015 appears in bank_2026b.csv twice, both identical
    b1015_lines = [l for l in csv_lines if l.booking_id == "B1015"]
    assert len(b1015_lines) == 1, "B1015 should appear only once"
    
    # Test 4: Fields are correctly parsed
    for line in csv_lines:
        assert line.booking_id, "booking_id should not be empty"
        assert line.date, "date should not be empty"
        assert line.amount is not None, "amount should not be None"
        assert isinstance(line.is_return, bool), "is_return should be bool"
    
    # Test 5: combine_bank_lines with empty camt_lines
    combined = combine_bank_lines(csv_lines, [])
    assert len(combined) == len(csv_lines), "Should preserve all CSV lines when no CAMT"
    
    # Test 6: combine_bank_lines sorts by date then booking_id
    dates_booking_ids = [(line.date, line.booking_id) for line in combined]
    assert dates_booking_ids == sorted(dates_booking_ids), "Should be sorted by date then booking_id"
    
    # Test 7: CAMT overrides CSV
    csv_test = [BankLine(booking_id="B1", date="2026-01-01", amount=100.0, sender="CSV", sender_iban="", reference="", is_return=False)]
    camt_test = [BankLine(booking_id="B1", date="2026-02-02", amount=200.0, sender="CAMT", sender_iban="", reference="", is_return=False)]
    combined2 = combine_bank_lines(csv_test, camt_test)
    assert len(combined2) == 1, "Should have only one entry for B1"
    assert combined2[0].sender == "CAMT", "CAMT should override CSV"
    assert combined2[0].amount == 200.0, "CAMT amount should be used"
    
    # Test 8: is_return is set for negative amounts
    negative_line = BankLine(booking_id="B2", date="2026-01-01", amount=-50.0, sender="", sender_iban="", reference="", is_return=False)
    combined3 = combine_bank_lines([negative_line], [])
    assert combined3[0].is_return == True, "Negative amount should set is_return=True"
    
    # Test 9: write_bank_lines creates file
    with tempfile.TemporaryDirectory() as tmpdir:
        write_bank_lines(combined, tmpdir)
        bank_file = os.path.join(tmpdir, "bank_lines.csv")
        assert os.path.exists(bank_file), "Should create bank_lines.csv"
        with open(bank_file, encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader)
            assert header == ["booking_id", "date", "amount", "sender", "sender_iban", "reference", "is_return"], f"Header mismatch: {header}"
            rows = list(reader)
            assert len(rows) == len(combined), f"Expected {len(combined)} rows, got {len(rows)}"
    
    # Test 10: read_camt_xml with no XML files
    camt_lines = read_camt_xml(examples_dir)
    assert len(camt_lines) == 0, "Should find no CAMT lines in examples (no XML files)"
    
    # Test 11: read_camt_xml with empty directory
    with tempfile.TemporaryDirectory() as tmpdir:
        camt_lines = read_camt_xml(tmpdir)
        assert len(camt_lines) == 0, "Should find no CAMT lines in empty directory"
    
    print("All T06 tests passed!")


if __name__ == "__main__":
    run_test()
