#!/usr/bin/env python3
"""Tests for T10: Direct debit module."""

import os
import sys
import tempfile
import json
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.direct_debit import (
    process_direct_debit, write_collections, write_pain008, _round2
)
from club_admin.datatypes import CollectionRecord


def _make_config(year=2026, today="2026-12-15", collection_date="2027-01-15"):
    return {
        "year": year,
        "today": today,
        "collection_date": collection_date,
        "creditor": {
            "name": "SC Example",
            "iban": "CH9300762011623852957",
            "creditor_id": "CH12ZZZ00000012345",
        },
    }


def _make_members(members_data):
    """Create a members DataFrame from list of dicts."""
    return pd.DataFrame(members_data, dtype=str)


def _make_mandates(mandates_data):
    """Create a mandates DataFrame from list of dicts."""
    return pd.DataFrame(mandates_data, dtype=str)


def _make_owed(owed_data):
    """Create an owed DataFrame from list of dicts."""
    return pd.DataFrame(owed_data, dtype=str)


def _make_collections_prev(collections_data):
    """Create a collections_prev DataFrame from list of dicts."""
    return pd.DataFrame(collections_data, dtype=str)


def _make_allocations(allocations_data):
    """Create allocations list from list of dicts."""
    return allocations_data


def test_round2_basic():
    """Test _round2 function."""
    assert _round2(1.005) == 1.01
    assert _round2(1.004) == 1.0
    assert _round2(120.0) == 120.0
    assert _round2(0.005) == 0.01
    assert _round2(0.004) == 0.0


def test_process_direct_debit_empty():
    """Test with no mandates."""
    data = {
        "config": _make_config(),
        "mandates": pd.DataFrame(),
        "collections_prev": pd.DataFrame(),
        "members_current": pd.DataFrame(),
        "owed": pd.DataFrame(),
        "allocations": [],
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }
    collections = process_direct_debit(data)
    assert len(collections) == 0


def test_process_direct_debit_no_active_mandate():
    """Test with mandates but none active."""
    members = _make_members([{
        "member_id": "M0001", "first_name": "John", "last_name": "Doe",
        "birth_date": "1990-01-01", "street": "123 Main St",
        "zip": "12345", "city": "Springfield", "email": "john@example.com",
        "iban": "CH1234567890", "family_id": "",
        "status": "regular", "joined": "2020-01-01", "left": "",
    }])
    mandates = _make_mandates([{
        "mandate_id": "MD001", "member_id": "M0001",
        "iban": "CH1234567890", "signed": "2026-01-01", "status": "inactive",
    }])
    owed = _make_owed([{
        "member_id": "M0001", "amount": "120.00",
    }])
    data = {
        "config": _make_config(),
        "mandates": mandates,
        "collections_prev": pd.DataFrame(),
        "members_current": members,
        "owed": owed,
        "allocations": [],
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }
    collections = process_direct_debit(data)
    assert len(collections) == 0


def test_process_direct_debit_active_mandate_owed():
    """Test with active mandate and owed amount."""
    members = _make_members([{
        "member_id": "M0001", "first_name": "John", "last_name": "Doe",
        "birth_date": "1990-01-01", "street": "123 Main St",
        "zip": "12345", "city": "Springfield", "email": "john@example.com",
        "iban": "CH1234567890", "family_id": "",
        "status": "regular", "joined": "2020-01-01", "left": "",
    }])
    mandates = _make_mandates([{
        "mandate_id": "MD001", "member_id": "M0001",
        "iban": "CH1234567890", "signed": "2026-01-01", "status": "active",
    }])
    owed = _make_owed([{
        "member_id": "M0001", "amount": "120.00",
    }])
    data = {
        "config": _make_config(),
        "mandates": mandates,
        "collections_prev": pd.DataFrame(),
        "members_current": members,
        "owed": owed,
        "allocations": [],
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }
    collections = process_direct_debit(data)
    assert len(collections) == 1
    assert collections[0].member_id == "M0001"
    assert collections[0].mandate_id == "MD001"
    assert collections[0].sequence == "FRST"
    assert collections[0].amount == 120.00


def test_process_direct_debit_rcur_sequence():
    """Test RCUR sequence when mandate has previous collection."""
    members = _make_members([{
        "member_id": "M0001", "first_name": "John", "last_name": "Doe",
        "birth_date": "1990-01-01", "street": "123 Main St",
        "zip": "12345", "city": "Springfield", "email": "john@example.com",
        "iban": "CH1234567890", "family_id": "",
        "status": "regular", "joined": "2020-01-01", "left": "",
    }])
    mandates = _make_mandates([{
        "mandate_id": "MD001", "member_id": "M0001",
        "iban": "CH1234567890", "signed": "2026-01-01", "status": "active",
    }])
    owed = _make_owed([{
        "member_id": "M0001", "amount": "120.00",
    }])
    collections_prev = _make_collections_prev([{
        "mandate_id": "MD001", "date": "2026-01-15",
    }])
    data = {
        "config": _make_config(),
        "mandates": mandates,
        "collections_prev": collections_prev,
        "members_current": members,
        "owed": owed,
        "allocations": [],
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }
    collections = process_direct_debit(data)
    assert len(collections) == 1
    assert collections[0].sequence == "RCUR"


def test_process_direct_debit_left_before_collection():
    """Test that members who left before collection_date are excluded."""
    members = _make_members([{
        "member_id": "M0001", "first_name": "John", "last_name": "Doe",
        "birth_date": "1990-01-01", "street": "123 Main St",
        "zip": "12345", "city": "Springfield", "email": "john@example.com",
        "iban": "CH1234567890", "family_id": "",
        "status": "regular", "joined": "2020-01-01", "left": "2026-06-30",
    }])
    mandates = _make_mandates([{
        "mandate_id": "MD001", "member_id": "M0001",
        "iban": "CH1234567890", "signed": "2026-01-01", "status": "active",
    }])
    owed = _make_owed([{
        "member_id": "M0001", "amount": "120.00",
    }])
    data = {
        "config": _make_config(),
        "mandates": mandates,
        "collections_prev": pd.DataFrame(),
        "members_current": members,
        "owed": owed,
        "allocations": [],
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }
    collections = process_direct_debit(data)
    assert len(collections) == 0


def test_process_direct_debit_no_owed():
    """Test that members with no owed amount are not collected."""
    members = _make_members([{
        "member_id": "M0001", "first_name": "John", "last_name": "Doe",
        "birth_date": "1990-01-01", "street": "123 Main St",
        "zip": "12345", "city": "Springfield", "email": "john@example.com",
        "iban": "CH1234567890", "family_id": "",
        "status": "regular", "joined": "2020-01-01", "left": "",
    }])
    mandates = _make_mandates([{
        "mandate_id": "MD001", "member_id": "M0001",
        "iban": "CH1234567890", "signed": "2026-01-01", "status": "active",
    }])
    owed = pd.DataFrame()  # No owed amounts
    data = {
        "config": _make_config(),
        "mandates": mandates,
        "collections_prev": pd.DataFrame(),
        "members_current": members,
        "owed": owed,
        "allocations": [],
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }
    collections = process_direct_debit(data)
    assert len(collections) == 0


def test_process_direct_debit_returned_member():
    """Test that members in returned payments are excluded."""
    members = _make_members([{
        "member_id": "M0001", "first_name": "John", "last_name": "Doe",
        "birth_date": "1990-01-01", "street": "123 Main St",
        "zip": "12345", "city": "Springfield", "email": "john@example.com",
        "iban": "CH1234567890", "family_id": "",
        "status": "regular", "joined": "2020-01-01", "left": "",
    }])
    mandates = _make_mandates([{
        "mandate_id": "MD001", "member_id": "M0001",
        "iban": "CH1234567890", "signed": "2026-01-01", "status": "active",
    }])
    owed = _make_owed([{
        "member_id": "M0001", "amount": "120.00",
    }])
    allocations = _make_allocations([
        {"booking_id": "B001", "date": "2026-06-01", "member_id": "M0001",
         "rule": "R-40", "item_year": 2026, "item_kind": "fee", "amount": 120.00},
        {"booking_id": "B002", "date": "2026-07-01", "member_id": "M0001",
         "rule": "R-48", "item_year": 2026, "item_kind": "fee", "amount": -120.00},
    ])
    data = {
        "config": _make_config(),
        "mandates": mandates,
        "collections_prev": pd.DataFrame(),
        "members_current": members,
        "owed": owed,
        "allocations": allocations,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }
    collections = process_direct_debit(data)
    assert len(collections) == 0


def test_process_direct_debit_latest_signed_wins():
    """Test that latest signed mandate wins for a member."""
    members = _make_members([{
        "member_id": "M0001", "first_name": "John", "last_name": "Doe",
        "birth_date": "1990-01-01", "street": "123 Main St",
        "zip": "12345", "city": "Springfield", "email": "john@example.com",
        "iban": "CH1234567890", "family_id": "",
        "status": "regular", "joined": "2020-01-01", "left": "",
    }])
    mandates = _make_mandates([
        {
            "mandate_id": "MD001", "member_id": "M0001",
            "iban": "CH1111111111111111111", "signed": "2025-01-01",
            "status": "active",
        },
        {
            "mandate_id": "MD002", "member_id": "M0001",
            "iban": "CH2222222222222222222", "signed": "2026-06-01",
            "status": "active",
        },
    ])
    owed = _make_owed([{
        "member_id": "M0001", "amount": "120.00",
    }])
    data = {
        "config": _make_config(),
        "mandates": mandates,
        "collections_prev": pd.DataFrame(),
        "members_current": members,
        "owed": owed,
        "allocations": [],
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }
    collections = process_direct_debit(data)
    assert len(collections) == 1
    assert collections[0].mandate_id == "MD002"


def test_process_direct_debit_sorting():
    """Test that collections are sorted by member_id."""
    members = _make_members([
        {
            "member_id": "M0003", "first_name": "Alice", "last_name": "Smith",
            "birth_date": "1990-01-01", "street": "123 Main St",
            "zip": "12345", "city": "Springfield", "email": "alice@example.com",
            "iban": "CH3333333333333333333", "family_id": "",
            "status": "regular", "joined": "2020-01-01", "left": "",
        },
        {
            "member_id": "M0001", "first_name": "John", "last_name": "Doe",
            "birth_date": "1990-01-01", "street": "123 Main St",
            "zip": "12345", "city": "Springfield", "email": "john@example.com",
            "iban": "CH1234567890", "family_id": "",
            "status": "regular", "joined": "2020-01-01", "left": "",
        },
        {
            "member_id": "M0002", "first_name": "Jane", "last_name": "Doe",
            "birth_date": "1990-01-01", "street": "123 Main St",
            "zip": "12345", "city": "Springfield", "email": "jane@example.com",
            "iban": "CH2222222222222222222", "family_id": "",
            "status": "regular", "joined": "2020-01-01", "left": "",
        },
    ])
    mandates = _make_mandates([
        {"mandate_id": "MD003", "member_id": "M0003", "iban": "CH3333333333333333333",
         "signed": "2026-01-01", "status": "active"},
        {"mandate_id": "MD001", "member_id": "M0001", "iban": "CH1234567890",
         "signed": "2026-01-01", "status": "active"},
        {"mandate_id": "MD002", "member_id": "M0002", "iban": "CH2222222222222222222",
         "signed": "2026-01-01", "status": "active"},
    ])
    owed = _make_owed([
        {"member_id": "M0003", "amount": "80.00"},
        {"member_id": "M0001", "amount": "120.00"},
        {"member_id": "M0002", "amount": "60.00"},
    ])
    data = {
        "config": _make_config(),
        "mandates": mandates,
        "collections_prev": pd.DataFrame(),
        "members_current": members,
        "owed": owed,
        "allocations": [],
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }
    collections = process_direct_debit(data)
    assert len(collections) == 3
    assert collections[0].member_id == "M0001"
    assert collections[1].member_id == "M0002"
    assert collections[2].member_id == "M0003"


def test_write_collections():
    """Test write_collections produces correct CSV."""
    output_dir = tempfile.mkdtemp()
    data = {
        "collections": [
            CollectionRecord(mandate_id="MD001", member_id="M0001",
                           sequence="FRST", amount=120.00),
            CollectionRecord(mandate_id="MD002", member_id="M0002",
                           sequence="RCUR", amount=80.00),
        ],
        "output_dirs": {"output_dir": output_dir},
    }
    write_collections(data)
    df = pd.read_csv(os.path.join(output_dir, "collections.csv"), dtype=str)
    assert len(df) == 2
    assert df.iloc[0]["mandate_id"] == "MD001"
    assert df.iloc[0]["member_id"] == "M0001"
    assert df.iloc[0]["sequence"] == "FRST"
    assert df.iloc[0]["amount"] == "120.00"


def test_write_collections_empty():
    """Test write_collections with no collections."""
    output_dir = tempfile.mkdtemp()
    data = {
        "collections": [],
        "output_dirs": {"output_dir": output_dir},
    }
    write_collections(data)
    df = pd.read_csv(os.path.join(output_dir, "collections.csv"), dtype=str)
    assert len(df) == 0


def test_write_pain008():
    """Test write_pain008 produces correct XML structure."""
    output_dir = tempfile.mkdtemp()
    members = _make_members([
        {
            "member_id": "M0001", "first_name": "John", "last_name": "Doe",
            "birth_date": "1990-01-01", "street": "123 Main St",
            "zip": "12345", "city": "Springfield", "email": "john@example.com",
            "iban": "CH1234567890", "family_id": "",
            "status": "regular", "joined": "2020-01-01", "left": "",
        },
    ])
    mandates = _make_mandates([
        {"mandate_id": "MD001", "member_id": "M0001", "iban": "CH1234567890",
         "signed": "2026-01-01", "status": "active"},
    ])
    data = {
        "collections": [
            CollectionRecord(mandate_id="MD001", member_id="M0001",
                           sequence="FRST", amount=120.00),
        ],
        "config": _make_config(today="2026-11-17", collection_date="2027-01-15"),
        "members_current": members,
        "mandates": mandates,
        "output_dirs": {"output_dir": output_dir},
    }
    write_pain008(data)
    
    xml_path = os.path.join(output_dir, "pain008.xml")
    assert os.path.exists(xml_path)
    
    with open(xml_path, "r") as f:
        content = f.read()
    
    assert 'xmlns="urn:iso:std:iso:20022:tech:xsd:pain.008.001.08"' in content
    assert "<MsgId>DD-2026-2027-01-15</MsgId>" in content
    assert "<CreDtTm>2026-11-17T00:00:00</CreDtTm>" in content
    assert "<NbOfTxs>1</NbOfTxs>" in content
    assert "<CtrlSum>120.00</CtrlSum>" in content
    assert "<EndToEndId>M0001-2026</EndToEndId>" in content
    assert "<Nm>John Doe</Nm>" in content
    assert "<IBAN>CH1234567890</IBAN>" in content
    assert "<MndtId>MD001</MndtId>" in content
    assert "<DtOfSgntr>2026-01-01</DtOfSgntr>" in content


def test_write_pain008_no_collections():
    """Test write_pain008 with no collections produces no file."""
    output_dir = tempfile.mkdtemp()
    data = {
        "collections": [],
        "config": _make_config(),
        "output_dirs": {"output_dir": output_dir},
    }
    write_pain008(data)
    
    xml_path = os.path.join(output_dir, "pain008.xml")
    assert not os.path.exists(xml_path)


def test_write_pain008_two_sequence_types():
    """Test write_pain008 with both FRST and RCUR."""
    output_dir = tempfile.mkdtemp()
    members = _make_members([
        {
            "member_id": "M0001", "first_name": "John", "last_name": "Doe",
            "birth_date": "1990-01-01", "street": "123 Main St",
            "zip": "12345", "city": "Springfield", "email": "john@example.com",
            "iban": "CH1234567890", "family_id": "",
            "status": "regular", "joined": "2020-01-01", "left": "",
        },
        {
            "member_id": "M0002", "first_name": "Jane", "last_name": "Smith",
            "birth_date": "1990-01-01", "street": "456 Main St",
            "zip": "12345", "city": "Springfield", "email": "jane@example.com",
            "iban": "CH2222222222222222222", "family_id": "",
            "status": "regular", "joined": "2020-01-01", "left": "",
        },
    ])
    mandates = _make_mandates([
        {"mandate_id": "MD001", "member_id": "M0001", "iban": "CH1234567890",
         "signed": "2026-01-01", "status": "active"},
        {"mandate_id": "MD002", "member_id": "M0002", "iban": "CH2222222222222222222",
         "signed": "2025-01-01", "status": "active"},
    ])
    data = {
        "collections": [
            CollectionRecord(mandate_id="MD001", member_id="M0001",
                           sequence="FRST", amount=120.00),
            CollectionRecord(mandate_id="MD002", member_id="M0002",
                           sequence="RCUR", amount=80.00),
        ],
        "config": _make_config(today="2026-11-17", collection_date="2027-01-15"),
        "members_current": members,
        "mandates": mandates,
        "output_dirs": {"output_dir": output_dir},
    }
    write_pain008(data)
    
    xml_path = os.path.join(output_dir, "pain008.xml")
    with open(xml_path, "r") as f:
        content = f.read()
    
    # FRST PmtInf should come before RCUR
    frst_pos = content.find("<SeqTp>FRST</SeqTp>")
    rcurl_pos = content.find("<SeqTp>RCUR</SeqTp>")
    assert frst_pos > 0
    assert rcurl_pos > 0
    assert frst_pos < rcurl_pos
    
    # Should have two PmtInf blocks
    assert content.count("<PmtInf>") == 2
    assert content.count("</PmtInf>") == 2


if __name__ == "__main__":
    import traceback
    
    tests = [
        test_round2_basic,
        test_process_direct_debit_empty,
        test_process_direct_debit_no_active_mandate,
        test_process_direct_debit_active_mandate_owed,
        test_process_direct_debit_rcur_sequence,
        test_process_direct_debit_left_before_collection,
        test_process_direct_debit_no_owed,
        test_process_direct_debit_returned_member,
        test_process_direct_debit_latest_signed_wins,
        test_process_direct_debit_sorting,
        test_write_collections,
        test_write_collections_empty,
        test_write_pain008,
        test_write_pain008_no_collections,
        test_write_pain008_two_sequence_types,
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
            traceback.print_exc()
            failed += 1
    
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
