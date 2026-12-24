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

norm_ref = normalize_text('Familie Schmid Beitrag 2026')
print('norm_ref:', repr(norm_ref))

# Find 'familie' keyword
for kw in ['familie', 'family', 'fam']:
    idx = norm_ref.find(kw)
    if idx < 0: continue
    print(f'Found {kw} at index {idx}')
    after = norm_ref[idx + len(kw):]
    print(f'  After keyword: {repr(after)}')
    # The next word is after the space
    words = after.strip().split()
    if words:
        print(f'  Next word: {repr(words[0])}')
    break
