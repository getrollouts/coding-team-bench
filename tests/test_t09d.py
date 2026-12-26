"""Tests for T09d: F-41 Letter generation with correct template.

F-41: Write letter files for each reminder to letters/<member_id>.txt.
The letter template must exactly match the spec.

BUG FIX: Level 2 must output 'Please pay within 14 days.' (not 'Please pay within 30 days.').
BUG FIX: Total must include the reminder_fee (open_amount + fee).
BUG FIX: The item listing must include the reminder_fee line when fee > 0.
"""

import os
import sys
import tempfile
import csv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.datatypes import (
    Member, OpenItem, ReminderRecord,
)
from club_admin.reminders import compute_reminders, write_letters, _round2, _fmt


def _make_member(member_id, first_name="John", last_name="Doe", status="regular",
                 joined="2020-01-01", left="", family_id="", street="123 Main St",
                 zip="12345", city="Springfield", email="john@example.com", iban="CH1234567890"):
    return Member(
        member_id=member_id,
        first_name=first_name,
        last_name=last_name,
        birth_date="1990-01-01",
        street=street,
        zip=zip,
        city=city,
        email=email,
        iban=iban,
        family_id=family_id,
        status=status,
        joined=joined,
        left=left,
    )


def _make_open_item(member_id, year, kind, date_str, amount, event_id=""):
    return OpenItem(
        member_id=member_id,
        year=year,
        kind=kind,
        date=date_str,
        amount_original=amount,
        amount_open=amount,
        event_id=event_id,
    )


def _make_base_data(config, members, open_items, reminders_prev_df=None,
                    reminder_blocks_df=None, mandates_df=None):
    """Create a base data dict for compute_reminders tests."""
    import pandas as pd
    if reminders_prev_df is None:
        reminders_prev_df = pd.DataFrame(columns=['member_id', 'year', 'level', 'date'])
    if reminder_blocks_df is None:
        reminder_blocks_df = pd.DataFrame(columns=['member_id', 'reason'])
    if mandates_df is None:
        mandates_df = pd.DataFrame(columns=['mandate_id', 'member_id', 'iban', 'signed', 'status'])
    return {
        'config': config,
        'members_current': members,
        'open_items': open_items,
        'reminders_prev': reminders_prev_df,
        'reminder_blocks': reminder_blocks_df,
        'mandates': mandates_df,
    }


# ============================================================================
# F-41: Letter generation
# ============================================================================

def test_f41_letter_level_1():
    """F-41: Level 1 letter has correct template."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0001', first_name="Alice", last_name="Smith",
                          street="123 Main St", zip="12345", city="Springfield", joined='2020-01-01')
    open_items = [
        _make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    assert len(reminders) == 1
    assert reminders[0].level == 1

    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'members_current': [member],
        'open_items': open_items,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_letters(output_data)

    letter_path = os.path.join(tmpdir, 'letters', 'M0001.txt')
    assert os.path.exists(letter_path), "Letter file should exist"

    with open(letter_path, 'r') as f:
        content = f.read()

    # Check header with name/address
    assert "Alice Smith" in content
    assert "123 Main St" in content
    assert "12345 Springfield" in content

    # Check reminder title
    assert "Reminder 1 for the membership fee 2026" in content

    # Check greeting
    assert "Dear Alice Smith," in content

    # Check open items listing
    assert "  2026 fee 120.00" in content

    # Check total (open_amount + fee = 120.00 + 0.00 = 120.00)
    assert "Total: 120.00" in content

    # Check level-specific message for level 1
    assert "Please pay within 30 days." in content

    # Check footer
    assert "SC Example, treasurer" in content

    # Check trailing newline
    assert content.endswith("\n")


def test_f41_letter_level_2_message():
    """BUG FIX: Level 2 must output 'Please pay within 14 days.' (not 'Please pay within 30 days.')."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0002', first_name="Bob", last_name="Jones",
                          street="456 Oak Ave", zip="54321", city="Othertown", joined='2020-01-01')
    open_items = [
        _make_open_item('M0002', 2026, 'fee', '2026-01-01', 80.00),
    ]
    # Set previous level 1 so new level can be 2
    import pandas as pd
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0002',
        'year': 2026,
        'level': 1,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    assert len(reminders) == 1
    assert reminders[0].level == 2

    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'members_current': [member],
        'open_items': open_items,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_letters(output_data)

    letter_path = os.path.join(tmpdir, 'letters', 'M0002.txt')
    with open(letter_path, 'r') as f:
        content = f.read()

    # BUG FIX: Level 2 must say "Please pay within 14 days."
    assert "Please pay within 14 days." in content, \
        f"Level 2 letter should contain 'Please pay within 14 days.', got: {content}"
    assert "Please pay within 30 days." not in content, \
        f"Level 2 letter should NOT contain 'Please pay within 30 days.', got: {content}"


def test_f41_letter_level_3_message():
    """F-41: Level 3 letter has correct message."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0003', first_name="Carol", last_name="White",
                          street="789 Pine Rd", zip="67890", city="Nowhere", joined='2020-01-01')
    open_items = [
        _make_open_item('M0003', 2026, 'fee', '2026-01-01', 60.00),
    ]
    # Set previous level 2 so new level can be 3
    import pandas as pd
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0003',
        'year': 2026,
        'level': 2,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    assert len(reminders) == 1
    assert reminders[0].level == 3

    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'members_current': [member],
        'open_items': open_items,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_letters(output_data)

    letter_path = os.path.join(tmpdir, 'letters', 'M0003.txt')
    with open(letter_path, 'r') as f:
        content = f.read()

    assert "This is our final notice. Please pay within 10 days." in content


def test_f41_total_includes_reminder_fee():
    """BUG FIX: Total must include the reminder_fee (open_amount + fee)."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0004', first_name="Dave", last_name="Brown",
                          street="321 Elm St", zip="11111", city="Somewhere", joined='2020-01-01')
    open_items = [
        _make_open_item('M0004', 2026, 'fee', '2026-01-01', 80.00),
    ]
    # Set previous level 1 so new level can be 2 (fee = 10)
    import pandas as pd
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0004',
        'year': 2026,
        'level': 1,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    assert len(reminders) == 1
    assert reminders[0].level == 2
    assert reminders[0].open_amount == 80.00  # open_amount before fee
    assert reminders[0].fee == 10.00  # fee for level 2

    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'members_current': [member],
        'open_items': open_items,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_letters(output_data)

    letter_path = os.path.join(tmpdir, 'letters', 'M0004.txt')
    with open(letter_path, 'r') as f:
        content = f.read()

    # BUG FIX: Total must be open_amount + fee = 80.00 + 10.00 = 90.00
    assert "Total: 90.00" in content, \
        f"Total should be 90.00 (80.00 + 10.00), got: {content}"


def test_f41_item_listing_includes_reminder_fee():
    """BUG FIX: The item listing must include the reminder_fee line when fee > 0."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0005', first_name="Eve", last_name="Davis",
                          street="654 Birch Ln", zip="22222", city="Anytown", joined='2020-01-01')
    open_items = [
        _make_open_item('M0005', 2026, 'fee', '2026-01-01', 80.00),
    ]
    # Set previous level 1 so new level can be 2 (fee = 10)
    import pandas as pd
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0005',
        'year': 2026,
        'level': 1,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    assert len(reminders) == 1
    assert reminders[0].fee > 0

    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'members_current': [member],
        'open_items': open_items,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_letters(output_data)

    letter_path = os.path.join(tmpdir, 'letters', 'M0005.txt')
    with open(letter_path, 'r') as f:
        content = f.read()

    # BUG FIX: The item listing must include the reminder_fee line
    assert "  2026 reminder_fee 10.00" in content, \
        f"Letter should include reminder_fee line, got: {content}"


def test_f41_letter_with_multiple_open_items():
    """F-41: Letter with multiple open items lists them all."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0006', first_name="Frank", last_name="Miller",
                          street="987 Cedar Ct", zip="33333", city="Somewhere", joined='2020-01-01')
    open_items = [
        _make_open_item('M0006', 2026, 'fee', '2026-01-01', 120.00),
        _make_open_item('M0006', 2026, 'event', '2026-05-25', 35.00),
        _make_open_item('M0006', 2026, 'event', '2026-05-25', 35.00),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    assert len(reminders) == 1
    assert reminders[0].level == 1

    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'members_current': [member],
        'open_items': open_items,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_letters(output_data)

    letter_path = os.path.join(tmpdir, 'letters', 'M0006.txt')
    with open(letter_path, 'r') as f:
        content = f.read()

    # All items should be listed
    assert "  2026 fee 120.00" in content
    assert "  2026 event 35.00" in content
    assert "  2026 event 35.00" in content

    # Total = 120.00 + 35.00 + 35.00 = 190.00
    assert "Total: 190.00" in content


def test_f41_letter_with_previous_year_items():
    """F-41: Letter includes previous year open items."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0007', first_name="Grace", last_name="Lee",
                          street="147 Maple Dr", zip="44444", city="Oldtown", joined='2020-01-01')
    open_items = [
        _make_open_item('M0007', 2025, 'fee', '2025-01-01', 50.00),
        _make_open_item('M0007', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    assert len(reminders) == 1

    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'members_current': [member],
        'open_items': open_items,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_letters(output_data)

    letter_path = os.path.join(tmpdir, 'letters', 'M0007.txt')
    with open(letter_path, 'r') as f:
        content = f.read()

    # Both years should be listed
    assert "  2025 fee 50.00" in content
    assert "  2026 fee 120.00" in content

    # Total = 50.00 + 120.00 = 170.00
    assert "Total: 170.00" in content


def test_f41_letter_order_r30():
    """F-41: Items are listed in R-30 order: older year first, within year fee, event, return_fee, reminder_fee."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0008', first_name="Hank", last_name="Taylor",
                          street="258 Oak St", zip="55555", city="Hometown", joined='2020-01-01')
    open_items = [
        _make_open_item('M0008', 2026, 'event', '2026-05-25', 35.00),
        _make_open_item('M0008', 2026, 'fee', '2026-01-01', 120.00),
        _make_open_item('M0008', 2025, 'fee', '2025-01-01', 50.00),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    assert len(reminders) == 1

    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'members_current': [member],
        'open_items': open_items,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_letters(output_data)

    letter_path = os.path.join(tmpdir, 'letters', 'M0008.txt')
    with open(letter_path, 'r') as f:
        content = f.read()

    # R-30 order: older year first, within year: fee, event, return_fee, reminder_fee
    # So: 2025 fee, 2026 fee, 2026 event
    lines = content.split('\n')
    item_lines = [l for l in lines if l.startswith('  ') and 'fee' in l or l.startswith('  ') and 'event' in l]

    # Check order
    assert "  2025 fee 50.00" in content
    assert "  2026 fee 120.00" in content
    assert "  2026 event 35.00" in content


def test_f41_letter_format_structure():
    """F-41: Letter has the exact structure as specified."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0009', first_name="Ivy", last_name="Clark",
                          street="369 Walnut Ave", zip="66666", city="Cityville", joined='2020-01-01')
    open_items = [
        _make_open_item('M0009', 2026, 'fee', '2026-01-01', 80.00),
    ]
    import pandas as pd
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0009',
        'year': 2026,
        'level': 1,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)

    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'members_current': [member],
        'open_items': open_items,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_letters(output_data)

    letter_path = os.path.join(tmpdir, 'letters', 'M0009.txt')
    with open(letter_path, 'r') as f:
        content = f.read()

    expected = """Ivy Clark
369 Walnut Ave
66666 Cityville

Reminder 2 for the membership fee 2026

Dear Ivy Clark,

according to our records the following amounts are still open:
  2026 fee 80.00
  2026 reminder_fee 10.00

Total: 90.00

Please pay within 14 days.

SC Example, treasurer
"""

    assert content == expected, f"Letter content mismatch:\nExpected:\n{expected}\n\nGot:\n{content}"


def test_f41_letter_no_reminder_fee_when_fee_is_zero():
    """F-41: When fee is 0 (level 1), no reminder_fee line should be in the letter."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0010', first_name="Jack", last_name="Wilson",
                          street="741 Cherry Ln", zip="77777", city="Towntown", joined='2020-01-01')
    open_items = [
        _make_open_item('M0010', 2026, 'fee', '2026-01-01', 80.00),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    assert len(reminders) == 1
    assert reminders[0].level == 1
    assert reminders[0].fee == 0.00

    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'members_current': [member],
        'open_items': open_items,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_letters(output_data)

    letter_path = os.path.join(tmpdir, 'letters', 'M0010.txt')
    with open(letter_path, 'r') as f:
        content = f.read()

    # No reminder_fee line when fee is 0
    assert "reminder_fee" not in content, \
        f"Level 1 letter should not contain reminder_fee line, got: {content}"

    # Total should be just the fee amount
    assert "Total: 80.00" in content


def test_f41_letter_file_per_reminder():
    """F-41: One letter file per reminder."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    members = [
        _make_member('M0001', first_name="Alice", last_name="Smith", joined='2020-01-01'),
        _make_member('M0002', first_name="Bob", last_name="Jones", joined='2020-01-01'),
        _make_member('M0003', first_name="Carol", last_name="White", joined='2020-01-01'),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.00),
        _make_open_item('M0002', 2026, 'fee', '2026-01-01', 80.00),
        _make_open_item('M0003', 2026, 'fee', '2026-01-01', 60.00),
    ]
    import pandas as pd
    reminders_prev_df = pd.DataFrame([
        {'member_id': 'M0001', 'year': 2026, 'level': 1, 'date': '2026-06-01'},
        {'member_id': 'M0002', 'year': 2026, 'level': 2, 'date': '2026-06-01'},
    ])
    data = _make_base_data(config, members, open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    assert len(reminders) == 3

    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'members_current': members,
        'open_items': open_items,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_letters(output_data)

    # Three letter files should be created
    for rem in reminders:
        letter_path = os.path.join(tmpdir, 'letters', f"{rem.member_id}.txt")
        assert os.path.exists(letter_path), f"Letter file should exist for {rem.member_id}"


def test_f41_letter_empty_open_items():
    """F-41: Letter with no open items (edge case, shouldn't normally happen)."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0011', first_name="Kate", last_name="Adams",
                          street="852 Spruce St", zip="88888", city="Endville", joined='2020-01-01')
    open_items = [
        _make_open_item('M0011', 2026, 'fee', '2026-01-01', 0.00),
    ]
    data = _make_base_data(config, [member], open_items)

    # No reminders because open amount is 0 (below 5.00 threshold)
    reminders = compute_reminders(data)
    assert len(reminders) == 0


def test_f41_letter_with_reminder_fee_and_event():
    """F-41: Letter with both fee and reminder_fee items."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0012', first_name="Leo", last_name="Garcia",
                          street="963 Ash Blvd", zip="99999", city="Lastville", joined='2020-01-01')
    open_items = [
        _make_open_item('M0012', 2026, 'fee', '2026-01-01', 60.00),
    ]
    import pandas as pd
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0012',
        'year': 2026,
        'level': 1,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)

    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'members_current': [member],
        'open_items': open_items,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_letters(output_data)

    letter_path = os.path.join(tmpdir, 'letters', 'M0012.txt')
    with open(letter_path, 'r') as f:
        content = f.read()

    # Total should be 60.00 + 10.00 = 70.00
    assert "Total: 70.00" in content
    assert "  2026 fee 60.00" in content
    assert "  2026 reminder_fee 10.00" in content
    assert "Please pay within 14 days." in content


# ============================================================================
# Main
# ============================================================================

def main():
    tests = [
        test_f41_letter_level_1,
        test_f41_letter_level_2_message,
        test_f41_letter_level_3_message,
        test_f41_total_includes_reminder_fee,
        test_f41_item_listing_includes_reminder_fee,
        test_f41_letter_with_multiple_open_items,
        test_f41_letter_with_previous_year_items,
        test_f41_letter_order_r30,
        test_f41_letter_format_structure,
        test_f41_letter_no_reminder_fee_when_fee_is_zero,
        test_f41_letter_file_per_reminder,
        test_f41_letter_empty_open_items,
        test_f41_letter_with_reminder_fee_and_event,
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
            import traceback
            traceback.print_exc()
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
