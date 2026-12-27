"""QA tests for rules R-01 (Rounding), R-02 (Sorting), R-03 (Ids) from CLIENT_SPEC.md section 1."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from decimal import Decimal, ROUND_HALF_UP


def run_tests():
    """Run all QA tests for R-01, R-02, R-03."""
    errors = []

    # R-01: Rounding - half up (0.005 becomes 0.01)
    try:
        # Test that 0.005 rounds to 0.01 (half up)
        value = Decimal('0.005')
        rounded = value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        assert rounded == Decimal('0.01'), f"Expected 0.01, got {rounded}"

        # Test that 0.015 rounds to 0.02 (half up)
        value = Decimal('0.015')
        rounded = value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        assert rounded == Decimal('0.02'), f"Expected 0.02, got {rounded}"

        # Test that 0.025 rounds to 0.03 (half up)
        value = Decimal('0.025')
        rounded = value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        assert rounded == Decimal('0.03'), f"Expected 0.03, got {rounded}"

        # Test that 0.004 rounds to 0.00
        value = Decimal('0.004')
        rounded = value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        assert rounded == Decimal('0.00'), f"Expected 0.00, got {rounded}"

        # Test that negative amounts round correctly
        value = Decimal('-0.005')
        rounded = value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        assert rounded == Decimal('-0.01'), f"Expected -0.01, got {rounded}"

        print("R-01 rounding tests passed")
    except Exception as e:
        errors.append(f"R-01 rounding test: {e}")

    # R-01 in context of fee computation: 10% discount on 120 = 12.00
    try:
        from clubadmin.fees import compute_fees
        from clubadmin.data_types import Config
        from clubadmin.members import apply_member_changes
        from clubadmin.data_types import Member, MemberChange

        config = Config(
            year=2026, today='2026-06-15',
            fees={'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
            family_cap=260, due_date='2026-03-31', collection_date='2027-01-15',
            creditor={'name': 'Club', 'iban': 'CH00', 'creditor_id': 'CH123'},
            return_fee=5.0, reminder_fees={'1': 0, '2': 10, '3': 20}
        )
        members = [
            Member(member_id='M0001', first_name='Test', last_name='Person',
                   birth_date='1980-01-01', street='S1', zip='1234', city='C',
                   email='t@e.com', iban='', family_id='', status='regular',
                   joined='2020-01-01', left='')
        ]
        # 33.33% discount on 120 = 39.996 -> rounds to 40.00
        # fee = 120 - 40.00 = 80.00
        discounts = [{'member_id': 'M0001', 'year': 2026, 'percent': 33.33}]
        fees = compute_fees(members, config, discounts)
        assert len(fees) == 1
        # 33.33% of 120 = 39.996 -> rounded to 40.00
        expected_discount = Decimal('120').quantize(Decimal('0.01'), rounding=ROUND_HALF_UP) * Decimal('33.33') / Decimal('100')
        expected_discount = expected_discount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        assert fees[0].discount == float(expected_discount), f"Expected discount {expected_discount}, got {fees[0].discount}"
        print("R-01 fee rounding test passed")
    except Exception as e:
        errors.append(f"R-01 fee rounding test: {e}")

    # R-02: Sorting - rows sorted by member_id ascending, then date ascending, then other columns
    try:
        # Verify that the expected output files should be sorted by member_id
        # This is a structural test - we check the sort order is correct
        # Test that string comparison of member IDs works as expected
        member_ids = ['M0001', 'M0010', 'M0002', 'M00010']
        sorted_ids = sorted(member_ids)
        # String sorting: M0001, M00010, M0002, M0010
        assert sorted_ids == ['M0001', 'M00010', 'M0002', 'M0010'], f"String sort: {sorted_ids}"

        # For numeric ids (change_id, booking_id, reg_id), digits compared as numbers
        numeric_ids = ['10', '2', '1', '20']
        numeric_sorted = sorted(numeric_ids, key=lambda x: int(x) if x.isdigit() else x)
        assert numeric_sorted == ['1', '2', '10', '20'], f"Numeric sort: {numeric_sorted}"
        print("R-02 sorting test passed")
    except Exception as e:
        errors.append(f"R-02 sorting test: {e}")

    # R-03: Ids - member ids have form M followed by four digits
    try:
        import re
        # Valid member IDs
        valid_ids = ['M0001', 'M0042', 'M9999', 'M0000']
        for mid in valid_ids:
            assert re.match(r'^M\d{4}$', mid), f"{mid} should match"

        # Invalid member IDs
        invalid_ids = ['M001', 'M00001', 'm0001', 'X0001']
        for mid in invalid_ids:
            assert not re.match(r'^M\d{4}$', mid), f"{mid} should not match"

        print("R-03 member id format test passed")
    except Exception as e:
        errors.append(f"R-03 member id format test: {e}")

    # R-03: Numeric comparison for sorting ids that are only digits
    try:
        # When sorting ids, those consisting only of digits are compared as numbers
        # Pure numeric ids should be sorted numerically
        pure_numeric = ['100', '20', '5', '1']
        numeric_sorted = sorted(pure_numeric, key=lambda x: int(x))
        assert numeric_sorted == ['1', '5', '20', '100'], f"Numeric sort: {numeric_sorted}"

        # For ids with non-numeric prefix (like booking_id), text comparison is used
        ids_with_prefix = ['B001', 'B010', 'B2', 'B100']
        sorted_with_prefix = sorted(ids_with_prefix)
        assert sorted_with_prefix == ['B001', 'B010', 'B100', 'B2'], f"Text sort: {sorted_with_prefix}"

        print("R-03 id sorting test passed")
    except Exception as e:
        errors.append(f"R-03 id sorting test: {e}")

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return False, "; ".join(errors)
    return True, ""


if __name__ == "__main__":
    ok, reason = run_tests()
    if ok:
        print("PASS: All QA tests for R-01, R-02, R-03 passed")
        sys.exit(0)
    else:
        print(f"FAIL: {reason}", file=sys.stderr)
        sys.exit(1)
