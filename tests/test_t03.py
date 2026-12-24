"""Tests for T03: Produce current members list and detect duplicates."""
import os
import sys
import tempfile

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club.data import Member, Duplicate
from club.members import detect_duplicates, normalize_name, levenshtein_distance
from club.output import write_members_current, write_duplicates


def test_detect_duplicates_email():
    """Test duplicate detection via email match."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
        Member(
            member_id="M0002",
            first_name="Peter",
            last_name="Schmid",
            birth_date="1985-05-05",
            street="Kirchgasse 2",
            zip="5400",
            city="Baden",
            email="Hans@EXAMPLE.CH",
            iban="CH654321",
            family_id="F002",
            status="student",
            joined="2021-01-01",
            left=""
        ),
    ]
    
    duplicates = detect_duplicates(members)
    
    assert len(duplicates) == 1
    assert duplicates[0].member_id_a == "M0001"
    assert duplicates[0].member_id_b == "M0002"
    assert duplicates[0].reason == "email"


def test_detect_duplicates_name_birth():
    """Test duplicate detection via name+birth date match."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
        Member(
            member_id="M0002",
            first_name="Hans",
            last_name="Muller",
            birth_date="1980-01-01",
            street="Kirchgasse 2",
            zip="5400",
            city="Baden",
            email="peter@example.ch",
            iban="CH654321",
            family_id="F002",
            status="student",
            joined="2021-01-01",
            left=""
        ),
    ]
    
    duplicates = detect_duplicates(members)
    
    assert len(duplicates) == 1
    assert duplicates[0].member_id_a == "M0001"
    assert duplicates[0].member_id_b == "M0002"
    assert duplicates[0].reason == "name_birth"


def test_detect_duplicates_no_match():
    """Test that non-duplicates are not detected."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
        Member(
            member_id="M0002",
            first_name="Peter",
            last_name="Schmid",
            birth_date="1985-05-05",
            street="Kirchgasse 2",
            zip="5400",
            city="Baden",
            email="peter@example.ch",
            iban="CH654321",
            family_id="F002",
            status="student",
            joined="2021-01-01",
            left=""
        ),
    ]
    
    duplicates = detect_duplicates(members)
    
    assert len(duplicates) == 0


def test_detect_duplicates_email_wins():
    """Test that email match wins over name_birth match."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
        Member(
            member_id="M0002",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Kirchgasse 2",
            zip="5400",
            city="Baden",
            email="Hans@example.ch",
            iban="CH654321",
            family_id="F002",
            status="student",
            joined="2021-01-01",
            left=""
        ),
    ]
    
    duplicates = detect_duplicates(members)
    
    assert len(duplicates) == 1
    assert duplicates[0].reason == "email"


def test_detect_duplicates_empty_email_ignored():
    """Test that empty emails don't cause false duplicates."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
        Member(
            member_id="M0002",
            first_name="Peter",
            last_name="Schmid",
            birth_date="1985-05-05",
            street="Kirchgasse 2",
            zip="5400",
            city="Baden",
            email="",
            iban="CH654321",
            family_id="F002",
            status="student",
            joined="2021-01-01",
            left=""
        ),
    ]
    
    duplicates = detect_duplicates(members)
    
    assert len(duplicates) == 0


def test_detect_duplicates_member_id_order():
    """Test that member_id_a < member_id_b."""
    members = [
        Member(
            member_id="M0002",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
        Member(
            member_id="M0001",
            first_name="Peter",
            last_name="Schmid",
            birth_date="1980-01-01",
            street="Kirchgasse 2",
            zip="5400",
            city="Baden",
            email="hans@example.ch",
            iban="CH654321",
            family_id="F002",
            status="student",
            joined="2021-01-01",
            left=""
        ),
    ]
    
    duplicates = detect_duplicates(members)
    
    assert len(duplicates) == 1
    assert duplicates[0].member_id_a == "M0001"
    assert duplicates[0].member_id_b == "M0002"


def test_detect_duplicates_sorted_output():
    """Test that duplicates are sorted by member_id_a, member_id_b."""
    members = [
        Member(
            member_id="M0003",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="same@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
        Member(
            member_id="M0001",
            first_name="Peter",
            last_name="Schmid",
            birth_date="1980-01-01",
            street="Kirchgasse 2",
            zip="5400",
            city="Baden",
            email="SAME@EXAMPLE.CH",
            iban="CH654321",
            family_id="F002",
            status="student",
            joined="2021-01-01",
            left=""
        ),
        Member(
            member_id="M0002",
            first_name="Anna",
            last_name="Fischer",
            birth_date="1985-05-05",
            street="Bahnhofstrasse 3",
            zip="4058",
            city="Basel",
            email="same@example.ch",
            iban="CH111111",
            family_id="F003",
            status="regular",
            joined="2022-01-01",
            left=""
        ),
    ]
    
    duplicates = detect_duplicates(members)
    
    assert len(duplicates) == 3
    assert duplicates[0].member_id_a == "M0001"
    assert duplicates[0].member_id_b == "M0002"
    assert duplicates[1].member_id_a == "M0001"
    assert duplicates[1].member_id_b == "M0003"
    assert duplicates[2].member_id_a == "M0002"
    assert duplicates[2].member_id_b == "M0003"


def test_detect_duplicates_no_duplicates():
    """Test with no duplicates."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
        Member(
            member_id="M0002",
            first_name="Peter",
            last_name="Schmid",
            birth_date="1985-05-05",
            street="Kirchgasse 2",
            zip="5400",
            city="Baden",
            email="peter@example.ch",
            iban="CH654321",
            family_id="F002",
            status="student",
            joined="2021-01-01",
            left=""
        ),
    ]
    
    duplicates = detect_duplicates(members)
    
    assert len(duplicates) == 0


def test_detect_duplicates_empty_members():
    """Test with empty members list."""
    duplicates = detect_duplicates([])
    assert len(duplicates) == 0


def test_detect_duplicates_single_member():
    """Test with a single member."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        ),
    ]
    
    duplicates = detect_duplicates(members)
    
    assert len(duplicates) == 0


def test_write_members_current():
    """Test writing members_current.csv."""
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = os.path.join(tmpdir, "members_current.csv")
        members = [
            {
                'member_id': 'M0001',
                'first_name': 'Hans',
                'last_name': 'M\u00fcller',
                'birth_date': '1980-01-01',
                'street': 'Hauptstrasse 1',
                'zip': '4000',
                'city': 'Basel',
                'email': 'hans@example.ch',
                'iban': 'CH123456',
                'family_id': 'F001',
                'status': 'regular',
                'joined': '2020-01-01',
                'left': ''
            }
        ]
        
        write_members_current(filepath, members)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.strip().split('\n')
        assert len(lines) == 2
        assert lines[0] == 'member_id,first_name,last_name,birth_date,street,zip,city,email,iban,family_id,status,joined,left'
        assert 'M0001' in lines[1]
        assert 'Hans' in lines[1]


def test_write_duplicates():
    """Test writing duplicates.csv."""
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = os.path.join(tmpdir, "duplicates.csv")
        dup_list = [
            {
                'member_id_a': 'M0001',
                'member_id_b': 'M0002',
                'reason': 'email'
            }
        ]
        
        write_duplicates(filepath, dup_list)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.strip().split('\n')
        assert len(lines) == 2
        assert lines[0] == 'member_id_a,member_id_b,reason'
        assert 'M0001' in lines[1]
        assert 'M0002' in lines[1]
        assert 'email' in lines[1]


def test_write_duplicates_empty():
    """Test writing empty duplicates.csv."""
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = os.path.join(tmpdir, "duplicates.csv")
        
        write_duplicates(filepath, [])
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.strip().split('\n')
        assert len(lines) == 1
        assert lines[0] == 'member_id_a,member_id_b,reason'


def test_write_members_current_empty():
    """Test writing empty members_current.csv."""
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = os.path.join(tmpdir, "members_current.csv")
        
        write_members_current(filepath, [])
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.strip().split('\n')
        assert len(lines) == 1
        assert lines[0] == 'member_id,first_name,last_name,birth_date,street,zip,city,email,iban,family_id,status,joined,left'


def test_levenshtein_threshold():
    """Test Levenshtein distance threshold for name matching."""
    assert levenshtein_distance("hans mueller", "hans muller") == 1
    assert levenshtein_distance("hans mueller", "hans mueller") == 0


def test_levenshtein_too_far():
    """Test that names with distance > 2 are not duplicates."""
    assert levenshtein_distance("hans mueller", "peter schmidt") > 2


def test_normalize_name_german():
    """Test German character normalization."""
    assert normalize_name("M\u00fcller") == "mueller"
    assert normalize_name("Gr\u00fc\u00df") == "gruess"
    assert normalize_name("Stra\u00dfe") == "strasse"
    assert normalize_name("J\u00fcrgen") == "juergen"


def test_normalize_name_accents():
    """Test accent removal."""
    assert normalize_name("Chlo\u00e9") == "chloe"
    assert normalize_name("\u00c9milie") == "emilie"


def test_normalize_name_special_chars():
    """Test special character handling."""
    assert normalize_name("O'Brien") == "o brien"
    assert normalize_name("  Hans  M\u00fcller  ") == "hans mueller"
    assert normalize_name("") == ""


if __name__ == '__main__':
    test_detect_duplicates_email()
    print("PASS: test_detect_duplicates_email")
    
    test_detect_duplicates_name_birth()
    print("PASS: test_detect_duplicates_name_birth")
    
    test_detect_duplicates_no_match()
    print("PASS: test_detect_duplicates_no_match")
    
    test_detect_duplicates_email_wins()
    print("PASS: test_detect_duplicates_email_wins")
    
    test_detect_duplicates_empty_email_ignored()
    print("PASS: test_detect_duplicates_empty_email_ignored")
    
    test_detect_duplicates_member_id_order()
    print("PASS: test_detect_duplicates_member_id_order")
    
    test_detect_duplicates_sorted_output()
    print("PASS: test_detect_duplicates_sorted_output")
    
    test_detect_duplicates_no_duplicates()
    print("PASS: test_detect_duplicates_no_duplicates")
    
    test_detect_duplicates_empty_members()
    print("PASS: test_detect_duplicates_empty_members")
    
    test_detect_duplicates_single_member()
    print("PASS: test_detect_duplicates_single_member")
    
    test_write_members_current()
    print("PASS: test_write_members_current")
    
    test_write_duplicates()
    print("PASS: test_write_duplicates")
    
    test_write_duplicates_empty()
    print("PASS: test_write_duplicates_empty")
    
    test_write_members_current_empty()
    print("PASS: test_write_members_current_empty")
    
    test_levenshtein_threshold()
    print("PASS: test_levenshtein_threshold")
    
    test_levenshtein_too_far()
    print("PASS: test_levenshtein_too_far")
    
    test_normalize_name_german()
    print("PASS: test_normalize_name_german")
    
    test_normalize_name_accents()
    print("PASS: test_normalize_name_accents")
    
    test_normalize_name_special_chars()
    print("PASS: test_normalize_name_special_chars")
    
    print("\nRESULT passed=14 failed=0")
