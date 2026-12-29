"""Bewertet einen Stand (Verzeichnis mit run.sh) gegen die versteckten Datensaetze, in einer frischen Sandbox ohne Internet.
Konvention (steht in der Aufgabe an alle Agenten): bash run.sh <members.csv> <bank.csv> <outdir>  ->  <outdir>/owed.csv
Jeder Datensatz laeuft in einer frischen Kopie des Stands (kein Zustand zwischen Datensaetzen), Zeitlimit 120 s.
Kennzahl pro Datensatz: exakt richtige Zeilen / Vereinigung (erwartete Zeilen + ausgegebene Zeilen); Absturz oder fehlende Datei -> 0.
Aufruf: python score.py <code_dir> <hidden_dir> <out.json>"""
import csv, io, json, os, sys, tarfile, time, glob
from e2b_code_interpreter import Sandbox

code_dir, hidden, out = sys.argv[1], sys.argv[2], sys.argv[3]


def tar_dir(d):
    b = io.BytesIO()
    with tarfile.open(fileobj=b, mode="w:gz") as t:
        t.add(d, arcname="repo", filter=lambda ti: None if "/.git" in ti.name or ti.name.endswith("/.git") else ti)
    return b.getvalue()


def parse(txt):
    rows = {}
    rd = csv.reader(io.StringIO(txt))
    head = [h.strip().lower() for h in next(rd, [])]
    if head[:2] != ["member_id", "amount"] or len(head) != 2:
        return None, "header %s" % head
    for r in rd:
        if not r or not "".join(r).strip():
            continue
        try:
            rows[r[0].strip()] = rows.get(r[0].strip(), 0.0) + float(r[1])
        except Exception:
            return None, "zeile %s" % r
    return rows, None


def compare(exp, got):
    keys = {k for k, v in exp.items() if v > 0} | {k for k, v in got.items() if abs(v) > 0.004}
    if not keys:
        return 1.0, 0, 0
    ok = sum(1 for k in keys if abs(exp.get(k, 0.0) - got.get(k, 0.0)) < 0.005)
    return ok / len(keys), ok, len(keys)


sets = sorted(glob.glob(f"{hidden}/ds*"))
sb = Sandbox.create("code-interpreter-8g", timeout=1800, allow_internet_access=False)
res = []
try:
    sb.files.write("/tmp/code.tgz", tar_dir(code_dir))
    sb.commands.run("mkdir -p /tmp/base && tar xzf /tmp/code.tgz -C /tmp/base", timeout=60, user="root")
    for d in sets:
        n = os.path.basename(d)
        for f in ("members.csv", "bank.csv"):
            sb.files.write(f"/tmp/data/{n}/{f}", open(f"{d}/{f}", "rb"))
        exp, _ = parse(open(f"{d}/expected_owed.csv").read())
        t = time.time()
        r = sb.commands.run(f"rm -rf /tmp/w_{n} && cp -r /tmp/base/repo /tmp/w_{n} && cd /tmp/w_{n} && mkdir -p /tmp/out_{n} && "
                            f"timeout 120 bash run.sh /tmp/data/{n}/members.csv /tmp/data/{n}/bank.csv /tmp/out_{n} > /tmp/log_{n} 2>&1; "
                            f"echo rc=$?; test -f /tmp/out_{n}/owed.csv && cat /tmp/out_{n}/owed.csv; true", timeout=180, user="root")
        dt_ = round(time.time() - t, 1)
        lines = r.stdout.split("\n", 1)
        rc = lines[0].strip()
        body = lines[1] if len(lines) > 1 else ""
        entry = {"set": n, "rc": rc, "s": dt_}
        if rc != "rc=0" or not body.strip():
            entry.update(score=0.0, error="absturz oder keine owed.csv", log=sb.commands.run(f"tail -5 /tmp/log_{n} || true", timeout=30, user="root").stdout[-600:])
        else:
            got, err = parse(body)
            if got is None:
                entry.update(score=0.0, error="format: " + err)
            else:
                sc, ok, nk = compare(exp, got)
                entry.update(score=round(sc, 4), ok=ok, of=nk, expected_lines=sum(1 for v in exp.values() if v > 0), output_lines=len(got))
        res.append(entry)
        print(json.dumps(entry), flush=True)
finally:
    sb.kill()
summary = {"mean_score": round(sum(e["score"] for e in res) / max(len(res), 1), 4),
           "crashes": sum(1 for e in res if "error" in e), "sets": res}
json.dump(summary, open(out, "w"), indent=1)
print("MEAN", summary["mean_score"], "CRASHES", summary["crashes"])
