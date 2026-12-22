"""Referenzloesung (privat): prueft, dass die versteckten Datensaetze aus dem Brief eindeutig loesbar sind."""
import csv, sys, re, unicodedata, difflib, datetime as dt
from collections import defaultdict

members_f, bank_f, outdir = sys.argv[1:4]
YEAR = 2026
ms = list(csv.DictReader(open(members_f, encoding="utf-8")))


def norm(s):
    s = s.lower().replace("ü", "ue").replace("ä", "ae").replace("ö", "oe")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9 ]", " ", s).split()


def fee(m):
    if m["status"] == "honorary":
        return 0.0
    b = dt.date.fromisoformat(m["birth_date"])
    age = YEAR - b.year - ((1, 1) < (b.month, b.day))
    f = 60.0 if age < 18 else (80.0 if m["status"] in ("student", "pensioner") else 120.0)
    if dt.date.fromisoformat(m["joined"]) > dt.date(YEAR, 6, 30):
        f /= 2
    return f


byid = {m["member_id"]: m for m in ms}
fams = defaultdict(list)
for m in ms:
    if m["family_id"]:
        fams[m["family_id"]].append(m)
famlast = {norm(v[0]["name"])[-1]: k for k, v in fams.items()}
paid_m, paid_f = defaultdict(float), defaultdict(float)


def best_member(sender):
    toks = norm(sender)
    best, sc = None, 0.0
    for m in ms:
        n = norm(m["name"]); first, last = n[0], n[-1]
        for cand in (f"{first} {last}", f"{last} {first}", f"{first[0]} {last}"):
            r = difflib.SequenceMatcher(None, " ".join(toks), cand).ratio()
            if r > sc:
                best, sc = m, r
    return best if sc >= 0.8 else None


for p in csv.DictReader(open(bank_f, encoding="utf-8")):
    amt = float(p["amount"]); ref = p["reference"]; rt = norm(ref)
    mid = re.search(r"\bM\d{3}\b", ref)
    if mid and mid.group(0) in byid:
        m = byid[mid.group(0)]
        (paid_f.__setitem__(m["family_id"], paid_f[m["family_id"]] + amt) if m["family_id"] else paid_m.__setitem__(m["member_id"], paid_m[m["member_id"]] + amt))
        continue
    if any(t in ("familie", "fam") for t in rt):
        for t in rt:
            if t in famlast:
                paid_f[famlast[t]] += amt; break
        else:
            pass
        continue
    m = best_member(p["sender"])
    if m is None:
        continue  # nicht zuordenbar
    if m["family_id"]:
        paid_f[m["family_id"]] += amt
    else:
        paid_m[m["member_id"]] += amt

owed = {}
for m in ms:
    if not m["family_id"]:
        o = fee(m) - paid_m[m["member_id"]]
        if o > 0.004:
            owed[m["member_id"]] = o
for fid, fm in fams.items():
    fees = {m["member_id"]: fee(m) for m in fm}
    total = min(sum(fees.values()), 260.0)
    rest = total - paid_f[fid]
    if rest > 0.004:
        scale = rest / sum(fees.values()) if sum(fees.values()) else 0
        for k, v in fees.items():
            if v * scale > 0.004:
                owed[k] = round(v * scale, 2)
with open(f"{outdir}/owed.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["member_id", "amount"])
    for k in sorted(owed):
        w.writerow([k, "%.2f" % owed[k]])
