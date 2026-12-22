"""Lead als einzelner Modellaufruf ohne Werkzeuge: Pruefbericht + DESIGN.md + SPEC.md -> TASKS.md.
Laeuft in einer eigenen Sandbox (das Modell ist nur aus Sandboxen erreichbar). Liefert (text, in_tok, out_tok)."""
import json, os, re
from e2b_code_interpreter import Sandbox

PROMPT = """You are the PROJECT LEAD of a small software team (dev-a: run.sh, kasse/cli.py, kasse/storage.py; dev-b: kasse/fees.py; dev-c: kasse/matching.py, kasse/reminders.py, kasse/report.py). You do not write code. The developers will read your TASKS.md and fix the problems.

Below are the orchestrator's review of the current state (result of `bash run.sh examples/members.csv examples/bank.csv <output_dir>`, the owed.csv it produced, the interface test, empty stubs, syntax check, and the expected owed.csv from SPEC.md), the design and the specification.

Write the complete content of TASKS.md and nothing else. For every problem: a task under the owner's name with what is wrong, where (file and function), the expected and the actual result, and a concrete hint how to fix it. First everything that stops run.sh from writing <output_dir>/owed.csv, then wrong amounts (compare the produced owed.csv with the expected one line by line). If everything works and owed.csv matches, write only the line: ALL DONE
Only report problems that the review shows or that follow from SPEC.md. Do not guess about code you have not seen, and take business rules only from SPEC.md, not from your own assumptions.

=== REVIEW ===
{review}

=== DESIGN.md (excerpt) ===
{design}

=== SPEC.md (excerpt) ===
{spec}
"""

CALL = r"""
import json, os, urllib.request
p = json.load(open('/work/req.json'))
req = urllib.request.Request(os.environ.get('GETROLLOUTS_LLM_URL', 'http://llm.getrollouts.dev:4180/v1') + '/chat/completions', method='POST',
      headers={'Content-Type': 'application/json'}, data=json.dumps(p).encode())
d = json.load(urllib.request.urlopen(req, timeout=600))
json.dump({'text': d['choices'][0]['message']['content'], 'in': d['usage']['prompt_tokens'], 'out': d['usage']['completion_tokens']}, open('/work/res.json', 'w'))
"""


def run_lead(repo, review, model="qwen3.6-35b-a3b", max_tokens=4096):
    rd = lambda f, n: (open(f"{repo}/{f}").read()[:n] if os.path.exists(f"{repo}/{f}") else f"({f} does not exist)")
    prompt = PROMPT.format(review=review[:8000], design=rd("DESIGN.md", 8000), spec=rd("SPEC.md", 10000))
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens, "temperature": 0.3,
            "chat_template_kwargs": {"enable_thinking": False}}
    sb = Sandbox.create("code-interpreter-8g", timeout=900, allow_internet_access=False)
    try:
        sb.files.write("/work/req.json", json.dumps(body))
        sb.files.write("/work/call.py", CALL)
        sb.commands.run("cd /work && python call.py", timeout=700, user="root")
        r = json.loads(sb.files.read("/work/res.json"))
    finally:
        sb.kill()
    text = re.sub(r"^```(?:markdown|md)?\s*|\s*```$", "", r["text"].strip())
    return text, r["in"], r["out"]


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import lead_packet
    repo = sys.argv[1]
    rev = lead_packet.packet(repo)
    t, i, o = run_lead(repo, rev)
    print("tokens", i, o); print(t[:4000])
