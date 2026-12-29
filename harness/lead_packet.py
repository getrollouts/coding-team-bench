"""Pruefbericht fuer den Lead (vom Orchestrator erzeugt, keine LLM-Arbeit).
Aufruf zum Testen: python lead_packet.py <repo_dir>"""
import io, os, re, sys, tarfile
from e2b_code_interpreter import Sandbox


def repo_tar(repo):
    b = io.BytesIO()
    with tarfile.open(fileobj=b, mode="w:gz") as t:
        t.add(repo, arcname="repo", filter=lambda ti: None if re.search(r"(^|/)\.git(/|$)", ti.name) else ti)
    return b.getvalue()


STUBS = r"""
import ast, glob
for f in sorted(glob.glob('kasse/*.py')):
    try:
        t = ast.parse(open(f).read())
    except SyntaxError as e:
        print(f, 'SYNTAX ERROR', e)
        continue
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and any(isinstance(s, ast.Raise) and 'NotImplementedError' in ast.dump(s) for s in n.body):
            print(f + ': ' + n.name + '() is still an empty stub')
print('done')
"""

CHECK = r"""
cd /work/repo
echo '## 1. run.sh on the example files'
mkdir -p /tmp/out && timeout 120 bash run.sh examples/members.csv examples/bank.csv /tmp/out > /tmp/run.log 2>&1; echo "exit code: $?"
echo 'output files:'; ls /tmp/out 2>&1 | head
echo 'last lines of output:'; tail -12 /tmp/run.log
echo; echo '## 2. owed.csv produced for the example files'
cat /tmp/out/owed.csv 2>&1 | head -30
echo; echo '## 3. interface test (tests/test_interfaces.py)'
if [ -f tests/test_interfaces.py ]; then timeout 60 python tests/test_interfaces.py > /tmp/it.log 2>&1; echo "exit code: $?"; tail -15 /tmp/it.log; else echo 'MISSING: tests/test_interfaces.py does not exist (architect)'; fi
echo; echo '## 4. functions that are still empty stubs'
python /work/stubs.py
echo; echo '## 5. python syntax check of all modules'
for f in kasse/*.py; do python -m py_compile "$f" 2>&1 | tail -2; done; echo done
"""


def packet(repo):
    sb = Sandbox.create("code-interpreter-8g", timeout=600, allow_internet_access=False)
    try:
        sb.files.write("/work/repo.tgz", repo_tar(repo))
        sb.commands.run("cd /work && tar xzf repo.tgz", timeout=60, user="root")
        sb.files.write("/work/check.sh", CHECK)
        sb.files.write("/work/stubs.py", STUBS)
        out = sb.commands.run("bash /work/check.sh; true", timeout=300, user="root").stdout[-6000:]
    finally:
        sb.kill()
    spec = open(f"{repo}/SPEC.md").read() if os.path.exists(f"{repo}/SPEC.md") else ""
    secs = re.split(r"\n(?=#+ )", spec)
    best = max(secs, key=lambda s: len(re.findall(r"\bM0\d\d\b", s)), default="")
    exp = best[:3000] if re.search(r"\bM0\d\d\b", best) else "(SPEC.md lists no expected owed.csv for the example files)"
    return ("# Review packet (collected by the orchestrator)\n\n" + out + "\n\n## 6. expected owed.csv for the example files, from SPEC.md\n\n" + exp + "\n")


if __name__ == "__main__":
    print(packet(sys.argv[1])[:5000])
