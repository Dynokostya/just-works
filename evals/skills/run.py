"""Compare what Claude writes with a skill, without it, and with a one-line instruction.

A suite in `suites/` names a skill, a one-line instruction, tasks and checks. Each run is one
`claude -p` call in safe mode with no tools, so no CLAUDE.md, hook or installed skill takes part.
The arm decides what stands before the task:

    base          nothing
    line          the suite's one-line instruction
    skill         the body of the skill's SKILL.md from .claude/skills
    name=folder   the body of the skill's SKILL.md from another skills folder, under that name

    python3 evals/skills/run.py python_coding
    python3 evals/skills/run.py python_coding --arms base,skill,before=/tmp/skills-before

A reply is cached under a hash of its prompt, so an edited skill or task gets new runs. The model
sees today's date: give a task explicit dates where its answer depends on them.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import re
import shutil
import statistics
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import OUT, ROOT, claude, run_cached, share, table  # noqa: E402

RESULTS = Path(__file__).resolve().parent / "results"


def skill_body(folder: Path, skill: str) -> str:
    text = (folder / skill / "SKILL.md").read_text()
    return re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S).strip()


def prompt(suite, arm: str, folders: dict[str, Path], task: str) -> str:
    request = f"{suite.TASKS[task]}\n\n{suite.TAIL}"
    if arm == "base":
        return request
    if arm == "line":
        return f"{suite.ONE_LINE}\n\n{request}"
    body = skill_body(folders[arm], suite.SKILL)
    return f'<skill name="{suite.SKILL}">\n{body}\n</skill>\n\nThe skill above is loaded for this task.\n\n{request}'


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("suite", help="module name in suites/, such as python_coding")
    parser.add_argument("--arms", default="base,line,skill")
    parser.add_argument("--samples", type=int, default=2)
    parser.add_argument("--model", default="opus")
    parser.add_argument("--effort", default="xhigh")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--tasks", help="comma-separated task names; default all")
    args = parser.parse_args()

    suite = importlib.import_module(f"suites.{args.suite}")
    folders, arms = {}, []
    for spec in args.arms.split(","):
        name, _, folder = spec.partition("=")
        arms.append(name)
        if name not in ("base", "line"):
            folders[name] = Path(folder).resolve() if folder else ROOT / ".claude" / "skills"
    tasks = args.tasks.split(",") if args.tasks else list(suite.TASKS)
    empty = Path(tempfile.mkdtemp(prefix="jw-eval-"))

    prompts = {(task, arm): prompt(suite, arm, folders, task) for task in tasks for arm in arms}

    def result_path(task: str, arm: str, n: int) -> Path:
        digest = hashlib.sha256(prompts[task, arm].encode()).hexdigest()[:8]
        return OUT / "skills" / args.suite / f"{task}.{digest}.{args.model}-{args.effort}.{n}.json"

    def call(task: str, arm: str) -> dict:
        flags = ["--safe-mode", "--tools", ""]
        done = claude(prompts[task, arm], cwd=empty, model=args.model, effort=args.effort, args=flags)
        models = sorted(done.get("modelUsage") or {})
        return {"reply": done.get("result") or "", "cost": done.get("total_cost_usd") or 0, "models": models}

    jobs = [
        (result_path(task, arm, n), lambda task=task, arm=arm: call(task, arm))
        for n in range(1, args.samples + 1)
        for task in tasks
        for arm in arms
    ]
    failed = run_cached(jobs, args.workers)
    shutil.rmtree(empty, ignore_errors=True)

    replies: dict[tuple[str, str], list[str]] = {}
    cost = 0.0
    for task in tasks:
        for arm in arms:
            paths = [p for n in range(1, args.samples + 1) if (p := result_path(task, arm, n)).exists()]
            loaded = [json.loads(p.read_text()) for p in paths]
            replies[task, arm] = [suite.extract(r["reply"]) for r in loaded]
            cost += sum(r["cost"] for r in loaded)

    rows, totals = [], {arm: [] for arm in arms}
    by_label: dict[str, dict[str, list[bool | None]]] = {}
    for task in tasks:
        for label, check in suite.CHECKS.get(task, []) + suite.CHECKS.get("*", []):
            row = [task, label]
            for arm in arms:
                results = [check(text) for text in replies[task, arm]]
                totals[arm] += results
                by_label.setdefault(label, {a: [] for a in arms})[arm] += results
                row.append(share(results))
            rows.append(row)
    rows.append(["all tasks", "all checks"] + [share(totals[arm]) for arm in arms])
    repeated = [label for task in tasks for label, _ in suite.CHECKS.get(task, [])]
    repeated = [label for label in by_label if repeated.count(label) > 1 or "*" in suite.CHECKS]
    summed = [[label] + [share(by_label[label][arm]) for arm in arms] for label in repeated]

    measures = []
    for label, measure in getattr(suite, "MEASURES", []):
        row = [label]
        for arm in arms:
            per_task = [statistics.mean(measure(t) for t in replies[task, arm]) for task in tasks if replies[task, arm]]
            row.append(f"{statistics.mean(per_task):.1f}" if per_task else "n/a")
        measures.append(row)

    setup = f"skill {suite.SKILL}, model {args.model}, effort {args.effort}, {args.samples} runs per cell"
    text = f"Setup: {setup}. The runs cost ${cost:.2f} at list price.\n\n"
    versions = {
        arm: hashlib.sha256(skill_body(folder, suite.SKILL).encode()).hexdigest()[:8] for arm, folder in folders.items()
    }
    text += (
        "Skill text by content hash: " + ", ".join(f"{arm} = {digest}" for arm, digest in versions.items()) + ".\n\n"
    )
    text += f'One-line instruction: "{suite.ONE_LINE}"\n\n'
    text += "Checks passed out of the runs that exercised the rule:\n\n"
    text += table(["task", "check", *arms], rows) + "\n"
    if summed:
        text += "\nChecks that several tasks share, summed over the tasks:\n\n" + table(["check", *arms], summed) + "\n"
    if measures:
        text += "\nMean per task:\n\n" + table(["measure", *arms], measures) + "\n"
    print(text)
    if args.tasks:
        print("Not saved: the table covers only the tasks given with --tasks.")
    else:
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / f"{args.suite}.md").write_text(text)
    if failed:
        sys.exit(f"{failed} runs failed; run the same command again to retry them.")


if __name__ == "__main__":
    main()
