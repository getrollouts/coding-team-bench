import re, unicodedata

def normalize_text(text):
    if not text: return ''
    s = text.lower()
    s = s.replace('\u00e4', 'ae').replace('\u00f6', 'oe').replace('\u00fc', 'ue').replace('\u00df', 'ss')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-z]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def levenshtein(s1, s2):
    if len(s1) < len(s2): return levenshtein(s2, s1)
    if len(s2) == 0: return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            curr_row.append(min(prev_row[j + 1] + 1, curr_row[j] + 1, prev_row[j] + (c1 != c2)))
        prev_row = curr_row
    return prev_row[-1]

# Check B1063: Marco Bachmann / 'Beitrag Marco Bacomann'
norm_bachmann = normalize_text('Marco Bachmann')
norm_bacomann = normalize_text('Marco Bacomann')
print(f'lev(marco bachmann, marco bacomann) = {levenshtein(norm_bachmann, norm_bacomann)}')

# Check M9850
import csv
with open('acceptance/ds22/input/members.csv') as f:
    members = list(csv.DictReader(f))
for m in members:
    if m['member_id'] == 'M9850':
        print(f'M9850: {m["first_name"]} {m["last_name"]}')
        break

# Check if B1063 'Beitrag Marco Bacomann' matches M9850
ref = normalize_text('Beitrag Marco Bacomann')
words = ref.split()
print(f'Words in ref: {words}')

for m in members:
    fn = m.get('first_name', '').strip()
    ln = m.get('last_name', '').strip()
    if not fn or not ln: continue
    norm_full = normalize_text(f'{fn} {ln}')
    norm_rev = normalize_text(f'{ln} {fn}')
    for i in range(len(words) - 1):
        seq = f'{words[i]} {words[i+1]}'
        d1 = levenshtein(norm_full, seq)
        d2 = levenshtein(norm_rev, seq)
        best = min(d1, d2)
        if best <= 2:
            print(f'  Match: {m["member_id"]} ({norm_full}/{norm_rev}) with seq {seq}: dist={best}')
