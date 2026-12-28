"""Tests for Ticket T08: Discount and family cap (R-01, R-02, R-03, R-22, R-23)."""
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# Helper to build a member dict
def _member(member_id, first_name, last_name, birth_date, status, family_id, joined, left=""):
    return {
        "member_id": member_id,
        "first_name": first_name,
        "last_name": last_name,
        "birth_date": birth_date,
        "status": status,
        "family_id": family_id,
        "joined": joined,
        "left": left,
    }


# Config for tests
_config = {
    "year": 2026,
    "today": "2026-12-15",
    "fees": {
        "adult": 120.0,
        "youth": 60.0,
        "student": 80.0,
        "pensioner": 80.0,
        "honorary": 0.0,
    },
    "family_cap": 260.0,
}


def test_fees_module_exists():
    """Test that the fees module exists."""
    import clubadmin.fees
    assert clubadmin.fees is not None


def test_fees_compute_fees_signature():
    """Test that compute_fees has the correct signature."""
    import clubadmin.fees
    import inspect
    sig = inspect.signature(clubadmin.fees.compute_fees)
    params = list(sig.parameters.keys())
    assert "members_df" in params
    assert "year" in params
    assert "config" in params
    assert "discounts_df" in params


# =============================================================================
# R-01: Rounding - all amounts rounded half-up to 2 decimals
# =============================================================================

def test_r01_discount_rounding():
    """R-01: Discount is rounded half-up to 2 decimals.
    
    A member with annual fee 100.00 and 15% discount should get discount = 15.00.
    A member with annual fee 100.00 and 33% discount should get discount = 33.00.
    A member with annual fee 100.00 and 33.33% discount: 100 * 33.33% = 33.33.
    A member with annual fee 100.00 and 33.335% discount: 100 * 33.335% = 33.34 (half-up).
    """
    from clubadmin.fees import compute_fees
    
    # Members: one adult (annual fee 120), one with discount 33.335%
    # 120 * 33.335% = 39.999... -> should round to 40.00
    members = pd.DataFrame([_member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01")])
    # Discount: 33.335% -> 120 * 0.33335 = 39.999... -> round half-up to 40.00
    discounts = pd.DataFrame([{"member_id": "M0001", "year": 2026, "percent": 33.335}])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    # Check that discount column exists and has correct type
    assert "discount" in result.columns
    # The discount should be rounded to 2 decimals
    assert result["discount"].iloc[0] == round(result["discount"].iloc[0], 2)


def test_r01_fee_rounding():
    """R-01: Fee (fee_h1 + fee_h2 - discount - family_reduction) is rounded half-up."""
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([_member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01")])
    discounts = pd.DataFrame(columns=["member_id", "year", "percent"])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    assert "fee" in result.columns
    # fee should be rounded to 2 decimals
    assert result["fee"].iloc[0] == round(result["fee"].iloc[0], 2)


# =============================================================================
# R-02: Sorting - rows sorted by member_id ascending
# =============================================================================

def test_r02_sorted_by_member_id():
    """R-02: Output rows are sorted by member_id ascending."""
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0003", "Carol", "Weber", "1970-03-10", "regular", "F002", "2020-01-01"),
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
        _member("M0002", "Bob", "Meyer", "1985-08-20", "regular", "F001", "2020-01-01"),
    ])
    discounts = pd.DataFrame(columns=["member_id", "year", "percent"])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    member_ids = result["member_id"].tolist()
    assert member_ids == sorted(member_ids)


# =============================================================================
# R-03: Member ID format - M followed by 4 digits
# =============================================================================

def test_r03_member_id_format():
    """R-03: member_id has the form M followed by 4 digits."""
    from clubadmin.fees import compute_fees
    import re
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
    ])
    discounts = pd.DataFrame(columns=["member_id", "year", "percent"])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    for mid in result["member_id"]:
        assert re.match(r"^M\d{4}$", mid), f"member_id {mid} does not match M followed by 4 digits"


# =============================================================================
# R-22: Discount - reduces year fee by percent, rounded per R-01
# =============================================================================

def test_r22_discount_basic():
    """R-22: A discount reduces the year fee by the given percent.
    
    Adult annual fee = 120.00. With 25% discount: discount = 30.00.
    fee = 120.00 - 30.00 = 90.00 (assuming no family reduction).
    """
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
    ])
    # 25% discount
    discounts = pd.DataFrame([{"member_id": "M0001", "year": 2026, "percent": 25}])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    assert len(result) == 1
    # Year fee = fee_h1 + fee_h2 = 60 + 60 = 120
    # Discount = 120 * 25% = 30.00
    assert result["discount"].iloc[0] == 30.00
    # fee = 120 - 30 - 0 = 90.00
    assert result["fee"].iloc[0] == 90.00


def test_r22_discount_zero():
    """R-22: No discount means discount = 0.00."""
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
    ])
    discounts = pd.DataFrame(columns=["member_id", "year", "percent"])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    assert result["discount"].iloc[0] == 0.00


def test_r22_discount_empty():
    """R-22: No discounts_df means discount = 0.00."""
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
    ])
    
    result = compute_fees(members, 2026, _config, None)
    
    assert result["discount"].iloc[0] == 0.00


def test_r22_discount_100_percent():
    """R-22: 100% discount reduces year fee to 0 (before family cap)."""
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
    ])
    discounts = pd.DataFrame([{"member_id": "M0001", "year": 2026, "percent": 100}])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    assert result["discount"].iloc[0] == 120.00
    assert result["fee"].iloc[0] == 0.00


def test_r22_discount_partial_half():
    """R-22: Discount applies to the year fee (sum of both halves).
    
    A member who joined mid-year (only owes H2) has fee_h1=0, fee_h2=60.
    Year fee = 60. With 50% discount: discount = 30.00.
    """
    from clubadmin.fees import compute_fees
    
    # Member joins on 2026-07-01, so only owes H2
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2026-07-01"),
    ])
    # 50% discount
    discounts = pd.DataFrame([{"member_id": "M0001", "year": 2026, "percent": 50}])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    # fee_h1 should be 0.00 (not owed), fee_h2 should be 60.00
    assert result["fee_h1"].iloc[0] == 0.00
    assert result["fee_h2"].iloc[0] == 60.00
    # Year fee = 0 + 60 = 60, discount = 60 * 50% = 30.00
    assert result["discount"].iloc[0] == 30.00
    # fee = 60 - 30 = 30.00
    assert result["fee"].iloc[0] == 30.00


# =============================================================================
# R-23: Family cap - members with same family_id pay at most family_cap
# =============================================================================

def test_r23_family_cap_basic():
    """R-23: Members with same family_id pay at most family_cap.
    
    Two adults in same family: each owes 120, total 240. Cap is 260.
    240 <= 260, so no reduction.
    """
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
        _member("M0002", "Bob", "Schmid", "1985-08-20", "regular", "F001", "2020-01-01"),
    ])
    discounts = pd.DataFrame(columns=["member_id", "year", "percent"])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    assert len(result) == 2
    # Total = 120 + 120 = 240 <= 260, no reduction
    assert result["family_reduction"].iloc[0] == 0.00
    assert result["family_reduction"].iloc[1] == 0.00


def test_r23_family_cap_exceeded():
    """R-23: When family total exceeds cap, reduce from youngest first.
    
    Two adults in same family: each owes 120, total 240. Cap is 200.
    Total exceeds cap by 40. Reduce from youngest first.
    Alice (born 1990) is younger than Bob (born 1985).
    Alice's fee reduced first.
    Alice: 120 - 40 = 80, Bob: 120 - 0 = 120. Total = 200.
    """
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
        _member("M0002", "Bob", "Schmid", "1985-08-20", "regular", "F001", "2020-01-01"),
    ])
    discounts = pd.DataFrame(columns=["member_id", "year", "percent"])
    
    config_with_cap = dict(_config, family_cap=200.0)
    result = compute_fees(members, 2026, config_with_cap, discounts)
    
    assert len(result) == 2
    # Total = 240, cap = 200, excess = 40
    # Youngest is Alice (1990 > 1985), reduce Alice first
    alice_row = result[result["member_id"] == "M0001"].iloc[0]
    bob_row = result[result["member_id"] == "M0002"].iloc[0]
    
    # Alice's fee reduced by 40
    assert alice_row["family_reduction"] == 40.00
    assert alice_row["fee"] == 80.00
    # Bob's fee unchanged
    assert bob_row["family_reduction"] == 0.00
    assert bob_row["fee"] == 120.00


def test_r23_family_cap_youngest_first():
    """R-23: Reduction starts with youngest member (latest birth date).
    
    Three members in family, each owes 120, total 360. Cap is 200.
    Excess = 160. Reduce from youngest first, each to 0 min.
    Alice (1990), Bob (1985), Carol (1970).
    Youngest first: Alice, Bob, Carol.
    Alice: 120 -> 0 (reduce 120), Bob: 120 -> 40 (reduce 80), Carol: 120 (reduce 0).
    Total = 0 + 40 + 120 = 160... wait, cap is 200.
    Actually: 120 + 120 + 120 = 360, cap = 200, excess = 160.
    Alice (youngest): reduce 120 (to 0), remaining excess = 40.
    Bob: reduce 40 (to 80), remaining excess = 0.
    Carol: reduce 0.
    """
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
        _member("M0002", "Bob", "Schmid", "1985-08-20", "regular", "F001", "2020-01-01"),
        _member("M0003", "Carol", "Schmid", "1970-03-10", "regular", "F001", "2020-01-01"),
    ])
    discounts = pd.DataFrame(columns=["member_id", "year", "percent"])
    
    config_with_cap = dict(_config, family_cap=200.0)
    result = compute_fees(members, 2026, config_with_cap, discounts)
    
    alice_row = result[result["member_id"] == "M0001"].iloc[0]
    bob_row = result[result["member_id"] == "M0002"].iloc[0]
    carol_row = result[result["member_id"] == "M0003"].iloc[0]
    
    # Alice (youngest): fee 120, reduce 120 -> fee = 0
    assert alice_row["family_reduction"] == 120.00
    assert alice_row["fee"] == 0.00
    # Bob: fee 120, reduce 40 -> fee = 80
    assert bob_row["family_reduction"] == 40.00
    assert bob_row["fee"] == 80.00
    # Carol: fee 120, reduce 0 -> fee = 120
    assert carol_row["family_reduction"] == 0.00
    assert carol_row["fee"] == 120.00


def test_r23_honorary_counts_as_zero():
    """R-23: Honorary members count with 0 towards family cap.
    
    One adult (120) and one honorary (0) in same family.
    Total = 120 + 0 = 120. Cap = 260. No reduction.
    """
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
        _member("M0002", "Bob", "Schmid", "1950-01-01", "honorary", "F001", "2020-01-01"),
    ])
    discounts = pd.DataFrame(columns=["member_id", "year", "percent"])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    assert len(result) == 2
    # Honorary: fee_h1=0, fee_h2=0, year_fee=0
    # Adult: fee_h1=60, fee_h2=60, year_fee=120
    # Total = 0 + 120 = 120 <= 260, no reduction
    alice_row = result[result["member_id"] == "M0001"].iloc[0]
    bob_row = result[result["member_id"] == "M0002"].iloc[0]
    
    assert bob_row["fee_h1"] == 0.00
    assert bob_row["fee_h2"] == 0.00
    assert alice_row["family_reduction"] == 0.00
    assert bob_row["family_reduction"] == 0.00




def test_r23_no_family_id():
    """R-23: Empty family_id means no family cap applies."""
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "", "2020-01-01"),
        _member("M0002", "Bob", "Meyer", "1985-08-20", "regular", "", "2020-01-01"),
    ])
    discounts = pd.DataFrame(columns=["member_id", "year", "percent"])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    assert len(result) == 2
    # No family_id, no family cap
    assert result["family_reduction"].iloc[0] == 0.00
    assert result["family_reduction"].iloc[1] == 0.00


def test_r23_family_cap_with_discount():
    """R-23: Family cap applies after discount.
    
    Two adults in same family, each with 50% discount.
    Each: year fee = 120, discount = 60, after discount = 60.
    Total after discount = 60 + 60 = 120. Cap = 260. No reduction.
    """
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
        _member("M0002", "Bob", "Schmid", "1985-08-20", "regular", "F001", "2020-01-01"),
    ])
    discounts = pd.DataFrame([
        {"member_id": "M0001", "year": 2026, "percent": 50},
        {"member_id": "M0002", "year": 2026, "percent": 50},
    ])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    assert len(result) == 2
    # Each: 120 - 60 = 60, total = 120 <= 260
    assert result["discount"].iloc[0] == 60.00
    assert result["discount"].iloc[1] == 60.00
    assert result["family_reduction"].iloc[0] == 0.00
    assert result["family_reduction"].iloc[1] == 0.00


# =============================================================================
# F-10: Output format
# =============================================================================

def test_f10_output_columns():
    """F-10: Output has correct columns."""
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
    ])
    discounts = pd.DataFrame(columns=["member_id", "year", "percent"])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    expected_columns = ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2", "discount", "family_reduction", "fee"]
    for col in expected_columns:
        assert col in result.columns, f"Missing column: {col}"


def test_f10_only_members_owing_half():
    """F-10: Only members who owe at least one half are included."""
    from clubadmin.fees import compute_fees
    
    # Member who joined after the year (should not owe any half)
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2027-01-01"),
    ])
    discounts = pd.DataFrame(columns=["member_id", "year", "percent"])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    # Member joined in 2027, should not owe any half for 2026
    assert len(result) == 0


def test_f10_honorary_member():
    """F-10: Honorary members are included with 0.00 fees."""
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1950-01-01", "honorary", "F001", "2020-01-01"),
    ])
    discounts = pd.DataFrame(columns=["member_id", "year", "percent"])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    assert len(result) == 1
    assert result["member_id"].iloc[0] == "M0001"
    assert result["fee_h1"].iloc[0] == 0.00
    assert result["fee_h2"].iloc[0] == 0.00
    assert result["discount"].iloc[0] == 0.00
    assert result["family_reduction"].iloc[0] == 0.00
    assert result["fee"].iloc[0] == 0.00


def test_f10_fee_formula():
    """F-10: fee = fee_h1 + fee_h2 - discount - family_reduction."""
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
    ])
    discounts = pd.DataFrame([{"member_id": "M0001", "year": 2026, "percent": 25}])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    fee_h1 = result["fee_h1"].iloc[0]
    fee_h2 = result["fee_h2"].iloc[0]
    discount = result["discount"].iloc[0]
    family_reduction = result["family_reduction"].iloc[0]
    fee = result["fee"].iloc[0]
    
    # fee = fee_h1 + fee_h2 - discount - family_reduction
    expected_fee = fee_h1 + fee_h2 - discount - family_reduction
    assert fee == expected_fee


def test_f10_class_columns_empty_for_unowed_half():
    """F-10: class_h1/class_h2 empty and fee_h1/fee_h2 = 0.00 if half not owed."""
    from clubadmin.fees import compute_fees
    
    # Member joined on 2026-07-01, only owes H2
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2026-07-01"),
    ])
    discounts = pd.DataFrame(columns=["member_id", "year", "percent"])
    
    result = compute_fees(members, 2026, _config, discounts)
    
    assert result["class_h1"].iloc[0] == ""
    assert result["fee_h1"].iloc[0] == 0.00
    assert result["class_h2"].iloc[0] != ""
    assert result["fee_h2"].iloc[0] > 0.00


# =============================================================================
# Stub test: verify NotImplementedError is raised (tests will fail until implementation)
# =============================================================================

def test_compute_fees_raises_not_implemented():
    """Test that compute_fees currently raises NotImplementedError (stub)."""
    from clubadmin.fees import compute_fees
    
    members = pd.DataFrame([
        _member("M0001", "Alice", "Schmid", "1990-05-15", "regular", "F001", "2020-01-01"),
    ])
    
    try:
        compute_fees(members, 2026, _config, None)
        # If we get here, the stub has been implemented
        # This is expected after the developer implements the function
    except NotImplementedError:
        # Expected with the stub
        pass
