import sys
sys.path.insert(0, '.')
from main import normalize_text, levenshtein
import csv

# Read all members
members = []
with open("acceptance/ds266/input/members.csv") as f:
    reader = csv.DictReader(f)
    members = list(reader)

# For B1038: sender = "Anna Bühler"
sender = "Anna Bühler"
sender_norm = normalize_text(sender)
print(f"Sender normalized: '{sender_norm}'")
print(f"Sender word count: {len(sender_norm.split())}")

# Find all members whose name has Levenshtein <= 2 to sender_norm
matches = []
for m in members:
    fname = normalize_text(m.get('first_name', ''))
    lname = normalize_text(m.get('last_name', ''))
    if fname and lname:
        n1 = f"{fname} {lname}".strip()
        n2 = f"{lname} {fname}".strip()
        for name_str in [n1, n2]:
            name_words = name_str.split()
            if len(name_words) == 0 or len(name_words) > len(sender_norm.split()):
                continue
            # Check if name_str has Levenshtein <= 2 to sender_norm
            dist = levenshtein(name_str, sender_norm)
            if dist <= 2:
                matches.append((m['member_id'], name_str, dist, m.get('family_id', ''), m.get('last_name', '')))
                break

print(f"\nR-43 matches for sender '{sender}':")
for mid, name, dist, fid, ln in matches:
    print(f"  {mid}: name='{name}', dist={dist}, family_id={fid}, last_name={ln}")

# Also check reference
reference = "Familie Bühler Beitrag 2026"
ref_norm = normalize_text(reference)
print(f"\nReference normalized: '{ref_norm}'")
print(f"Reference word count: {len(ref_norm.split())}")

# Find all members whose name has Levenshtein <= 2 to any sequence from ref_norm
matches2 = []
ref_words = ref_norm.split()
for m in members:
    fname = normalize_text(m.get('first_name', ''))
    lname = normalize_text(m.get('last_name', ''))
    if fname and lname:
        n1 = f"{fname} {lname}".strip()
        n2 = f"{lname} {fname}".strip()
        for name_str in [n1, n2]:
            name_words = name_str.split()
            if len(name_words) == 0 or len(name_words) > len(ref_words):
                continue
            # Check all sequences of same length
            for i in range(len(ref_words) - len(name_words) + 1):
                seq = ' '.join(ref_words[i:i+len(name_words)])
                dist = levenshtein(name_str, seq)
                if dist <= 2:
                    matches2.append((m['member_id'], name_str, dist, seq, m.get('family_id', ''), m.get('last_name', '')))
                    break
            else:
                continue
            break

print(f"\nR-43 matches for reference '{reference}':")
for mid, name, dist, seq, fid, ln in matches2:
    print(f"  {mid}: name='{name}', dist={dist}, seq='{seq}', family_id={fid}, last_name={ln}")
