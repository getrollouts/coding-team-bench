"""Orchestrator coding-team-bench (runs outside the sandboxes). Kein GitHub-Zugang in den Sandboxen.
Aufruf: python orchestrate.py solo|team <run_name> [--no-push]
- Klont main per Deploy Key, arbeitet auf Branch run/<run_name>, committet pro Rolle unter eigenem Autor.
- Jede Rolle laeuft in einer eigenen Sandbox (code-interpreter-8g, ohne Internet, eingebautes LLM).
- Gleiches Budget fuer beide Varianten: hoechstens BUDGET_IN Eingabe-Token und BUDGET_S Sekunden.
- Am Ende: Logs (gefiltert) und run.json in logs/, Push des Branches (ausser --no-push)."""
import io, json, os, re, shutil, subprocess, sys, tarfile, threading, time, glob
from e2b_code_interpreter import Sandbox

MODE, NAME = sys.argv[1], sys.argv[2]
PUSH = "--no-push" not in sys.argv
BASE = "./work"; SRC = "./harness"
RUN = f"{BASE}/runs/{NAME}"; REPO = f"{RUN}/repo"
BUDGET_USD, BUDGET_S = 0.30, 90 * 60   # gleiche Kosten (Listenpreis 0.06/0.75 USD pro 1M Token) und Zeit fuer beide
MODEL, TEMP = "qwen3.6-35b-a3b", 0.7
SSH = "ssh -i $DEPLOY_KEY -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new"
os.makedirs(f"{RUN}/logs", exist_ok=True)
T0 = time.time()
STATS, LOCK = [], threading.Lock()


def log(*a):
    m = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    print(m, flush=True)
    open(f"{RUN}/orchestrator.log", "a").write(m + "\n")


def git(*a, check=True):
    r = subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, env={**os.environ, "GIT_SSH_COMMAND": SSH})
    if check and r.returncode != 0:
        raise RuntimeError("git " + " ".join(a) + ": " + r.stderr[-500:])
    return r.stdout.strip()


def used_in():
    return sum(s["in_tok"] for s in STATS)


def used_usd():
    return sum(s["in_tok"] * 0.06e-6 + s["out_tok"] * 0.75e-6 for s in STATS)


def over_budget():
    return used_usd() >= BUDGET_USD or time.time() - T0 >= BUDGET_S


HEADER = """You are working on a software project for a client. The client's request is in BRIEF.md; the example files they attached are in examples/.

Fixed delivery rules (the same for everyone on this project):
- The program is started from the repository root with: bash run.sh <members.csv> <bank.csv> <output_dir>
- It must write <output_dir>/owed.csv as described in BRIEF.md. Other outputs (letters, summary) go into <output_dir> as well.
- Python 3.13 with the standard library, pandas and duckdb is available. There is no internet access and you cannot install packages.
- You work only through the tools list_files, read_file, write_file and run. Paths are relative to the repository root.
- Keep each step small: write or change one file, then run something to check it.
"""

PROMPTS = {
 "solo": HEADER + """
You are the only developer on this project. Read the brief, decide what exactly the program must do (write your interpretation, rules, special cases and assumptions into SPEC.md), design it, implement it, write tests and run them, and check the result on the example files.
When the program is finished and works, call final_answer with a text that starts with "DONE:" and a short summary. If you are not finished when you run out of steps, call final_answer with "NOT DONE:" and what is left; you will get another session with the same repository.""",
 "solo_continue": HEADER + """
You are the only developer on this project and you are continuing your own earlier work. First look at the repository (SPEC.md, the code, the tests). Your summary from the last session:
{summary}

Continue until the program is finished. Call final_answer with "DONE:" and a short summary when it works, or "NOT DONE:" and what is left if you run out of steps.""",
 "analyst": HEADER + """
Your role: ANALYST. You do not write code. Read BRIEF.md and the example files and write SPEC.md for the developers:
- every rule about fees, families, joining dates, honorary members, payments and reminders, written precisely,
- every special case you can think of in the bank payments and how the program must handle it,
- assumptions where the brief is unclear (say they are assumptions),
- for the example files: the exact expected content of owed.csv, worked out by hand, with a short reason per line.
You may only write SPEC.md. Finish with final_answer and a two-sentence summary.""",
 "architect": HEADER + """
Your role: ARCHITECT. Read BRIEF.md and SPEC.md. Design the program for three developers who will work in parallel and cannot talk to each other:
- dev-a owns: run.sh, kasse/cli.py, kasse/storage.py (reading the CSV files, keeping the data safe, the command line, writing the output files)
- dev-b owns: kasse/fees.py (what every member and family owes for the year)
- dev-c owns: kasse/matching.py, kasse/reminders.py, kasse/report.py (assigning bank payments, reminder letters, yearly summary)
Write DESIGN.md with the exact function signatures, data structures and which module calls which. Put shared data classes into kasse/models.py and write kasse/__init__.py. Create the other module files as stubs ONLY: imports, the agreed function signatures, a docstring each, and the body `raise NotImplementedError`. Do not implement any logic in those files: the developers do that, and the project lead checks that the stubs are empty.
You may only write DESIGN.md and files in kasse/. Finish with final_answer and a two-sentence summary.""",
 "dev": HEADER + """
Your role: {role}, a DEVELOPER. Read SPEC.md and DESIGN.md first. You own exactly these files and may only write them: {own}.
Other developers implement the other modules at the same time; code against the interfaces in DESIGN.md and kasse/models.py, do not change them. Changes to any file you do not own (also via shell commands) are discarded when your work is collected.
If your files already contain code, check it against SPEC.md and DESIGN.md and complete or correct it. You can test your own functions with small inline python commands via run.
{extra}
Finish with final_answer and a short summary of what you implemented and anything the others must know.""",
 "tester": HEADER + """
Your role: TESTER. Read SPEC.md, DESIGN.md and CI.md (result of run.sh on the example files after the merge). Write automated tests in tests/ (pytest is not installed: use plain python files with assert, started with: python tests/run_all.py) that check the rules and special cases from SPEC.md, including the expected owed.csv for the example files. Run them and run.sh on the example files.
Then ALWAYS write BUGS.md (also when everything passes): for every failing check, the owner (dev-a, dev-b or dev-c, see DESIGN.md), what fails, the expected and the actual result. If you find a mistake in a test, fix the test instead.
You may only write files in tests/ and BUGS.md. Finish with final_answer starting with "PASS" if everything passes, otherwise "FAIL" and the number of failing checks.""",
}
OWN = {"dev-a": ["run.sh", "kasse/cli.py", "kasse/storage.py"], "dev-b": ["kasse/fees.py"],
       "dev-c": ["kasse/matching.py", "kasse/reminders.py", "kasse/report.py"]}
ALLOWED = {"analyst": ["SPEC.md"], "architect": ["DESIGN.md", "kasse/*"], "tester": ["tests/*", "BUGS.md"], **OWN}

WHEELS = sorted(glob.glob(f"{BASE}/wheels/*.whl"))


def repo_tar():
    b = io.BytesIO()
    with tarfile.open(fileobj=b, mode="w:gz") as t:
        t.add(REPO, arcname="repo", filter=lambda ti: None if re.search(r"(^|/)\.git(/|$)", ti.name) else ti)
    return b.getvalue()


def run_agent(role, prompt, max_steps, allowed, tag):
    """Startet eine frische Sandbox, laesst den Agenten auf einer Kopie des Repos arbeiten, liefert (stats, files-tar)."""
    sb = Sandbox.create("code-interpreter-8g", timeout=3 * 3600, allow_internet_access=False)
    try:
        sh = lambda c, t=120: sb.commands.run(c, timeout=t, user="root")
        sh("mkdir -p /tmp/w /work")
        for f in WHEELS:
            sb.files.write("/tmp/w/" + os.path.basename(f), open(f, "rb"))
        sh("pip install -q --no-index --find-links /tmp/w 'smolagents[openai]' >/tmp/pip.log 2>&1 || true", 300)
        sb.files.write("/work/agent_run.py", open(f"{SRC}/agent_run.py").read())
        sb.files.write("/work/repo.tgz", repo_tar())
        sh("cd /work && tar xzf repo.tgz && rm repo.tgz")
        base_url = sh("echo $GETROLLOUTS_LLM_URL").stdout.strip() or "http://llm.getrollouts.dev:4180/v1"
        task = {"role": role, "prompt": prompt, "repo": "/work/repo", "max_steps": max_steps, "allowed": allowed,
                "out": "/work/stats.json", "base_url": base_url, "model": MODEL, "temperature": TEMP}
        sb.files.write("/work/task.json", json.dumps(task))
        sb.files.write("/work/go.sh", "#!/bin/bash\ncd /work && python agent_run.py task.json > agent.log 2>&1\necho $? > /work/rc\n")
        sh("nohup bash /work/go.sh > /dev/null 2>&1 &", 30)
        t = time.time()
        while not sh("cat /work/rc 2>/dev/null || true", 30).stdout.strip():
            if time.time() - t > 60 * 60:
                sh("pkill -f agent_run.py || true", 30); time.sleep(5)
                break
            time.sleep(15)
        st = json.loads(sh("cat /work/stats.json 2>/dev/null || echo '{}'", 30).stdout or "{}")
        st.setdefault("in_tok", 0); st.setdefault("out_tok", 0); st.update(tag=tag, role=role, wall=round(time.time() - t, 1))
        open(f"{RUN}/logs/{tag}.log", "w").write(sb.files.read("/work/agent.log"))
        sh("cd /work && tar czf out.tgz --exclude=.git --exclude=__pycache__ repo", 120)
        data = sb.files.read("/work/out.tgz", format="bytes")
        with LOCK:
            STATS.append(st)
        log(f"{tag}: steps={st.get('steps')} in={st['in_tok']} out={st['out_tok']} {st.get('seconds')}s err={st.get('error')} blocked={len(st.get('writes_blocked', []))}")
        return st, bytes(data)
    finally:
        sb.kill()


def apply_files(data, allowed):
    """Uebernimmt Dateien aus dem Sandbox-Repo; mit allowed nur die erlaubten Pfade (inkl. Loeschungen dort)."""
    tmp = f"{RUN}/tmp_{time.time_ns()}"
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
        t.extractall(tmp)
    new = f"{tmp}/repo"
    import fnmatch
    ok = lambda rel: allowed is None or any(fnmatch.fnmatch(rel, g) for g in allowed)
    for d, ds, fs in os.walk(new):
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), new)
            if ok(rel):
                os.makedirs(os.path.dirname(os.path.join(REPO, rel)) or REPO, exist_ok=True)
                shutil.copyfile(os.path.join(d, f), os.path.join(REPO, rel))
    for d, ds, fs in os.walk(REPO):
        ds[:] = [x for x in ds if x != ".git"]
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), REPO)
            if ok(rel) and not os.path.exists(os.path.join(new, rel)) and allowed is not None:
                os.remove(os.path.join(REPO, rel))
    shutil.rmtree(tmp)


def commit(author, msg):
    git("add", "-A")
    if not git("status", "--porcelain"):
        log("nichts zu committen fuer", author); return False
    git("-c", f"user.name={author}", "-c", f"user.email={author}@agents.getrollouts.dev", "commit", "-q", "-m", msg[:200])
    return True


def short(st):
    f = (st.get("final") or st.get("error") or "(no summary)").split("<code>")[0].replace("\n", " ").strip()
    return f[:150]


def examples_ok():
    out = f"{RUN}/ex_out"; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    r = subprocess.run(f"cd {REPO} && timeout 120 bash run.sh examples/members.csv examples/bank.csv {out}", shell=True, capture_output=True, text=True)
    return r.returncode == 0 and os.path.exists(f"{out}/owed.csv")


def ci_check(tag):
    """Gemeinsamer CI-Schritt (beide Varianten): run.sh auf den Beispielen in einer frischen Sandbox ohne Internet."""
    sb = Sandbox.create("code-interpreter-8g", timeout=900, allow_internet_access=False)
    try:
        sb.files.write("/work/repo.tgz", repo_tar())
        r = sb.commands.run("cd /work && tar xzf repo.tgz && cd repo && mkdir -p /tmp/ci_out && "
                            "timeout 120 bash run.sh examples/members.csv examples/bank.csv /tmp/ci_out > /tmp/ci.log 2>&1; echo rc=$?; "
                            "echo '--- output files:'; ls /tmp/ci_out 2>&1 | head -20; echo '--- owed.csv:'; head -15 /tmp/ci_out/owed.csv 2>&1; "
                            "echo '--- log (last lines):'; tail -15 /tmp/ci.log; true", timeout=200, user="root")
        out = r.stdout[-3500:]
    finally:
        sb.kill()
    ok = out.startswith("rc=0") and "No such file" not in out.split("--- owed.csv:")[1].split("--- log")[0]
    text = ("# CI result (" + tag + ")\n\nCommand: bash run.sh examples/members.csv examples/bank.csv <output_dir> in a fresh copy of the repository.\n"
            "Status: " + ("OK, owed.csv was written" if ok else "FAILED") + "\n\n```\n" + out + "\n```\n")
    open(f"{REPO}/CI.md", "w").write(text)
    commit("orchestrator", f"CI {tag}: " + ("ok" if ok else "failed"))
    log(f"CI {tag}:", "ok" if ok else "FAILED")
    return ok, text


# --- Vorbereitung
if os.path.exists(REPO):
    raise SystemExit("Lauf existiert schon: " + RUN)
subprocess.run(["git", "clone", "-q", "git@github.com:getrollouts/coding-team-bench.git", REPO], check=True,
               env={**os.environ, "GIT_SSH_COMMAND": SSH})
git("checkout", "-q", "-b", f"run/{NAME}")
log("Start", MODE, NAME, "Budget", BUDGET_USD, "USD,", BUDGET_S, "s")
rounds = 0

if MODE == "solo":
    summary, session = None, 0
    while not over_budget():
        session += 1
        prompt = PROMPTS["solo"] if summary is None else PROMPTS["solo_continue"].format(summary=summary)
        st, data = run_agent("solo", prompt, 30, None, f"solo-s{session}")
        apply_files(data, None)
        commit("solo-agent", f"solo session {session}: {short(st)}")
        summary = st.get("final") or st.get("error") or "(no summary)"
        ok, _ = ci_check(f"solo session {session}")
        if str(summary).startswith("DONE") and ok:
            break
        summary = str(summary).split("<code>")[0] + "\n\nThe project's CI result is in CI.md: read it first." 
        if session >= 8:
            break
    rounds = session

elif MODE == "team":
    st, data = run_agent("analyst", PROMPTS["analyst"], 15, ALLOWED["analyst"], "analyst")
    apply_files(data, ALLOWED["analyst"]); commit("analyst-agent", "analyst: " + short(st))
    st, data = run_agent("architect", PROMPTS["architect"], 20, ALLOWED["architect"], "architect")
    apply_files(data, ALLOWED["architect"]); commit("architect-agent", "architect: " + short(st))

    def dev_round(devs, rnd, extra):
        base = git("rev-parse", "HEAD")
        res = {}

        def work(d):
            res[d] = run_agent(d, PROMPTS["dev"].format(role=d, own=", ".join(OWN[d]), extra=extra), 25, OWN[d], f"{d}-r{rnd}")
        th = [threading.Thread(target=work, args=(d,)) for d in devs]
        [t.start() for t in th]; [t.join() for t in th]
        conflicts = 0
        for d in devs:
            git("checkout", "-q", "-b", f"wip/{d}-r{rnd}", base)
            apply_files(res[d][1], OWN[d]); commit(f"{d}-agent", f"{d}: " + short(res[d][0]))
            git("checkout", "-q", f"run/{NAME}")
            r = subprocess.run(["git", "-c", "user.name=orchestrator", "-c", "user.email=orchestrator@agents.getrollouts.dev", "merge", "--no-ff", "-q",
                                "-m", f"merge {d} round {rnd}", f"wip/{d}-r{rnd}"], cwd=REPO, capture_output=True, text=True)
            if r.returncode != 0:
                conflicts += 1; git("merge", "--abort", check=False)
                log("MERGE-KONFLIKT", d, r.stdout[-300:])
        return conflicts

    conflicts = dev_round(["dev-a", "dev-b", "dev-c"], 0, "")
    ci_ok, _ = ci_check("after merge round 0")
    while True:
        st, data = run_agent("tester", PROMPTS["tester"], 25, ALLOWED["tester"], f"tester-r{rounds}")
        apply_files(data, ALLOWED["tester"]); commit("tester-agent", "tester: " + short(st))
        verdict = (st.get("final") or "")
        if not os.path.exists(f"{REPO}/BUGS.md"):
            open(f"{REPO}/BUGS.md", "w").write("# Bugs\n\nThe tester did not write this file. See CI.md for the result of run.sh on the example files.\n")
            commit("orchestrator", "BUGS.md placeholder, see CI.md")
        if (verdict.startswith("PASS") and ci_ok) or rounds >= 3 or over_budget():
            break
        rounds += 1
        bugs = open(f"{REPO}/BUGS.md").read() if os.path.exists(f"{REPO}/BUGS.md") else ""
        devs = [d for d in OWN if d in bugs] if ci_ok else list(OWN)
        devs = devs or list(OWN)
        conflicts += dev_round(devs, rounds, "The tester found problems. Read CI.md (result of run.sh on the example files) and BUGS.md, fix what concerns your files, then check your fix.")
        ci_ok, _ = ci_check(f"after merge round {rounds}")
    log("Merge-Konflikte gesamt:", conflicts)

# --- Abschluss: Logs filtern, run.json, Push
pat = [(re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "<ip>"), (re.compile(r"/(?:root|home|etc|var)/[^\s\"']*"), "<path>")]
os.makedirs(f"{REPO}/logs", exist_ok=True)
for f in glob.glob(f"{RUN}/logs/*.log"):
    s = open(f, errors="replace").read()
    for p, r in pat:
        s = p.sub(r, s)
    open(f"{REPO}/logs/{os.path.basename(f)}", "w").write(s)
summary = {"mode": MODE, "run": NAME, "model": MODEL, "temperature": TEMP, "wall_s": round(time.time() - T0, 1),
           "in_tok": used_in(), "out_tok": sum(s["out_tok"] for s in STATS), "agents": len(STATS),
           "sandbox_s": round(sum(s.get("wall", 0) for s in STATS), 1), "rounds": rounds,
           "llm_usd": round(used_usd(), 4), "budget": {"usd": BUDGET_USD, "seconds": BUDGET_S}, "per_agent": STATS}
json.dump(summary, open(f"{REPO}/logs/run.json", "w"), indent=1)
json.dump(summary, open(f"{RUN}/run.json", "w"), indent=1)
commit("orchestrator", f"run {NAME}: logs and measurements")
if PUSH:
    git("push", "-q", "origin", f"run/{NAME}")
    log("gepusht: run/" + NAME)
log("ENDE", json.dumps({k: summary[k] for k in ("wall_s", "in_tok", "out_tok", "llm_usd", "agents", "rounds")}))
