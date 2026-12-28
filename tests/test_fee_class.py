# R-20: Fee class tests
def test_fee_class_adult():
    """R-20: Regular member, age 30 -> adult"""
    import main
    member = {'member_id': 'M0001', 'birth_date': '1996-06-15', 'status': 'regular'}
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0}}
    assert main.get_fee_class(member, config, main.date(2026, 3, 15), 'regular') == 'adult'

def test_fee_class_youth():
    """R-20: Under 18 -> youth"""
    import main
    member = {'member_id': 'M0001', 'birth_date': '2010-06-15', 'status': 'regular'}
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0}}
    assert main.get_fee_class(member, config, main.date(2026, 3, 15), 'regular') == 'youth'

def test_fee_class_student():
    """R-20: Student status -> student"""
    import main
    member = {'member_id': 'M0001', 'birth_date': '1990-06-15', 'status': 'student'}
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0}}
    assert main.get_fee_class(member, config, main.date(2026, 3, 15), 'student') == 'student'

def test_fee_class_pensioner_age():
    """R-20: Age 65+ -> pensioner"""
    import main
    member = {'member_id': 'M0001', 'birth_date': '1955-06-15', 'status': 'regular'}
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0}}
    assert main.get_fee_class(member, config, main.date(2026, 3, 15), 'regular') == 'pensioner'

def test_fee_class_pensioner_status():
    """R-20: pensioner status -> pensioner"""
    import main
    member = {'member_id': 'M0001', 'birth_date': '1980-06-15', 'status': 'pensioner'}
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0}}
    assert main.get_fee_class(member, config, main.date(2026, 3, 15), 'pensioner') == 'pensioner'

def test_fee_class_honorary():
    """R-20: Honorary -> honorary"""
    import main
    member = {'member_id': 'M0001', 'birth_date': '1980-06-15', 'status': 'honorary'}
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0}}
    assert main.get_fee_class(member, config, main.date(2026, 3, 15), 'honorary') == 'honorary'

def test_fee_class_birthday_before():
    """R-20: Before birthday, age is one less. Born March 15 1961.
    On March 14 2026: age = 64 (not yet birthday). After 65 threshold -> adult."""
    import main
    member = {'member_id': 'M0001', 'birth_date': '1961-03-15', 'status': 'regular'}
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0}}
    # Before 65th birthday (March 14) -> age 64 -> adult
    assert main.get_fee_class(member, config, main.date(2026, 3, 14), 'regular') == 'adult'
    # On 65th birthday (March 15) -> age 65 -> pensioner
    assert main.get_fee_class(member, config, main.date(2026, 3, 15), 'regular') == 'pensioner'

def test_fee_class_birthday_after():
    """R-20: After birthday, age is current. Born March 15 1961."""
    import main
    member = {'member_id': 'M0001', 'birth_date': '1961-03-15', 'status': 'regular'}
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 60, 'honorary': 0}}
    assert main.get_fee_class(member, config, main.date(2026, 6, 15), 'regular') == 'pensioner'
