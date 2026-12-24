import csv, json
from datetime import date, datetime
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

def round2(value):
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

def member_age_on(birth_date_str, on_date):
    bd = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
    if isinstance(on_date, str):
        od = datetime.strptime(on_date, '%Y-%m-%d').date()
    else:
        od = on_date
    age = od.year - bd.year
    if (od.month, od.day) < (bd.month, bd.day):
        age -= 1
    return age

def get_fee_class(status, birth_date, on_date):
    if status == 'honorary':
        return 'honorary'
    age = member_age_on(birth_date, on_date)
    if age < 18:
        return 'youth'
    if status == 'student':
        return 'student'
    if status == 'pensioner' or age >= 65:
        return 'pensioner'
    return 'adult'

with open('acceptance/ds77/input/config.json') as f:
    config = json.load(f)

year = config['year']
today_str = config['today']
today = datetime.strptime(today_str, '%Y-%m-%d').date()
family_cap = config['family_cap']
fees_config = config['fees']

# Read members
members = []
with open('acceptance/ds77/input/members.csv') as f:
    for row in csv.DictReader(f):
        members.append(row)

# Apply changes
changes = []
with open('acceptance/ds77/input/member_changes.csv') as f:
    for row in csv.DictReader(f):
        changes.append(row)

def sort_key(c):
    d = c.get('date', '')
    cid = c.get('change_id', '')
    try:
        cid_num = int(cid)
    except:
        cid_num = cid
    return (d, cid_num if isinstance(cid_num, int) else (0, cid))

changes.sort(key=sort_key)

member_map = {m['member_id']: dict(m) for m in members}

for change in changes:
    cid = change['change_id']
    cdate = change['date']
    mid = change['member_id']
    field = change['field']
    new_val = change.get('new_value', '')
    if cdate <= today_str and mid in member_map:
        old_val = member_map[mid].get(field, '')
        member_map[mid][field] = new_val

# Check F004 family
print('F004 family members:')
for mid, m in sorted(member_map.items()):
    if m.get('family_id') == 'F004':
        status = m['status']
        birth = m['birth_date']
        joined = m['joined']
        left = m['left']
        print(f"  {mid}: status={status}, birth={birth}, joined={joined}, left={left}")

# Compute fees for F004
h1_start = date(year, 1, 1)
h1_end = date(year, 6, 30)
h2_start = date(year, 7, 1)
h2_end = date(year, 12, 31)

print('\nF004 fee calculation:')
total = 0.0
for mid, m in sorted(member_map.items()):
    if m.get('family_id') != 'F004':
        continue
    status = m['status']
    birth = m['birth_date']
    joined = m['joined']
    left = m['left']
    
    joined_date = datetime.strptime(joined, '%Y-%m-%d').date() if joined else None
    left_date = datetime.strptime(left, '%Y-%m-%d').date() if left else None
    effective_left = left_date if left_date else today
    
    h1_owed = joined_date and effective_left and joined_date <= h1_end and effective_left >= h1_start
    h2_owed = joined_date and effective_left and joined_date <= h2_end and effective_left >= h2_start
    
    fee_h1 = 0.0
    fee_h2 = 0.0
    class_h1 = ''
    class_h2 = ''
    
    if h1_owed:
        first_h1 = max(h1_start, joined_date) if joined_date else h1_start
        class_h1 = get_fee_class(status, birth, first_h1)
        fee_h1 = round2(fees_config[class_h1] / 2)
    
    if h2_owed:
        first_h2 = max(h2_start, joined_date) if joined_date else h2_start
        class_h2 = get_fee_class(status, birth, first_h2)
        fee_h2 = round2(fees_config[class_h2] / 2)
    
    fee_total = fee_h1 + fee_h2
    total += fee_total
    print(f"  {mid}: class_h1={class_h1} fee_h1={fee_h1}, class_h2={class_h2} fee_h2={fee_h2}, total={fee_total}")

print(f'\nTotal before cap: {total}')
print(f'Family cap: {family_cap}')
print(f'Excess: {round2(total - family_cap)}')

# Sort by youngest
print('\nSort order (youngest first):')
family_members = []
for mid, m in sorted(member_map.items()):
    if m.get('family_id') == 'F004':
        family_members.append((mid, m['birth_date']))

def sort_key2(fr):
    bd = fr['birth_date']
    if bd:
        try:
            return (-datetime.strptime(bd, '%Y-%m-%d').date(), fr['member_id'])
        except:
            return (date.max, fr['member_id'])
    return (date.max, fr['member_id'])

family_members.sort(key=lambda x: sort_key2({'birth_date': x[1], 'member_id': x[0]}))
for mid, bd in family_members:
    print(f"  {mid} (birth={bd})")

# Now check the expected output
print('\nExpected F004 fees:')
with open('acceptance/ds77/expected/fees.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] in ['M0917', 'M0924', 'M1020', 'M1178']:
            print(f"  {row['member_id']}: class_h1={row['class_h1']} fee_h1={row['fee_h1']} class_h2={row['class_h2']} fee_h2={row['fee_h2']} discount={row['discount']} family_reduction={row['family_reduction']} fee={row['fee']}")
