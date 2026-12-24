import re, unicodedata
from collections import defaultdict

def normalize_text(text):
    if not text: return ''
    s = text.lower()
    s = s.replace('\u00e4', 'ae').replace('\u00f6', 'oe').replace('\u00fc', 'ue').replace('\u00df', 'ss')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-z]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

import csv
with open('acceptance/ds11/input/members.csv') as f:
    members = list(csv.DictReader(f))

family_by_last_name = defaultdict(set)
family_members = defaultdict(list)
for m in members:
    fid = m.get('family_id', '').strip()
    ln = m.get('last_name', '').strip()
    if fid and ln:
        family_by_last_name[normalize_text(ln)].add(fid)
        family_members[fid].append(m['member_id'])

print('Families with norm last name schmid:', family_by_last_name.get('schmid', set()))
print('Members in F009:', family_members.get('F009', []))

print('Families with norm last name roth:', family_by_last_name.get('roth', set()))
print('Families with norm last name graf:', family_by_last_name.get('graf', set()))
print('Families with norm last name mueller:', family_by_last_name.get('mueller', set()))

# Check bank line B1023
norm_ref = normalize_text('Familie Schmid Beitrag 2026')
print('Norm ref:', norm_ref)
idx = norm_ref.find('familie')
rest = norm_ref[idx + len('familie'):]
print('After familie:', repr(rest))
space_idx = rest.find(' ')
after_kw = rest[:space_idx]
print('After keyword:', after_kw)
print('Families:', family_by_last_name.get(after_kw, set()))

# Check B1063
norm_ref2 = normalize_text('Familie Graf Beitrag 2026')
print('\\nNorm ref2:', norm_ref2)
idx2 = norm_ref2.find('familie')
rest2 = norm_ref2[idx2 + len('familie'):]
print('After familie:', repr(rest2))
space_idx2 = rest2.find(' ')
after_kw2 = rest2[:space_idx2]
print('After keyword:', after_kw2)
print('Families:', family_by_last_name.get(after_kw2, set()))

# Check B1001
norm_ref3 = normalize_text('Familie Mueller Beitrag 2026')
print('\nNorm ref3:', norm_ref3)
idx3 = norm_ref3.find('familie')
rest3 = norm_ref3[idx3 + len('familie'):]
print('After familie:', repr(rest3))
space_idx3 = rest3.find(' ')
after_kw3 = rest3[:space_idx3]
print('After keyword:', after_kw3)
print('Families:', family_by_last_name.get(after_kw3, set()))

# Check B1060
norm_ref4 = normalize_text('Familie Roth Beitrag 2026')
print('\nNorm ref4:', norm_ref4)
idx4 = norm_ref4.find('familie')
rest4 = norm_ref4[idx4 + len('familie'):]
print('After familie:', repr(rest4))
space_idx4 = rest4.find(' ')
after_kw4 = rest4[:space_idx4]
print('After keyword:', after_kw4)
print('Families:', family_by_last_name.get(after_kw4, set()))

# Print all family last names
print('\nAll norm last names with families:')
for k, v in sorted(family_by_last_name.items()):
    print(f'  {k}: {v}')
