# R-21 to R-23: Fee computation tests
def test_fee_adult_full_year():
    """R-21: Adult member, full year = 120"""
    import main
    member = {'member_id': 'M0001', 'birth_date': '1990-06-15', 'status': 'regular',
              'family_id': '', 'joined': '2020-01-01', 'left': ''}
    config = {'year': 2026, 'today': '2026-11-01',
              'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0},
              'family_cap': 260}
    rows = main.compute_fees([member], config, {}, {'M0001': 'regular'})
    assert len(rows) == 1
    assert rows[0]['fee'] == 120.0
    assert rows[0]['class_h1'] == 'adult'
    assert rows[0]['class_h2'] == 'adult'

def test_fee_youth_full_year():
    """R-21: Youth member (age 17), full year = 60"""
    import main
    member = {'member_id': 'M0002', 'birth_date': '2009-06-15', 'status': 'regular',
              'family_id': '', 'joined': '2020-01-01', 'left': ''}
    config = {'year': 2026, 'today': '2026-11-01',
              'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0},
              'family_cap': 260}
    rows = main.compute_fees([member], config, {}, {'M0002': 'regular'})
    assert len(rows) == 1
    assert rows[0]['fee'] == 60.0
    assert rows[0]['class_h1'] == 'youth'
    assert rows[0]['class_h2'] == 'youth'

def test_fee_student():
    """R-21: Student member, full year = 80"""
    import main
    member = {'member_id': 'M0003', 'birth_date': '2000-06-15', 'status': 'student',
              'family_id': '', 'joined': '2020-01-01', 'left': ''}
    config = {'year': 2026, 'today': '2026-11-01',
              'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0},
              'family_cap': 260}
    rows = main.compute_fees([member], config, {}, {'M0003': 'student'})
    assert len(rows) == 1
    assert rows[0]['fee'] == 80.0
    assert rows[0]['class_h1'] == 'student'
    assert rows[0]['class_h2'] == 'student'

def test_fee_pensioner_full_year():
    """R-21: Pensioner member, full year = 60"""
    import main
    member = {'member_id': 'M0004', 'birth_date': '1950-06-15', 'status': 'pensioner',
              'family_id': '', 'joined': '2020-01-01', 'left': ''}
    config = {'year': 2026, 'today': '2026-11-01',
              'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0},
              'family_cap': 260}
    rows = main.compute_fees([member], config, {}, {'M0004': 'pensioner'})
    assert len(rows) == 1
    assert rows[0]['fee'] == 60.0

def test_fee_honorary():
    """R-21: Honorary member, fee = 0"""
    import main
    member = {'member_id': 'M0005', 'birth_date': '1950-06-15', 'status': 'honorary',
              'family_id': '', 'joined': '2020-01-01', 'left': ''}
    config = {'year': 2026, 'today': '2026-11-01',
              'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0},
              'family_cap': 260}
    rows = main.compute_fees([member], config, {}, {'M0005': 'honorary'})
    assert len(rows) == 1
    assert rows[0]['fee'] == 0.0

def test_fee_left_before_year():
    """R-21: Member who left before the year owes nothing"""
    import main
    member = {'member_id': 'M0006', 'birth_date': '1990-06-15', 'status': 'regular',
              'family_id': '', 'joined': '2020-01-01', 'left': '2025-06-01'}
    config = {'year': 2026, 'today': '2026-11-01',
              'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0},
              'family_cap': 260}
    rows = main.compute_fees([member], config, {}, {'M0006': 'regular'})
    assert len(rows) == 0

def test_fee_left_in_h1():
    """R-21: Member who left in H1 only owes H1"""
    import main
    member = {'member_id': 'M0007', 'birth_date': '1990-06-15', 'status': 'regular',
              'family_id': '', 'joined': '2020-01-01', 'left': '2026-04-01'}
    config = {'year': 2026, 'today': '2026-11-01',
              'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0},
              'family_cap': 260}
    rows = main.compute_fees([member], config, {}, {'M0007': 'regular'})
    assert len(rows) == 1
    assert rows[0]['class_h1'] == 'adult'
    assert rows[0]['class_h2'] == ''
    assert rows[0]['fee'] == 60.0

def test_fee_left_in_h2():
    """R-21: Member who left in H2 owes both H1 and H2"""
    import main
    member = {'member_id': 'M0008', 'birth_date': '1990-06-15', 'status': 'regular',
              'family_id': '', 'joined': '2020-01-01', 'left': '2026-09-01'}
    config = {'year': 2026, 'today': '2026-11-01',
              'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0},
              'family_cap': 260}
    rows = main.compute_fees([member], config, {}, {'M0008': 'regular'})
    assert len(rows) == 1
    assert rows[0]['class_h1'] == 'adult'
    assert rows[0]['class_h2'] == 'adult'
    assert rows[0]['fee'] == 120.0

def test_fee_joined_after_year():
    """R-21: Member who joined after the year owes nothing"""
    import main
    member = {'member_id': 'M0009', 'birth_date': '1990-06-15', 'status': 'regular',
              'family_id': '', 'joined': '2027-01-01', 'left': ''}
    config = {'year': 2026, 'today': '2026-11-01',
              'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0},
              'family_cap': 260}
    rows = main.compute_fees([member], config, {}, {'M0009': 'regular'})
    assert len(rows) == 0

def test_fee_joined_in_h2():
    """R-21: Member who joined in H2 only owes H2"""
    import main
    member = {'member_id': 'M0010', 'birth_date': '1990-06-15', 'status': 'regular',
              'family_id': '', 'joined': '2026-08-01', 'left': ''}
    config = {'year': 2026, 'today': '2026-11-01',
              'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0},
              'family_cap': 260}
    rows = main.compute_fees([member], config, {}, {'M0010': 'regular'})
    assert len(rows) == 1
    assert rows[0]['class_h1'] == ''
    assert rows[0]['class_h2'] == 'adult'
    assert rows[0]['fee'] == 60.0

def test_fee_discount():
    """R-22: 10% discount on 120 = 12, fee = 108"""
    import main
    member = {'member_id': 'M0011', 'birth_date': '1990-06-15', 'status': 'regular',
              'family_id': '', 'joined': '2020-01-01', 'left': ''}
    config = {'year': 2026, 'today': '2026-11-01',
              'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0},
              'family_cap': 260}
    discounts = {'M0011': {'2026': 10.0}}
    rows = main.compute_fees([member], config, discounts, {'M0011': 'regular'})
    assert len(rows) == 1
    assert rows[0]['discount'] == 12.0
    assert rows[0]['fee'] == 108.0

def test_fee_no_family_reduction_under_cap():
    """R-23: No family reduction when under cap"""
    import main
    members = [
        {'member_id': 'M0012', 'birth_date': '1990-06-15', 'status': 'regular',
         'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0013', 'birth_date': '1992-06-15', 'status': 'regular',
         'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ]
    config = {'year': 2026, 'today': '2026-11-01',
              'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0},
              'family_cap': 260}
    rows = main.compute_fees(members, config, {}, {'M0012': 'regular', 'M0013': 'regular'})
    assert len(rows) == 2
    for r in rows:
        assert r['family_reduction'] == 0.0
        assert r['fee'] == 120.0

def test_fee_family_cap():
    """R-23: Family cap reduces youngest member's fee"""
    import main
    members = [
        {'member_id': 'M0020', 'birth_date': '1960-06-15', 'status': 'regular',
         'family_id': 'F010', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0021', 'birth_date': '1962-06-15', 'status': 'regular',
         'family_id': 'F010', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M0022', 'birth_date': '1990-06-15', 'status': 'regular',
         'family_id': 'F010', 'joined': '2020-01-01', 'left': ''},
    ]
    config = {'year': 2026, 'today': '2026-11-01',
              'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0},
              'family_cap': 260}
    rows = main.compute_fees(members, config, {},
                             {'M0020': 'regular', 'M0021': 'regular', 'M0022': 'regular'})
    assert len(rows) == 3
    total_fee = sum(r['fee'] for r in rows)
    assert total_fee == 260.0

def test_round_half_up():
    """R-01: Rounding half up"""
    import main
    assert main.round2(0.005) == 0.01
    assert main.round2(0.015) == 0.02
    assert main.round2(0.025) == 0.03
    assert main.round2(0.035) == 0.04
    assert main.round2(0.045) == 0.05
    assert main.round2(0.055) == 0.06
    assert main.round2(1.005) == 1.01
    assert main.round2(120 / 2) == 60.0
    assert main.round2(60 / 2) == 30.0
