"""Tests for T11c: Direct debit - pain008.xml generation (F-50)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.direct_debit import generate_pain008


def _make_member(member_id, first_name, last_name, birth_date, street, zip_code,
                 city, email, iban, family_id, status, joined, left):
    return {
        'member_id': member_id,
        'first_name': first_name,
        'last_name': last_name,
        'birth_date': birth_date,
        'street': street,
        'zip': zip_code,
        'city': city,
        'email': email,
        'iban': iban,
        'family_id': family_id,
        'status': status,
        'joined': joined,
        'left': left,
    }


def _make_mandate(mandate_id, member_id, iban, signed, status):
    return {
        'mandate_id': mandate_id,
        'member_id': member_id,
        'iban': iban,
        'signed': signed,
        'status': status,
    }


CONFIG = {
    'year': 2026,
    'today': '2026-12-15',
    'collection_date': '2027-01-15',
    'creditor': {'name': 'SC Example', 'iban': 'CH9300762011623852957', 'creditor_id': 'CH12ZZZ00000012345'},
}


def test_f50_single_frst_transaction():
    """F-50: Generate pain008.xml with a single FRST transaction."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<?xml version="1.0" encoding="UTF-8"?>' in result
    assert '<Document xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08">' in result
    assert '<MsgId>DD-2026-2027-01-15</MsgId>' in result
    assert '<CreDtTm>2026-12-15T00:00:00</CreDtTm>' in result
    assert '<NbOfTxs>1</NbOfTxs>' in result
    assert '<CtrlSum>120.00</CtrlSum>' in result
    assert '<EndToEndId>M0001-2026</EndToEndId>' in result
    assert '<InstdAmt Ccy="CHF">120.00</InstdAmt>' in result
    assert '<MndtId>MD0001</MndtId>' in result
    assert '<DtOfSgntr>2026-01-01</DtOfSgntr>' in result
    assert '<Nm>Alice Test</Nm>' in result


def test_f50_frst_before_rcur():
    """F-50: FRST PmtInf comes before RCUR PmtInf."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0002', 'member_id': 'M0002', 'sequence': 'RCUR', 'amount': '80.00'},
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    frst_pos = result.find('<PmtInfId>DD-2026-FRST</PmtInfId>')
    rcur_pos = result.find('<PmtInfId>DD-2026-RCUR</PmtInfId>')
    assert frst_pos > 0, "FRST PmtInf should be present"
    assert rcur_pos > 0, "RCUR PmtInf should be present"
    assert frst_pos < rcur_pos, "FRST should come before RCUR"


def test_f50_no_rcur_if_empty():
    """F-50: No RCUR PmtInf if there are no RCUR transactions."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<PmtInfId>DD-2026-FRST</PmtInfId>' in result
    assert '<PmtInfId>DD-2026-RCUR</PmtInfId>' not in result


def test_f50_no_frst_if_empty():
    """F-50: No FRST PmtInf if there are no FRST transactions."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
    ]
    collections_prev = [
        {'mandate_id': 'MD0001', 'date': '2026-01-15'},
    ]
    from clubadmin.direct_debit import process_direct_debit
    owed = [{'member_id': 'M0001', 'amount': '120.00'}]
    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<PmtInfId>DD-2026-FRST</PmtInfId>' not in result
    assert '<PmtInfId>DD-2026-RCUR</PmtInfId>' in result


def test_f50_transactions_sorted_by_member_id():
    """F-50: Transactions within a PmtInf are sorted by member_id."""
    members = [
        _make_member('M0005', 'Eve', 'Test', '1970-01-01', '', '', '', '', 'CH555', '', 'regular', '2020-01-01', ''),
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0003', 'Charlie', 'Test', '1980-01-01', '', '', '', '', 'CH333', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0005', 'M0005', 'CH555', '2026-01-01', 'active'),
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0003', 'M0003', 'CH333', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0005', 'member_id': 'M0005', 'sequence': 'FRST', 'amount': '50.00'},
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
        {'mandate_id': 'MD0003', 'member_id': 'M0003', 'sequence': 'FRST', 'amount': '30.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    m0001_pos = result.find('<EndToEndId>M0001-2026</EndToEndId>')
    m0003_pos = result.find('<EndToEndId>M0003-2026</EndToEndId>')
    m0005_pos = result.find('<EndToEndId>M0005-2026</EndToEndId>')
    assert m0001_pos < m0003_pos < m0005_pos, "Transactions should be sorted by member_id"


def test_f50_end_to_end_id_format():
    """F-50: EndToEndId format is member_id-year."""
    members = [
        _make_member('M0042', 'Test', 'Member', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0042', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0042', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<EndToEndId>M0042-2026</EndToEndId>' in result


def test_f50_instdamt_with_chf_currency():
    """F-50: InstdAmt has Ccy=CHF."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<InstdAmt Ccy="CHF">120.00</InstdAmt>' in result


def test_f50_creditor_id_in_schme():
    """F-50: Creditor ID is included in the creditor scheme."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<Id>CH12ZZZ00000012345</Id>' in result


def test_f50_creditor_iban():
    """F-50: Creditor IBAN is included in CdtrAcct."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<IBAN>CH9300762011623852957</IBAN>' in result


def test_f50_debtor_name_format():
    """F-50: Debtor name is first_name last_name."""
    members = [
        _make_member('M0001', 'Hans', 'Muller', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<Nm>Hans Muller</Nm>' in result


def test_f50_debtor_iban_from_mandate():
    """F-50: Debtor IBAN comes from the mandate."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH999', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH888', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<IBAN>CH888</IBAN>' in result


def test_f50_dt_of_sgntr_from_mandate():
    """F-50: DtOfSgntr comes from the mandate signed date."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2024-03-15', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<DtOfSgntr>2024-03-15</DtOfSgntr>' in result


def test_f50_pmt_inf_id_format():
    """F-50: PmtInfId format is DD-year-sequence_type."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
        {'mandate_id': 'MD0002', 'member_id': 'M0002', 'sequence': 'RCUR', 'amount': '80.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<PmtInfId>DD-2026-FRST</PmtInfId>' in result
    assert '<PmtInfId>DD-2026-RCUR</PmtInfId>' in result


def test_f50_required_coll_dt():
    """F-50: ReqdColltnDt is the collection_date."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<ReqdColltnDt>2027-01-15</ReqdColltnDt>' in result


def test_f50_sepa_service_level():
    """F-50: SEPA service level is set."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<Cd>SEPA</Cd>' in result


def test_f50_core_local_instrument():
    """F-50: CORE local instrument is set."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<Cd>CORE</Cd>' in result


def test_f50_payment_method():
    """F-50: Payment method is DD."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<PmtMtd>DD</PmtMtd>' in result


def test_f50_ctrlsum_for_all():
    """F-50: CtrlSum in GrpHdr is the sum of all amounts."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
        _make_member('M0003', 'Charlie', 'Test', '1980-01-01', '', '', '', '', 'CH333', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'active'),
        _make_mandate('MD0003', 'M0003', 'CH333', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '35.00'},
        {'mandate_id': 'MD0002', 'member_id': 'M0002', 'sequence': 'FRST', 'amount': '40.00'},
        {'mandate_id': 'MD0003', 'member_id': 'M0003', 'sequence': 'RCUR', 'amount': '30.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<CtrlSum>105.00</CtrlSum>' in result


def test_f50_pmt_inf_ctrlsum():
    """F-50: CtrlSum in each PmtInf is the sum of that sequence's amounts."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
        _make_member('M0003', 'Charlie', 'Test', '1980-01-01', '', '', '', '', 'CH333', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'active'),
        _make_mandate('MD0003', 'M0003', 'CH333', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '35.00'},
        {'mandate_id': 'MD0002', 'member_id': 'M0002', 'sequence': 'FRST', 'amount': '40.00'},
        {'mandate_id': 'MD0003', 'member_id': 'M0003', 'sequence': 'RCUR', 'amount': '30.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    import re
    ctrlsums = re.findall(r'<CtrlSum>([\d.]+)</CtrlSum>', result)
    assert '75.00' in ctrlsums, f"FRST CtrlSum should be 75.00, got {ctrlsums}"
    assert '30.00' in ctrlsums, f"RCUR CtrlSum should be 30.00, got {ctrlsums}"


def test_f50_pmt_inf_nboftxs():
    """F-50: NbOfTxs in each PmtInf matches the number of transactions."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '35.00'},
        {'mandate_id': 'MD0002', 'member_id': 'M0002', 'sequence': 'FRST', 'amount': '40.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<NbOfTxs>2</NbOfTxs>' in result


def test_f50_valid_xml_structure():
    """F-50: The generated XML is valid and has the expected structure."""
    import xml.etree.ElementTree as ET

    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    root = ET.fromstring(result)
    assert 'Document' in root.tag
    assert 'xmlns=' in result
    assert 'pain.008.001.08' in result


def test_f50_multiple_rcur_transactions_sorted():
    """F-50: Multiple RCUR transactions are sorted by member_id."""
    members = [
        _make_member('M0005', 'Eve', 'Test', '1970-01-01', '', '', '', '', 'CH555', '', 'regular', '2020-01-01', ''),
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0003', 'Charlie', 'Test', '1980-01-01', '', '', '', '', 'CH333', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0005', 'M0005', 'CH555', '2026-01-01', 'active'),
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0003', 'M0003', 'CH333', '2026-01-01', 'active'),
    ]
    collections_prev = [
        {'mandate_id': 'MD0005', 'date': '2026-01-15'},
        {'mandate_id': 'MD0001', 'date': '2026-01-15'},
        {'mandate_id': 'MD0003', 'date': '2026-01-15'},
    ]
    from clubadmin.direct_debit import process_direct_debit
    owed = [
        {'member_id': 'M0005', 'amount': '50.00'},
        {'member_id': 'M0001', 'amount': '120.00'},
        {'member_id': 'M0003', 'amount': '30.00'},
    ]
    collections, _ = process_direct_debit(members, mandates, owed, collections_prev, CONFIG)

    result = generate_pain008(collections, mandates, members, CONFIG)

    m0001_pos = result.find('<EndToEndId>M0001-2026</EndToEndId>')
    m0003_pos = result.find('<EndToEndId>M0003-2026</EndToEndId>')
    m0005_pos = result.find('<EndToEndId>M0005-2026</EndToEndId>')
    assert m0001_pos < m0003_pos < m0005_pos, "RCUR transactions should be sorted by member_id"


def test_f50_mixed_frst_rcur_sorted_within_sequence():
    """F-50: FRST and RCUR are each sorted by member_id within their sequence."""
    members = [
        _make_member('M0005', 'Eve', 'Test', '1970-01-01', '', '', '', '', 'CH555', '', 'regular', '2020-01-01', ''),
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0003', 'Charlie', 'Test', '1980-01-01', '', '', '', '', 'CH333', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0005', 'M0005', 'CH555', '2026-01-01', 'active'),
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0003', 'M0003', 'CH333', '2026-01-01', 'active'),
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0005', 'member_id': 'M0005', 'sequence': 'FRST', 'amount': '50.00'},
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
        {'mandate_id': 'MD0003', 'member_id': 'M0003', 'sequence': 'RCUR', 'amount': '30.00'},
        {'mandate_id': 'MD0002', 'member_id': 'M0002', 'sequence': 'RCUR', 'amount': '80.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    frst_m0001 = result.find('<EndToEndId>M0001-2026</EndToEndId>')
    frst_m0005 = result.find('<EndToEndId>M0005-2026</EndToEndId>')
    rcur_m0002 = result.find('<EndToEndId>M0002-2026</EndToEndId>')
    rcur_m0003 = result.find('<EndToEndId>M0003-2026</EndToEndId>')

    assert frst_m0001 > 0, "FRST M0001 should be present"
    assert frst_m0005 > 0, "FRST M0005 should be present"
    assert rcur_m0002 > 0, "RCUR M0002 should be present"
    assert rcur_m0003 > 0, "RCUR M0003 should be present"

    frst_section = result[result.find('<PmtInfId>DD-2026-FRST</PmtInfId>'):
                          result.find('<PmtInfId>DD-2026-RCUR</PmtInfId>')]
    assert frst_section.find('<EndToEndId>M0001-2026</EndToEndId>') < \
           frst_section.find('<EndToEndId>M0005-2026</EndToEndId>'), \
           "FRST transactions should be sorted by member_id"

    rcur_section = result[result.find('<PmtInfId>DD-2026-RCUR</PmtInfId>'):]
    assert rcur_section.find('<EndToEndId>M0002-2026</EndToEndId>') < \
           rcur_section.find('<EndToEndId>M0003-2026</EndToEndId>'), \
           "RCUR transactions should be sorted by member_id"


def test_f50_amount_with_two_decimals():
    """F-50: Amounts are formatted with exactly two decimals."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '100.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<InstdAmt Ccy="CHF">100.00</InstdAmt>' in result
    assert '<CtrlSum>100.00</CtrlSum>' in result


def test_f50_end_to_end_id_unique_per_member():
    """F-50: EndToEndId is unique per member (member_id-year)."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', 'CH222', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
        _make_mandate('MD0002', 'M0002', 'CH222', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
        {'mandate_id': 'MD0002', 'member_id': 'M0002', 'sequence': 'FRST', 'amount': '80.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert result.count('<EndToEndId>M0001-2026</EndToEndId>') == 1
    assert result.count('<EndToEndId>M0002-2026</EndToEndId>') == 1


def test_f50_initgpty_creditor_name():
    """F-50: InitgPty contains the creditor name."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<InitgPty>' in result
    assert '<Nm>SC Example</Nm>' in result


def test_f50_credtr_name():
    """F-50: Cdtr contains the creditor name."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    cdtr_section = result[result.find('<Cdtr>'):
                          result.find('</Cdtr>') + len('</Cdtr>')]
    assert '<Nm>SC Example</Nm>' in cdtr_section


def test_f50_mandate_id_in_mndtrltdinf():
    """F-50: MndtId is in MndtRltdInf."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<MndtRltdInf>' in result
    assert '<MndtId>MD0001</MndtId>' in result


def test_f50_only_pmtinf_for_existing_sequences():
    """F-50: Only create PmtInf for sequences that have transactions."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH111', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH111', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert '<PmtInfId>DD-2026-FRST</PmtInfId>' in result
    assert '<PmtInfId>DD-2026-RCUR</PmtInfId>' not in result


def test_f50_xml_ending_with_newline():
    """F-50: XML ends with a newline."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', 'CH123', '', 'regular', '2020-01-01', ''),
    ]
    mandates = [
        _make_mandate('MD0001', 'M0001', 'CH123', '2026-01-01', 'active'),
    ]
    collections = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'sequence': 'FRST', 'amount': '120.00'},
    ]

    result = generate_pain008(collections, mandates, members, CONFIG)

    assert result.endswith('\n'), "XML should end with a newline"


if __name__ == '__main__':
    import traceback
    tests = [
        test_f50_single_frst_transaction,
        test_f50_frst_before_rcur,
        test_f50_no_rcur_if_empty,
        test_f50_no_frst_if_empty,
        test_f50_transactions_sorted_by_member_id,
        test_f50_end_to_end_id_format,
        test_f50_instdamt_with_chf_currency,
        test_f50_creditor_id_in_schme,
        test_f50_creditor_iban,
        test_f50_debtor_name_format,
        test_f50_debtor_iban_from_mandate,
        test_f50_dt_of_sgntr_from_mandate,
        test_f50_pmt_inf_id_format,
        test_f50_required_coll_dt,
        test_f50_sepa_service_level,
        test_f50_core_local_instrument,
        test_f50_payment_method,
        test_f50_ctrlsum_for_all,
        test_f50_pmt_inf_ctrlsum,
        test_f50_pmt_inf_nboftxs,
        test_f50_valid_xml_structure,
        test_f50_multiple_rcur_transactions_sorted,
        test_f50_mixed_frst_rcur_sorted_within_sequence,
        test_f50_amount_with_two_decimals,
        test_f50_end_to_end_id_unique_per_member,
        test_f50_initgpty_creditor_name,
        test_f50_credtr_name,
        test_f50_mandate_id_in_mndtrltdinf,
        test_f50_only_pmtinf_for_existing_sequences,
        test_f50_xml_ending_with_newline,
    ]
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            traceback.print_exc()
            failed += 1
    print(f"RESULT passed={len(tests) - failed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
