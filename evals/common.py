"""Helpers shared by the eval runners: one Claude Code call, and a pool that caches results."""

from __future__ import annotations

import json
import os
import subprocess
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "out"

# A clean environment keeps the calling session's own Claude Code variables out of the run.
ENV = {k: os.environ[k] for k in ("HOME", "PATH", "CLAUDE_CONFIG_DIR") if k in os.environ}
ENV["TERM"] = "dumb"


def claude(prompt: str, *, cwd: Path, model: str, effort: str, args: Iterable[str] = (), timeout: int = 1200) -> dict:
    """Run `claude -p` once and return its JSON result."""
    cmd = ["claude", "-p", prompt, "--model", model, "--effort", effort]
    cmd += ["--no-session-persistence", "--output-format", "json", *args]
    done = subprocess.run(
        cmd, cwd=cwd, env=ENV, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL
    )
    try:
        result = json.loads(done.stdout)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"claude exited {done.returncode}: {done.stderr[-500:]}") from e
    if result.get("is_error"):
        raise RuntimeError(f"claude reported an error: {str(result.get('result'))[:300]}")
    return result


def run_cached(jobs: Iterable[tuple[Path, Callable[[], dict]]], workers: int) -> int:
    """Run each job whose result file does not exist yet and save its dict as JSON.

    Returns the number of jobs that failed. A failed job leaves no file, so the next run retries it.
    """

    def one(job: tuple[Path, Callable[[], dict]]) -> bool:
        path, call = job
        if path.exists():
            return True
        try:
            result = call()
        except (RuntimeError, subprocess.TimeoutExpired, OSError) as e:
            print(f"FAILED {path.stem}: {e}", flush=True)
            return False
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(result, indent=1))
        print(f"done {path.stem}", flush=True)
        return True

    with ThreadPoolExecutor(max_workers=workers) as pool:
        return sum(not ok for ok in pool.map(one, list(jobs)))


def share(values: list[bool | None]) -> str:
    """Format checks as passed/exercised; None means the output never exercised the rule."""
    counted = [v for v in values if v is not None]
    return f"{sum(counted)}/{len(counted)}" if counted else "n/a"


def table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)
