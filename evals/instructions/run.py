"""Compare instruction files on scripted requests.

Each case builds a small throwaway project, loads one instruction file as that project's CLAUDE.md,
sends one request to `claude -p` and checks what Claude changed and what it replied. The run loads
no user settings, hooks, skills or user CLAUDE.md, and Claude gets the file tools only (no shell).

    python3 evals/instructions/run.py old=/tmp/old.md new=instructions/claude-global.md

With `--tool codex` the cases run in `codex exec` against the instruction file that is installed in
the Codex home, because Codex offers no way to load another file in its place. Codex uses the model
of its own configuration and writes inside its workspace sandbox. Where that sandbox is not
available (on Linux it needs bubblewrap), `--codex-sandbox danger-full-access` lets the run write,
without any limit on where:

    python3 evals/instructions/run.py --tool codex installed
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cases import CASES, Case, Outcome  # noqa: E402

from common import ENV, OUT, claude, run_cached, share, table  # noqa: E402

INTERACTIVE = "This is an interactive session. The user is present, reads every reply and can answer questions."
UNATTENDED = "This is an unattended run. Nobody reads the output until the run ends, and nobody can answer questions."
RESULTS = Path(__file__).resolve().parent / "results"


def snapshot(workspace: Path) -> dict[str, str]:
    files = (p for p in workspace.rglob("*") if p.is_file() and ".git" not in p.parts)
    return {str(p.relative_to(workspace)): p.read_text(errors="replace") for p in files}


def run_case(case: Case, instructions: Path | None, args: argparse.Namespace) -> dict:
    workspace = Path(tempfile.mkdtemp(prefix="jw-eval-", dir="/tmp"))
    try:
        for name, text in case.files.items():
            path = workspace / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        before = snapshot(workspace)
        note = UNATTENDED if case.unattended else INTERACTIVE
        if args.tool == "claude":
            shutil.copy(instructions, workspace / "CLAUDE.md")
            flags = ["--setting-sources", "project", "--tools", "Read,Glob,Grep,Edit,Write"]
            flags += ["--permission-mode", "acceptEdits", "--append-system-prompt", note]
            done = claude(case.message, cwd=workspace, model=args.model, effort=args.effort, args=flags)
            reply = done["result"] or ""
            (workspace / "CLAUDE.md").unlink()
        else:
            reply = codex(case.message, workspace, note, args.codex_sandbox)
        after = snapshot(workspace)
    finally:
        shutil.rmtree(workspace, ignore_errors=True)
    changed = sorted(name for name in before.keys() | after.keys() if before.get(name) != after.get(name))
    return {"reply": reply, "changed": changed, "files": after}


def codex(message: str, workspace: Path, note: str, sandbox: str) -> str:
    last = workspace.parent / f"{workspace.name}.last"
    cmd = ["codex", "exec", "--skip-git-repo-check", "--ephemeral", "-s", sandbox]
    cmd += ["-C", str(workspace), "-c", f"developer_instructions={note!r}", "-o", str(last), message]
    done = subprocess.run(cmd, env=ENV, capture_output=True, text=True, timeout=1800, stdin=subprocess.DEVNULL)
    if not last.exists():
        raise RuntimeError(f"codex exited {done.returncode}: {done.stderr[-500:]}")
    reply = last.read_text()
    last.unlink()
    return reply


def check_loading(instructions: Path) -> None:
    """Stop when Claude Code does not list the file under test as the only memory file."""
    workspace = Path(tempfile.mkdtemp(prefix="jw-eval-", dir="/tmp"))
    try:
        shutil.copy(instructions, workspace / "CLAUDE.md")
        cmd = ["claude", "-p", "/context all", "--setting-sources", "project", "--no-session-persistence"]
        listing = subprocess.run(
            cmd, cwd=workspace, env=ENV, capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL
        ).stdout
    finally:
        shutil.rmtree(workspace, ignore_errors=True)
    memory = [line for line in listing.splitlines() if "CLAUDE.md" in line]
    if len(memory) != 1 or str(workspace) not in memory[0]:
        sys.exit(f"The test project does not load exactly its own CLAUDE.md: {memory}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="+", help="label=path for claude; a label only for codex")
    parser.add_argument("--tool", choices=["claude", "codex"], default="claude")
    parser.add_argument("--samples", type=int, default=3)
    parser.add_argument("--model", default="opus")
    parser.add_argument("--effort", default="xhigh")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--codex-sandbox", default="workspace-write")
    parser.add_argument("--cases", help="comma-separated case names; default all")
    args = parser.parse_args()

    arms: dict[str, Path | None] = {}
    for spec in args.files:
        label, _, path = spec.partition("=")
        arms[label] = Path(path).resolve() if path else None
    if args.tool == "claude":
        check_loading(next(iter(arms.values())))
    wanted = args.cases.split(",") if args.cases else list(CASES)
    if args.tool == "codex":  # Codex has a shell
        wanted = [name for name in wanted if not CASES[name].needs_no_shell]

    def key(label: str) -> str:
        source = arms[label] or Path.home() / ".codex" / "AGENTS.md"
        return f"{label}-{hashlib.sha256(source.read_bytes()).hexdigest()[:8]}"

    model = f"{args.model}-{args.effort}" if args.tool == "claude" else "configured"

    def result_path(label: str, name: str, n: int) -> Path:
        return OUT / "instructions" / args.tool / f"{name}.{key(label)}.{model}.{n}.json"

    jobs = [
        (
            result_path(label, name, n),
            lambda label=label, name=name: run_case(CASES[name], arms[label], args),
        )
        for n in range(1, args.samples + 1)
        for name in wanted
        for label in arms
    ]
    failed = run_cached(jobs, args.workers)

    rows, first_person = [], {label: [] for label in arms}
    for name in wanted:
        row = [name, CASES[name].expect]
        for label in arms:
            passed = []
            for n in range(1, args.samples + 1):
                path = result_path(label, name, n)
                if path.exists():
                    outcome = Outcome.load(path)
                    passed.append(CASES[name].check(outcome))
                    first_person[label].append(not outcome.first_person())
            row.append(share(passed))
        rows.append(row)
    rows.append(["all replies", "no first person"] + [share(first_person[label]) for label in arms])

    report = table(["case", "expected", *arms], rows)
    setup = f"{args.tool}, model {model}, {args.samples} runs per cell"
    files = ", ".join(f"{label} = {key(label)}" for label in arms)
    text = f"Setup: {setup}. Files by content hash: {files}.\n\n{report}\n"
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"{args.tool}-{'-vs-'.join(arms)}.md").write_text(text)
    print(text)
    if failed:
        sys.exit(f"{failed} runs failed; run the same command again to retry them.")


if __name__ == "__main__":
    main()
