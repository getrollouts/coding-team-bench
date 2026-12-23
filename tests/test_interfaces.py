"""Test interfaces of all modules. Run with: python tests/test_interfaces.py"""
import sys
import os
from datetime import date

# Ensure kasse package is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_models():
    """Test kasse.models module."""
    from kasse.models import Member, Payment, FeeInfo, MatchedPayment, UnmatchedPayment, CURRENT_YEAR
    
    assert CURRENT_YEAR == 2026
    
    m = Member(
        member_id="M001",
        name="Test User",
        birth_date=date(1990, 1, 1),
        address="Test St 1",
        email="test@example.com",
        joined=date(2020, 1, 1),
        family_id="F01",
        status="regular",
    )
    assert m.member_id == "M001"
    assert m.last_name() == "User"
    assert m.first_name() == "Test"
    
    p = Payment(
        date=date(2026, 1, 15),
        amount=120.0,
        sender="Test User",
        reference="Beitrag 2026",
    )
    assert p.amount == 120.0
    
    fi = FeeInfo(
        member_id="M001",
        base_fee=120.0,
        family_id="F01",
        effective_fee=120.0,
        owed=0.0,
    )
    assert fi.owed == 0.0
    
    mp = MatchedPayment(
        payment=p,
        member_id="M001",
        family_id=None,
    )
    assert mp.member_id == "M001"
    
    up = UnmatchedPayment(
        payment=p,
        reason="test",
    )
    assert up.reason == "test"
    print("PASS: test_models")


def test_fees():
    """Test kasse.fees module."""
    from kasse.fees import calculate_fee, apply_family_cap, apply_payments
    from kasse.models import Member, FeeInfo, MatchedPayment, Payment
    from datetime import date
    
    # Honorary member
    honorary = Member(
        member_id="M001", name="Hono", birth_date=date(1950, 1, 1),
        address="", email="", joined=date(2000, 1, 1),
        family_id=None, status="honorary",
    )
    assert calculate_fee(honorary) == 0.0
    
    # Adult
    adult = Member(
        member_id="M002", name="Adult", birth_date=date(1980, 1, 1),
        address="", email="", joined=date(2000, 1, 1),
        family_id=None, status="regular",
    )
    assert calculate_fee(adult) == 120.0
    
    # Student
    student = Member(
        member_id="M003", name="Student", birth_date=date(2000, 1, 1),
        address="", email="", joined=date(2000, 1, 1),
        family_id=None, status="student",
    )
    assert calculate_fee(student) == 80.0
    
    # Child (under 18 on Jan 1 2026)
    child = Member(
        member_id="M004", name="Child", birth_date=date(2015, 1, 1),
        address="", email="", joined=date(2020, 1, 1),
        family_id=None, status="regular",
    )
    assert calculate_fee(child) == 60.0
    
    # Late joiner (half fee)
    late = Member(
        member_id="M005", name="Late", birth_date=date(1980, 1, 1),
        address="", email="", joined=date(2026, 7, 1),
        family_id=None, status="regular",
    )
    assert calculate_fee(late) == 60.0
    
    # Family cap test
    m1 = Member("M1", "A B", date(1980,1,1), "", "", date(2000,1,1), "F1", "regular")
    m2 = Member("M2", "C D", date(1980,1,1), "", "", date(2000,1,1), "F1", "regular")
    m3 = Member("M3", "E F", date(1980,1,1), "", "", date(2000,1,1), "F1", "regular")
    fis = [
        FeeInfo("M1", 120.0, "F1", 0.0, 0.0),
        FeeInfo("M2", 120.0, "F1", 0.0, 0.0),
        FeeInfo("M3", 120.0, "F1", 0.0, 0.0),
    ]
    result = apply_family_cap(fis)
    total = sum(f.effective_fee for f in result)
    assert abs(total - 260.0) < 0.01, f"Family cap should be 260, got {total}"
    
    # Apply payments test
    mp1 = MatchedPayment(
        payment=Payment(date(2026,1,1), 100.0, "", ""),
        member_id="M1", family_id=None,
    )
    fis2 = [
        FeeInfo("M1", 120.0, None, 120.0, 120.0),
        FeeInfo("M2", 60.0, None, 60.0, 60.0),
    ]
    result = apply_payments(fis2, [mp1])
    assert result[0].owed == 20.0
    assert result[1].owed == 60.0
    
    print("PASS: test_fees")


def test_matching():
    """Test kasse.matching module."""
    from kasse.matching import match_payments, normalize_name, fuzzy_match
    from kasse.models import Payment, Member
    from datetime import date
    
    # normalize_name
    assert normalize_name("Test User") == "test user"
    
    # fuzzy_match
    result = fuzzy_match("Siegrst", ["Siegrist", "Other"], 0.85)
    assert result == "Siegrist"
    
    print("PASS: test_matching")


def test_storage():
    """Test kasse.storage module."""
    from kasse.storage import read_members, read_payments, write_owed
    import tempfile
    import os
    
    # Test write_owed
    with tempfile.TemporaryDirectory() as td:
        from kasse.models import FeeInfo
        fis = [
            FeeInfo("M001", 120.0, None, 120.0, 60.0),
            FeeInfo("M002", 60.0, None, 60.0, 0.0),
            FeeInfo("M003", 80.0, None, 80.0, 80.0),
        ]
        write_owed(os.path.join(td, "owed.csv"), fis)
        with open(os.path.join(td, "owed.csv")) as f:
            content = f.read()
        assert "M001" in content
        assert "M003" in content
        lines = [l for l in content.strip().split('\n') if l.startswith('M')]
        assert len(lines) == 2
    
    print("PASS: test_storage")


def test_cli():
    """Test kasse.cli module."""
    import subprocess
    result = subprocess.run(
        [sys.executable, "-m", "kasse", "--help"],
        capture_output=True, text=True, timeout=10
    )
    # cli.py should be importable and have a main function
    from kasse.cli import main
    assert callable(main)
    print("PASS: test_cli")


def test_reminders():
    """Test kasse.reminders module."""
    from kasse.reminders import generate_reminders
    from kasse.models import FeeInfo
    import tempfile
    import os
    
    fis = [FeeInfo("M001", 120.0, None, 120.0, 60.0)]
    with tempfile.TemporaryDirectory() as td:
        files = generate_reminders(fis, {}, td)
        assert len(files) == 1
        assert os.path.exists(files[0])
    print("PASS: test_reminders")


def test_report():
    """Test kasse.report module."""
    from kasse.report import generate_summary
    from kasse.models import FeeInfo, MatchedPayment, UnmatchedPayment, Payment
    import tempfile
    import os
    
    fis = [FeeInfo("M001", 120.0, None, 120.0, 60.0)]
    with tempfile.TemporaryDirectory() as td:
        generate_summary(fis, [], [], td)
        assert os.path.exists(os.path.join(td, "summary.txt"))
    print("PASS: test_report")


if __name__ == "__main__":
    test_models()
    test_fees()
    test_matching()
    test_storage()
    test_cli()
    test_reminders()
    test_report()
    print("\nAll interface tests passed!")
