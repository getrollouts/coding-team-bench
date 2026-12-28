import sys
sys.path.insert(0, '/work/repo')

from src.data_types import Member, MemberChange
from src.members import apply_changes

def make_member(member_id='M0001', first_name='Alice', last_name='Smith',
                birth_date='1980-01-01', street='Street 1', zip='1000',
                city='City', email='alice@example.ch', iban='CH123',
                family_id='F001', status='regular', joined='2020-01-01', left=''):
    return Member(
        member_id=member_id, first_name=first_name, last_name=last_name,
        birth_date=birth_date, street=street, zip=zip, city=city,
        email=email, iban=iban, family_id=family_id, status=status,
        joined=joined, left=left
    )

def make_change(change_id='1', date='2026-01-01', member_id='M0001',
                field='status', new_value='student'):
    return MemberChange(
        change_id=change_id, date=date, member_id=member_id,
        field=field, new_value=new_value
    )

members = [make_member(member_id='M0001')]
changes = [
    make_change(change_id='2', member_id='M9999', field='status', new_value='x'),
    make_change(change_id='1', member_id='M9999', field='status', new_value='x'),
]

# Check sort keys
for c in changes:
    print(f'change_id={c.change_id}, date={c.date}, date.isdigit()={c.date.isdigit()}, change_id.isdigit()={c.change_id.isdigit()}')

# Test the sort key
def change_sort_key(c):
    if c.change_id.isdigit():
        return (c.date, int(c.change_id))
    return (c.date, c.change_id)

sorted_changes = sorted(changes, key=change_sort_key)
print('Sorted order:', [c.change_id for c in sorted_changes])

# Now run apply_changes
updated_members, rejected, audit_lines = apply_changes(members, changes, '2026-12-15')
print('Rejected order:', [r.change_id for r in rejected])
