"""Laeuft IN der Sandbox (ohne Internet). Ein Coding-Agent fuer eine Rolle oder Solo.
Aufruf: python agent_run.py <task.json>
task.json: {"role", "prompt", "repo", "max_steps", "allowed": [glob,...] oder null, "out", "base_url", "model", "temperature"}
Ergebnis: <out> mit final, steps, in_tok, out_tok, seconds, error, writes_blocked."""
import fnmatch, json, os, subprocess, sys, time
from smolagents import CodeAgent, OpenAIServerModel, tool

T = json.load(open(sys.argv[1]))
REPO = os.path.realpath(T["repo"])
ALLOWED = T.get("allowed")
blocked = []


def _p(path):
    p = os.path.realpath(os.path.join(REPO, path))
    if not (p == REPO or p.startswith(REPO + os.sep)):
        raise ValueError("path outside the repository: " + path)
    return p


@tool
def list_files(path: str = ".") -> str:
    """Lists all files below a directory of the repository (recursive, without .git).

    Args:
        path: directory relative to the repository root, "." for the root.
    """
    root = _p(path); out = []
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in (".git", "__pycache__", ".venv")]
        for f in fs:
            out.append(os.path.relpath(os.path.join(d, f), REPO))
    return "\n".join(sorted(out)) or "(empty)"


@tool
def read_file(path: str) -> str:
    """Returns the content of a file in the repository (first 20000 characters).

    Args:
        path: file path relative to the repository root.
    """
    with open(_p(path), encoding="utf-8", errors="replace") as fh:
        s = fh.read()
    return s[:20000] + ("\n...[truncated]" if len(s) > 20000 else "")


@tool
def write_file(path: str, content: str) -> str:
    """Creates or overwrites a file in the repository with the given content.

    Args:
        path: file path relative to the repository root.
        content: complete new content of the file.
    """
    rel = os.path.relpath(_p(path), REPO)
    if ALLOWED is not None and not any(fnmatch.fnmatch(rel, g) for g in ALLOWED):
        blocked.append(rel)
        return f"REFUSED: your role may only write files matching {ALLOWED}. {rel} belongs to someone else."
    p = _p(path); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(content)
    return f"wrote {rel} ({len(content)} characters)"


@tool
def run(command: str, timeout: int = 120) -> str:
    """Runs a shell command in the repository root and returns exit code, stdout and stderr (truncated).

    Args:
        command: the shell command, for example "python -m pytest -q" or "bash run.sh examples/members.csv examples/bank.csv /tmp/out".
        timeout: seconds before the command is stopped (max 300).
    """
    try:
        r = subprocess.run(command, shell=True, cwd=REPO, capture_output=True, text=True, timeout=min(int(timeout), 300))
        o, e, c = r.stdout, r.stderr, r.returncode
    except subprocess.TimeoutExpired as ex:
        o, e, c = (ex.stdout or b"").decode(errors="replace") if isinstance(ex.stdout, bytes) else (ex.stdout or ""), "TIMEOUT", -1
    cut = lambda s, n: s if len(s) <= n else s[:n // 2] + "\n...[cut]...\n" + s[-n // 2:]
    return f"exit code {c}\n--- stdout\n{cut(o, 3000)}\n--- stderr\n{cut(e, 2000)}"


model = OpenAIServerModel(model_id=T["model"], api_base=T["base_url"], api_key="none", temperature=T.get("temperature", 0.7),
                          max_tokens=T.get("max_tokens", 8192), extra_body={"chat_template_kwargs": {"enable_thinking": False}})
CAP = T.get("usd_cap")
capped = []


def cost_guard(step, agent=None):
    # Budget pro Rolle: Agent stoppt, sobald seine Token-Kosten (Listenpreis) die Grenze erreichen
    if CAP is None:
        return
    tin = sum(getattr(getattr(s, "token_usage", None), "input_tokens", 0) or 0 for s in AGENT.memory.steps)
    tout = sum(getattr(getattr(s, "token_usage", None), "output_tokens", 0) or 0 for s in AGENT.memory.steps)
    if tin * 0.06e-6 + tout * 0.75e-6 >= CAP and not capped:
        capped.append(True)
        AGENT.interrupt()


agent = CodeAgent(tools=[list_files, read_file, write_file, run], model=model, max_steps=T["max_steps"],
                  additional_authorized_imports=["json", "re", "csv", "datetime", "math"], step_callbacks=[cost_guard])
AGENT = agent
t = time.time(); err = None; final = None
try:
    final = agent.run(T["prompt"])
except Exception as ex:
    err = f"{type(ex).__name__}: {str(ex)[:300]}"
steps = [s for s in agent.memory.steps if type(s).__name__ == "ActionStep"]
tin = sum(getattr(getattr(s, "token_usage", None), "input_tokens", 0) or 0 for s in agent.memory.steps)
tout = sum(getattr(getattr(s, "token_usage", None), "output_tokens", 0) or 0 for s in agent.memory.steps)
step_errors = sum(1 for s in steps if getattr(s, "error", None))
json.dump({"role": T["role"], "final": str(final)[:4000] if final is not None else None, "steps": len(steps), "step_errors": step_errors,
           "in_tok": tin, "out_tok": tout, "seconds": round(time.time() - t, 1), "error": err, "writes_blocked": blocked, "capped": bool(capped)},
          open(T["out"], "w"), indent=1)
print("AGENT_DONE", T["role"], len(steps), tin, tout, err)
