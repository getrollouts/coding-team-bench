import csv, json
from datetime import date, datetime
from collections import defaultdict
import unicodedata
import re

def normalize_text(text):
    if not text:
        return ''
    t = text.lower()
    t = t.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss')
    t = unicodedata.normalize('NFD', t)
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    t = re.sub(r'[^a-z]', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t

def levenshtein(s1, s2):
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            curr_row.append(min(prev_row[j + 1] + 1, curr_row[j] + 1, prev_row[j] + (c1 != c2)))
        prev_row = curr_row
    return prev_row[-1]

# Check ds77
with open('acceptance/ds77/input/config.json') as f:
    config = json.load(f)

today_str = config['today']

# Read members
members = []
with open('acceptance/ds77/input/members.csv') as f:
    for row in csv.DictReader(f):
        members.append(row)

# Apply changes
all_changes = []
with open('acceptance/ds77/input/member_changes.csv') as f:
    for row in csv.DictReader(f):
        all_changes.append(row)

def change_sort_key(c):
    d = c.get('date', '')
    cid = c.get('change_id', '')
    try:
        cid_num = int(cid)
    except (ValueError, TypeError):
        cid_num = cid
    return (d, cid_num if isinstance(cid_num, int) else (0, cid))

all_changes.sort(key=change_sort_key)

member_map = {m['member_id']: dict(m) for m in members}

valid_fields = set(members[0].keys())
valid_fields.discard('member_id')

for change in all_changes:
    mid = change['member_id']
    field = change['field']
    new_value = change.get('new_value', '')
    if change['date'] <= today_str and mid in member_map and field in valid_fields:
        member_map[mid][field] = new_value

# Check M7557 and M7695
print("M7557:", member_map['M7557'])
print("M7695:", member_map['M7695'])
print()

email1 = member_map['M7557'].get('email', '')
email2 = member_map['M7695'].get('email', '')
print(f"M7557 email: '{email1}'")
print(f"M7695 email: '{email2}'")
norm1 = normalize_text(email1)
norm2 = normalize_text(email2)
print(f"M7557 norm_email: '{norm1}'")
print(f"M7695 norm_email: '{norm2}'")
print(f"Match: {norm1 == norm2}")

# Check M8703 and M9028
print()
print("M8703:", member_map['M8703'])
print("M9028:", member_map['M9028'])
print()

email1 = member_map['M8703'].get('email', '')
email2 = member_map['M9028'].get('email', '')
print(f"M8703 email: '{email1}'")
print(f"M9028 email: '{email2}'")
norm1 = normalize_text(email1)
norm2 = normalize_text(email2)
print(f"M8703 norm_email: '{norm1}'")
print(f"M9028 norm_email: '{norm2}'")
print(f"Match: {norm1 == norm2}")

# Check expected
print()
print("Expected duplicates for ds77:")
with open('acceptance/ds77/expected/duplicates.csv') as f:
    for row in csv.DictReader(f):
        print(f"  {row}")
