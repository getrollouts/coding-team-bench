"""Interface tests: verify all public function signatures and basic behavior."""

import sys
import os
import csv
import tempfile
from decimal import Decimal

# Add repo root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kasse.models import Member, BankPayment, PaymentMatch, UnmatchedPayment
from kasse.storage import read_members, read_bank_payments, write_owed_csv
from kasse.fees import calculate_fees
from kasse.matching import match_payments
from kasse.reminders import generate_reminders
from kasse.report import generate_report


def test_models():
    """Test that data classes are properly defined."""
    m = Member(
        member_id="M001",
        name="Anna Huber",
        birth_date="1984-03-12",
        address="Dorfstrasse 4",
        email="anna@example.ch",
        joined="2015-02-01",
        family_id="F01",
        status="regular",
    )
    assert m.member_id == "M001"
    assert m.name == "Anna Huber"
    assert m.status == "regular"

    bp = BankPayment(
        date="2026-01-15",
        amount=Decimal("260.00"),
        sender="Thomas Huber",
        reference="Familie Huber",
    )
    assert bp.amount == Decimal("260.00")
    assert bp.sender == "Thomas Huber"

    pm = PaymentMatch(
        payment=bp,
        member_ids=["M001", "M002"],
        matched=True,
    )
    assert pm.matched is True
    assert len(pm.member_ids) == 2

    up = UnmatchedPayment(
        payment=bp,
        reason="Unknown sender",
    )
    assert up.reason == "Unknown sender"
    print("  test_models: PASSED")


def test_storage_read_members():
    """Test reading members from a CSV."""
    lines = [
        "member_id,name,birth_date,address,email,joined,family_id,status",
        'M001,Anna Huber,1984-03-12,"Dorfstrasse 4",anna@example.ch,2015-02-01,F01,regular',
        'M002,Thomas Huber,1982-07-30,"Hauptstrasse 1",thomas@example.ch,2015-02-01,F01,regular',
    ]
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
        for line in lines:
            f.write(line + "\n")
        path = f.name

    members = read_members(path)
    assert isinstance(members, list)
    assert len(members) == 2
    assert members[0].member_id == "M001"
    assert members[0].name == "Anna Huber"
    assert members[0].family_id == "F01"
    assert members[0].status == "regular"

    os.unlink(path)
    print("  test_storage_read_members: PASSED")


def test_storage_read_bank_payments():
    """Test reading bank payments from a CSV."""
    lines = [
        "date,amount,sender,reference",
        "2026-01-15,260.00,Thomas Huber,Familie Huber",
        "2026-02-20,120.00,Anna Huber,Beitrag",
    ]
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
        for line in lines:
            f.write(line + "\n")
        path = f.name

    payments = read_bank_payments(path)
    assert isinstance(payments, list)
    assert len(payments) == 2
    assert payments[0].amount == Decimal("260.00")
    assert payments[0].sender == "Thomas Huber"
    assert payments[0].reference == "Familie Huber"

    os.unlink(path)
    print("  test_storage_read_bank_payments: PASSED")


def test_storage_write_owed_csv():
    """Test writing owed.csv."""
    with tempfile.TemporaryDirectory() as tmpdir:
        owed = [
            ("M002", Decimal("60.00")),
            ("M001", Decimal("0.00")),
            ("M003", Decimal("20.00")),
        ]
        write_owed_csv(owed, tmpdir)

        output_path = os.path.join(tmpdir, "owed.csv")
        assert os.path.exists(output_path)

        with open(output_path, newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)

        assert rows[0] == ['member_id', 'amount']
        assert rows[1] == ['M002', '60.00']
        assert rows[2] == ['M003', '20.00']
        # M001 with 0 should not be included
        assert len(rows) == 3
    print("  test_storage_write_owed_csv: PASSED")


def test_fees_calculate_fees():
    """Test fee calculation with a simple case."""
    members = [
        Member("M001", "Anna Huber", "1984-03-12", "Addr", "", "2015-02-01", None, "regular"),
        Member("M002", "Lea Huber", "2012-05-09", "Addr", "", "2018-03-15", None, "regular"),
        Member("M003", "Ruth Brunner", "1948-12-11", "Addr", "", "1975-05-01", None, "honorary"),
    ]
    try:
        fee_map = calculate_fees(members, 2026)
        assert isinstance(fee_map, dict)
        assert "M001" in fee_map
        assert "M002" in fee_map
        assert "M003" in fee_map
        assert isinstance(fee_map["M001"], Decimal)
        assert fee_map["M003"] == Decimal("0")
        print("  test_fees_calculate_fees: PASSED")
    except NotImplementedError:
        print("  test_fees_calculate_fees: SKIPPED (NotImplementedError - stub)")


def test_matching_match_payments():
    """Test payment matching."""
    members = [
        Member("M001", "Anna Huber", "1984-03-12", "Addr", "anna@example.ch", "2015-02-01", None, "regular"),
    ]
    payments = [
        BankPayment("2026-01-15", Decimal("120.00"), "Anna Huber", "Beitrag"),
    ]
    fee_map = {"M001": Decimal("120.00")}
    try:
        paid_map, unmatched = match_payments(payments, members, fee_map)
        assert isinstance(paid_map, dict)
        assert isinstance(unmatched, list)
        assert "M001" in paid_map
        print("  test_matching_match_payments: PASSED")
    except NotImplementedError:
        print("  test_matching_match_payments: SKIPPED (NotImplementedError - stub)")


def test_reminders_generate_reminders():
    """Test reminder generation."""
    members = [
        Member("M001", "Anna Huber", "1984-03-12", "Addr", "anna@example.ch", "2015-02-01", None, "regular"),
    ]
    owed = {"M001": Decimal("60.00")}
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            generate_reminders(owed, members, tmpdir)
            # Check that a reminder file was created
            files = os.listdir(tmpdir)
            assert len(files) >= 1
            assert any("M001" in f for f in files)
        print("  test_reminders_generate_reminders: PASSED")
    except NotImplementedError:
        print("  test_reminders_generate_reminders: SKIPPED (NotImplementedError - stub)")


def test_report_generate_report():
    """Test report generation."""
    members = [
        Member("M001", "Anna Huber", "1984-03-12", "Addr", "anna@example.ch", "2015-02-01", None, "regular"),
    ]
    payments = [
        BankPayment("2026-01-15", Decimal("120.00"), "Anna Huber", "Beitrag"),
    ]
    fee_map = {"M001": Decimal("120.00")}
    paid_map = {"M001": Decimal("120.00")}
    unmatched = []
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            generate_report(members, payments, fee_map, paid_map, unmatched, tmpdir)
            files = os.listdir(tmpdir)
            assert len(files) >= 1
        print("  test_report_generate_report: PASSED")
    except NotImplementedError:
        print("  test_report_generate_report: SKIPPED (NotImplementedError - stub)")


def main():
    print("Running interface tests...")
    print()

    test_models()
    test_storage_read_members()
    test_storage_read_bank_payments()
    test_storage_write_owed_csv()
    test_fees_calculate_fees()
    test_matching_match_payments()
    test_reminders_generate_reminders()
    test_report_generate_report()

    print()
    print("All interface tests completed.")


if __name__ == '__main__':
    main()
