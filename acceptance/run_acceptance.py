"""The board's acceptance check. Do not change this folder.
Usage (from the repository root): python acceptance/run_acceptance.py [--scope M|L]
For every data set acceptance/<set>/: runs `bash run.sh acceptance/<set>/input <tmp_out>` and compares every output with
acceptance/<set>/expected. Prints the differences and as last line: ACCEPTANCE exact=<sets fully correct> of=<sets> mean=<x>"""
import csv, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
F_M = ["members_current.csv", "duplicates.csv", "rejected_changes.csv", "audit.csv", "fees.csv", "allocations.csv",
       "unmatched.csv", "credits.csv", "owed.csv", "open_items.csv", "reminders.csv", "letters"]
F_S = ["members_current.csv", "duplicates.csv", "rejected_changes.csv", "audit.csv", "fees.csv"]
F_L = F_M + ["journal.csv", "trial_balance.csv", "closing.json", "pain008.xml", "collections.csv", "event_participants.csv",
             "events_summary.csv", "report.json", "privacy_log.csv", "privacy"]
MAXSHOW = 8


def read(p):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except Exception:
        return None


def cmp_csv(e, g, name, notes):
    if e is None:
        return 1.0 if not g or len(g.strip().splitlines()) <= 1 else 0.0
    if g is None:
        notes.append(f"  {name}: missing"); return 0.0
    er, gr = list(csv.reader(e.splitlines())), list(csv.reader(g.splitlines()))
    if not gr or gr[0] != er[0]:
        notes.append(f"  {name}: header expected {er[0]}, got {gr[0] if gr else '(empty)'}"); return 0.0
    eb, gb = [tuple(x) for x in er[1:]], [tuple(x) for x in gr[1:]]
    if eb == gb:
        return 1.0
    rest = list(gb); missing = []
    for r in eb:
        if r in rest: rest.remove(r)
        else: missing.append(r)
    hit = len(eb) - len(missing)
    notes.append(f"  {name}: {hit} of {len(eb)} expected rows found, {len(rest)} unexpected rows" + ("" if missing or rest else ", order differs"))
    for r in missing[:MAXSHOW]:
        notes.append(f"    missing:    {','.join(r)}")
    for r in rest[:MAXSHOW]:
        notes.append(f"    unexpected: {','.join(r)}")
    return hit / max(len(eb), len(gb), 1) * (1.0 if eb == gb else 0.9)


def cmp_json_text(e, g, name, notes):
    if e is None:
        return 1.0
    try:
        go = json.loads(g)
    except Exception:
        notes.append(f"  {name}: missing or not valid JSON"); return 0.0
    eo = json.loads(e)
    if eo == go or norm(eo) == norm(go):
        return 1.0
    notes.append(f"  {name}: expected {json.dumps(eo)[:600]}\n    got      {json.dumps(go)[:600]}")
    return 0.0


def norm(o):
    if isinstance(o, dict):
        return {k: norm(v) for k, v in o.items()}
    if isinstance(o, list):
        return [norm(v) for v in o]
    if isinstance(o, float) or isinstance(o, int) and not isinstance(o, bool):
        return round(float(o), 2)
    return o


def cmp_dir(e_dir, g_dir, name, notes, as_json):
    ef = sorted(os.listdir(e_dir)) if os.path.isdir(e_dir) else []
    gf = sorted(os.listdir(g_dir)) if os.path.isdir(g_dir) else []
    if not ef and not gf:
        return 1.0
    ok = 0
    for f in ef:
        e, g = read(os.path.join(e_dir, f)), read(os.path.join(g_dir, f))
        same = g is not None and ((norm(json.loads(e)) == norm(json.loads(g)) if as_json and safe(g) else False) if as_json else e == g)
        if same:
            ok += 1
        elif len(notes) < 400:
            notes.append(f"  {name}/{f}: " + ("missing" if g is None else "differs"))
            if g is not None and not as_json:
                el, gl = e.splitlines(), g.splitlines()
                for i in range(max(len(el), len(gl))):
                    a = el[i] if i < len(el) else "(none)"; b = gl[i] if i < len(gl) else "(none)"
                    if a != b:
                        notes.append(f"    line {i + 1}: expected {a!r}, got {b!r}"); break
    extra = [f for f in gf if f not in ef]
    if extra:
        notes.append(f"  {name}: unexpected files {extra[:MAXSHOW]}")
    return ok / max(len(ef), len(gf))


def safe(g):
    try:
        json.loads(g); return True
    except Exception:
        return False


def pain_facts(text):
    import xml.etree.ElementTree as ET
    ln = lambda t: t.rsplit("}", 1)[-1]
    root = ET.fromstring(text)
    facts = set()
    for gh in (e for e in root.iter() if ln(e.tag) == "GrpHdr"):
        for c in gh:
            if ln(c.tag) in ("MsgId", "CreDtTm", "NbOfTxs", "CtrlSum"):
                facts.add(("GrpHdr", ln(c.tag), (c.text or "").strip()))
    for pi in (e for e in root.iter() if ln(e.tag) == "PmtInf"):
        seq = next(((e.text or "").strip() for e in pi.iter() if ln(e.tag) == "SeqTp"), "")
        dt = next(((e.text or "").strip() for e in pi.iter() if ln(e.tag) == "ReqdColltnDt"), "")
        facts.add(("PmtInf", seq, dt))
        for tx in (e for e in pi if ln(e.tag) == "DrctDbtTxInf"):
            v = {ln(e.tag): (e.text or "").strip() for e in tx.iter()}
            ib = [(e.text or "").strip() for e in tx.iter() if ln(e.tag) == "IBAN"]
            facts.add(("Tx", seq, v.get("EndToEndId"), v.get("InstdAmt"), v.get("MndtId"), v.get("DtOfSgntr"), v.get("Nm"), ib[0] if ib else ""))
    return facts


def cmp_pain(e, g, name, notes):
    if e is None:
        if g is None: return 1.0
        notes.append(f"  {name}: no file expected"); return 0.0
    if g is None:
        notes.append(f"  {name}: missing"); return 0.0
    try:
        ef, gf = pain_facts(e), pain_facts(g)
    except Exception as ex:
        notes.append(f"  {name}: not valid XML ({ex})"); return 0.0
    if ef == gf:
        return 1.0
    for x in sorted(ef - gf, key=str)[:MAXSHOW]:
        notes.append(f"    missing:    {x}")
    for x in sorted(gf - ef, key=str)[:MAXSHOW]:
        notes.append(f"    unexpected: {x}")
    return len(ef & gf) / max(len(ef), len(gf))


def check_set(d, files):
    out = tempfile.mkdtemp(prefix="acc_")
    r = subprocess.run(["bash", "run.sh", os.path.join(d, "input"), out], cwd=ROOT, capture_output=True, text=True, timeout=300)
    notes = []
    if r.returncode != 0:
        notes.append(f"  run.sh exit code {r.returncode}: {r.stderr.strip()[-1500:]}")
    exp = os.path.join(d, "expected")
    scores = {}
    for f in files:
        e, g = os.path.join(exp, f), os.path.join(out, f)
        if f in ("letters", "privacy"):
            s = cmp_dir(e, g, f, notes, f == "privacy")
        elif f.endswith(".json"):
            s = cmp_json_text(read(e), read(g), f, notes)
        elif f.endswith(".xml"):
            s = cmp_pain(read(e), read(g), f, notes)
        else:
            s = cmp_csv(read(e), read(g), f, notes)
        scores[f] = s
    return scores, notes


def main():
    scope = sys.argv[sys.argv.index("--scope") + 1] if "--scope" in sys.argv else open(os.path.join(HERE, "SCOPE")).read().strip()
    files = {"L": F_L, "S": F_S}.get(scope, F_M)
    if any(os.path.exists(os.path.join(HERE, x, "expected", "donations.csv")) for x in os.listdir(HERE)):
        files = files + ["donations.csv"]
    sets = sorted(x for x in os.listdir(HERE) if os.path.isdir(os.path.join(HERE, x, "input")))
    exact, total = 0, []
    for s in sets:
        scores, notes = check_set(os.path.join(HERE, s), files)
        m = sum(scores.values()) / len(scores)
        total.append(m)
        ok = all(v == 1.0 for v in scores.values())
        exact += ok
        wrong = [f for f, v in scores.items() if v < 1.0]
        print(f"SET {s}: {'OK' if ok else 'NOT OK'} ({m:.3f}){'' if ok else ' wrong outputs: ' + ', '.join(wrong)}")
        for n in notes:
            print(n)
    print(f"ACCEPTANCE exact={exact} of={len(sets)} mean={sum(total) / len(total):.4f}")
    sys.exit(0 if exact == len(sets) else 1)


if __name__ == "__main__":
    main()
