"""Tests for T12: Direct debit (R-80, R-81, R-82, F-50, F-51)."""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.data_types import Mandate, Collection, Member
from clubadmin.direct_debit import process_direct_debit


def run_tests():
    """Run all tests for T12."""
    test_process_direct_debit_basic()
    test_r80_active_mandate_status()
    test_r80_signed_after_today_excluded()
    test_r80_member_left_before_collection()
    test_r80_latest_signed_wins()
    test_r80_highest_mandate_id_wins()
    test_r81_collect_exact_amount()
    test_r81_exclude_returned_members()
    test_r82_frst_if_no_prev_collection()
    test_r82_rcur_if_prev_collection()
    test_f50_pain008_xml_structure()
    test_f51_collections_csv()
    test_no_collections_no_output()
    test_mixed_frst_rcur()
    test_empty_members()
    test_empty_mandates()
    test_multiple_mandates_same_member()
    test_collection_sorted_by_member_id()
    print("PASS test_t12.py")
    return True


def _make_config(year=2026, today="2026-12-11",
                 collection_date="2027-01-15"):
    return {
        "year": year,
        "today": today,
        "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        "family_cap": 260,
        "due_date": "2026-03-31",
        "collection_date": collection_date,
        "creditor": {
            "name": "SC Example",
            "iban": "CH9300762011623852957",
            "creditor_id": "CH12ZZZ00000012345"
        },
        "return_fee": 5.0,
        "reminder_fees": {"1": 0, "2": 10, "3": 20}
    }


def _make_member(member_id="M0001", first_name="Test",
                 last_name="Person", status="regular",
                 family_id="", joined="2020-01-01", left="",
                 iban="CH00000000000000000"):
    return {
        "member_id": member_id,
        "first_name": first_name,
        "last_name": last_name,
        "birth_date": "1980-01-01",
        "street": "Street 1",
        "zip": "1234",
        "city": "City",
        "email": "test@example.ch",
        "iban": iban,
        "family_id": family_id,
        "status": status,
        "joined": joined,
        "left": left,
    }


def _make_mandate(mandate_id="MD0001", member_id="M0001",
                  signed="2025-01-01", status="active",
                  iban="CH00000000000000000"):
    return Mandate(
        mandate_id=mandate_id,
        member_id=member_id,
        iban=iban,
        signed=signed,
        status=status
    )


def test_process_direct_debit_basic():
    """Basic test: one member with active mandate and owed amount."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]
    collections_prev = []

    xml, collections = process_direct_debit(
        members, mandates, owed, collections_prev, config, []
    )

    assert xml is not None and len(xml) > 0
    assert len(collections) == 1
    assert collections[0].member_id == "M0001"
    assert collections[0].amount == 120.0
    assert collections[0].sequence == "FRST"
    assert "DD-2026-2027-01-15" in xml


def test_r80_active_mandate_status():
    """R-80: only active mandates are considered."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [
        _make_mandate(mandate_id="MD0001", member_id="M0001", status="active"),
        _make_mandate(mandate_id="MD0002", member_id="M0001", status="inactive"),
    ]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert len(collections) == 1
    assert collections[0].mandate_id == "MD0001"


def test_r80_signed_after_today_excluded():
    """R-80: mandate signed after today is not active."""
    config = _make_config(today="2026-12-11")
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [
        _make_mandate(mandate_id="MD0001", member_id="M0001",
                      signed="2026-12-12", status="active"),
    ]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert len(collections) == 0


def test_r80_member_left_before_collection():
    """R-80: member who left before collection_date is excluded."""
    config = _make_config(collection_date="2027-01-15")
    members = [_make_member("M0001", "John", "Doe", left="2026-12-01")]
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert len(collections) == 0


def test_r80_latest_signed_wins():
    """R-80: if multiple mandates, latest signed date wins."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [
        _make_mandate(mandate_id="MD0001", member_id="M0001",
                      signed="2024-01-01"),
        _make_mandate(mandate_id="MD0002", member_id="M0001",
                      signed="2025-06-15"),
    ]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert len(collections) == 1
    assert collections[0].mandate_id == "MD0002"


def test_r80_highest_mandate_id_wins():
    """R-80: if same signed date, highest mandate_id wins."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [
        _make_mandate(mandate_id="MD0001", member_id="M0001",
                      signed="2025-01-01"),
        _make_mandate(mandate_id="MD0002", member_id="M0001",
                      signed="2025-01-01"),
    ]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert len(collections) == 1
    assert collections[0].mandate_id == "MD0002"


def test_r81_collect_exact_amount():
    """R-81: collect exact amount from F-23."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "60.50"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert len(collections) == 1
    assert collections[0].amount == 60.50


def test_r81_exclude_returned_members():
    """R-81: members in returned payments are excluded."""
    config = _make_config()
    members = [
        _make_member("M0001", "John", "Doe"),
        _make_member("M0002", "Jane", "Doe"),
    ]
    mandates = [
        _make_mandate(mandate_id="MD0001", member_id="M0001"),
        _make_mandate(mandate_id="MD0002", member_id="M0002"),
    ]
    owed = [
        {"member_id": "M0001", "amount": "120.00"},
        {"member_id": "M0002", "amount": "60.00"},
    ]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, ["M0002"]
    )

    assert len(collections) == 1
    assert collections[0].member_id == "M0001"


def test_r82_frst_if_no_prev_collection():
    """R-82: FRST sequence if no line in collections_prev.csv."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert collections[0].sequence == "FRST"


def test_r82_rcur_if_prev_collection():
    """R-82: RCUR sequence if mandate was collected before."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]
    collections_prev = [{"mandate_id": "MD0001", "date": "2026-01-15"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, collections_prev, config, []
    )

    assert collections[0].sequence == "RCUR"


def test_f50_pain008_xml_structure():
    """F-50: verify XML structure elements are present."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    # Check key XML elements
    assert '<?xml' in xml
    assert 'CstmrDrctDbtInitn' in xml
    assert 'GrpHdr' in xml
    assert 'MsgId' in xml
    assert 'CreDtTm' in xml
    assert 'NbOfTxs' in xml
    assert 'CtrlSum' in xml
    assert 'InitgPty' in xml
    assert 'PmtInf' in xml
    assert 'PmtMtd' in xml
    assert 'DD' in xml
    assert 'PmtTpInf' in xml
    assert 'SeqTp' in xml
    assert 'FRST' in xml
    assert 'ReqdColltnDt' in xml
    assert 'Cdtr' in xml
    assert 'CdtrAcct' in xml
    assert 'CdtrSchmeId' in xml
    assert 'DrctDbtTxInf' in xml
    assert 'PmtId' in xml
    assert 'EndToEndId' in xml
    assert 'InstdAmt' in xml
    assert 'DrctDbtTx' in xml
    assert 'MndtRltdInf' in xml
    assert 'MndtId' in xml
    assert 'DtOfSgntr' in xml
    assert 'Dbtr' in xml
    assert 'DbtrAcct' in xml
    assert 'CHF' in xml
    assert 'SEPA' in xml
    assert 'CORE' in xml


def test_f51_collections_csv():
    """F-51: collections.csv has correct columns."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert len(collections) == 1
    c = collections[0]
    assert hasattr(c, 'mandate_id')
    assert hasattr(c, 'member_id')
    assert hasattr(c, 'sequence')
    assert hasattr(c, 'amount')


def test_no_collections_no_output():
    """No collections when no members have active mandates."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = []  # No mandates
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert xml == ""
    assert collections == []


def test_mixed_frst_rcur():
    """Test with both FRST and RCUR collections."""
    config = _make_config()
    members = [
        _make_member("M0001", "John", "Doe"),
        _make_member("M0002", "Jane", "Doe"),
    ]
    mandates = [
        _make_mandate(mandate_id="MD0001", member_id="M0001"),
        _make_mandate(mandate_id="MD0002", member_id="M0002"),
    ]
    owed = [
        {"member_id": "M0001", "amount": "120.00"},
        {"member_id": "M0002", "amount": "60.00"},
    ]
    # MD0002 was collected before, so RCUR; MD0001 is FRST
    collections_prev = [{"mandate_id": "MD0002", "date": "2026-01-15"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, collections_prev, config, []
    )

    assert len(collections) == 2
    # First should be FRST (M0001), second RCUR (M0002)
    assert collections[0].sequence == "FRST"
    assert collections[0].member_id == "M0001"
    assert collections[1].sequence == "RCUR"
    assert collections[1].member_id == "M0002"


def test_empty_members():
    """Empty members list."""
    config = _make_config()
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        [], mandates, owed, [], config, []
    )

    assert xml == ""
    assert collections == []


def test_empty_mandates():
    """Empty mandates list."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, [], owed, [], config, []
    )

    assert xml == ""
    assert collections == []


def test_multiple_mandates_same_member():
    """Test member with multiple mandates - picks best one."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [
        _make_mandate(mandate_id="MD0001", member_id="M0001",
                      signed="2024-01-01"),
        _make_mandate(mandate_id="MD0002", member_id="M0001",
                      signed="2025-06-15"),
        _make_mandate(mandate_id="MD0003", member_id="M0001",
                      signed="2025-06-15"),  # Same date, higher ID
    ]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert len(collections) == 1
    # MD0003 should be selected (same signed as MD0002 but higher ID)
    assert collections[0].mandate_id == "MD0003"


def test_collection_sorted_by_member_id():
    """Collections should be sorted by member_id."""
    config = _make_config()
    members = [
        _make_member("M0003", "Charlie", "Doe"),
        _make_member("M0001", "Alice", "Doe"),
        _make_member("M0002", "Bob", "Doe"),
    ]
    mandates = [
        _make_mandate(mandate_id="MD0003", member_id="M0003"),
        _make_mandate(mandate_id="MD0001", member_id="M0001"),
        _make_mandate(mandate_id="MD0002", member_id="M0002"),
    ]
    owed = [
        {"member_id": "M0003", "amount": "120.00"},
        {"member_id": "M0001", "amount": "60.00"},
        {"member_id": "M0002", "amount": "80.00"},
    ]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert len(collections) == 3
    assert collections[0].member_id == "M0001"
    assert collections[1].member_id == "M0002"
    assert collections[2].member_id == "M0003"


def test_zero_amount_not_collected():
    """Members with zero or negative amount are not collected."""
    config = _make_config()
    members = [
        _make_member("M0001", "John", "Doe"),
        _make_member("M0002", "Jane", "Doe"),
    ]
    mandates = [
        _make_mandate(mandate_id="MD0001", member_id="M0001"),
        _make_mandate(mandate_id="MD0002", member_id="M0002"),
    ]
    owed = [
        {"member_id": "M0001", "amount": "0.00"},
        {"member_id": "M0002", "amount": "-5.00"},
    ]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert len(collections) == 0


def test_xml_has_correct_namespace():
    """XML should use the correct pain.008.001.08 namespace."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert 'urn:iso:std:iso:20022:tech:xsd:pain.008.001.08' in xml


def test_xml_declaration():
    """XML should have proper declaration."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert xml.startswith('<?xml')
    assert 'UTF-8' in xml


def test_end_to_end_id_format():
    """EndToEndId should be member_id-year format."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert 'M0001-2026' in xml


def test_msg_id_format():
    """MsgId should be DD-year-collection_date format."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert 'MsgId>DD-2026-2027-01-15</MsgId>' in xml


def test_credtym_format():
    """CreDtTm should be todayT00:00:00 format."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert 'CreDtTm>2026-12-11T00:00:00</CreDtTm>' in xml


def test_creditor_info_in_xml():
    """XML should contain creditor name, IBAN, and creditor ID."""
    config = _make_config()
    members = [_make_member("M0001", "John", "Doe")]
    mandates = [_make_mandate(mandate_id="MD0001", member_id="M0001")]
    owed = [{"member_id": "M0001", "amount": "120.00"}]

    xml, collections = process_direct_debit(
        members, mandates, owed, [], config, []
    )

    assert 'SC Example' in xml
    assert 'CH9300762011623852957' in xml
    assert 'CH12ZZZ00000012345' in xml
