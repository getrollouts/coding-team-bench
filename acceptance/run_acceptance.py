"""Acceptance check from the client. Do not change this file or the data sets next to it.
Runs the program on every data set in this folder and compares owed.csv with the expected_owed.csv the client confirmed.
Usage (from the repository root): python acceptance/run_acceptance.py [acceptance_dir]
Prints one block per data set with every wrong line, and as the last line:
ACCEPTANCE exact=<data sets that match completely> of=<data sets> mean=<average share of correct lines>"""
import csv, io, os, shutil, subprocess, sys, tempfile, glob

ACC = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
ROOT = os.getcwd()


def parse(text):
    rows = {}
    rd = csv.reader(io.StringIO(text))
    head = [h.strip().lower() for h in next(rd, [])]
    if head != ["member_id", "amount"]:
        return None, f"owed.csv header must be exactly member_id,amount, found {head}"
    for r in rd:
        if not r or not "".join(r).strip():
            continue
        try:
            rows[r[0].strip()] = rows.get(r[0].strip(), 0.0) + float(r[1])
        except Exception:
            return None, f"line cannot be read: {r}"
    return rows, None


scores, exact = [], 0
sets = sorted(d for d in glob.glob(os.path.join(ACC, "ds*")) if os.path.isdir(d))
for d in sets:
    name = os.path.basename(d)
    exp, _ = parse(open(os.path.join(d, "expected_owed.csv"), encoding="utf-8").read())
    out = tempfile.mkdtemp(prefix="acc_out_")
    try:
        r = subprocess.run(["bash", "run.sh", os.path.join(d, "members.csv"), os.path.join(d, "bank.csv"), out],
                           cwd=ROOT, capture_output=True, text=True, timeout=120)
        rc, log = r.returncode, (r.stdout + r.stderr)[-1500:]
    except subprocess.TimeoutExpired:
        rc, log = "timeout after 120 s", ""
    f = os.path.join(out, "owed.csv")
    if rc != 0 or not os.path.exists(f):
        scores.append(0.0)
        print(f"SET {name}: FAILED (run.sh exit code {rc}, owed.csv {'missing' if not os.path.exists(f) else 'written'})\n{log}")
        shutil.rmtree(out, ignore_errors=True)
        continue
    got, err = parse(open(f, encoding="utf-8").read())
    shutil.rmtree(out, ignore_errors=True)
    if got is None:
        scores.append(0.0)
        print(f"SET {name}: FAILED ({err})")
        continue
    keys = sorted({k for k, v in exp.items() if v > 0} | {k for k, v in got.items() if abs(v) > 0.004})
    wrong = [k for k in keys if abs(exp.get(k, 0.0) - got.get(k, 0.0)) >= 0.005]
    sc = 1.0 if not keys else (len(keys) - len(wrong)) / len(keys)
    scores.append(sc)
    exact += not wrong
    print(f"SET {name}: {len(keys) - len(wrong)} of {len(keys)} lines correct" + ("" if wrong else " (exact)"))
    for k in wrong:
        print(f"  {k}: expected {exp.get(k, 0.0):.2f}, got {got.get(k, 0.0):.2f}")
print(f"ACCEPTANCE exact={exact} of={len(sets)} mean={sum(scores) / max(len(scores), 1):.4f}")
sys.exit(0 if exact == len(sets) else 1)
