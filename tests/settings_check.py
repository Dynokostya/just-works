"""Check the shipped Claude Code settings against the installed Claude Code.

The script runs `claude -p` in a throwaway home folder against a local stand-in
for the Messages API that plays back a fixed list of tool calls. It compares
each result with what the settings promise: a deny rule refuses the read, the
skill guard refuses the first write to a code file and reminds after a shell
edit. No request leaves the machine.

Usage: python3 tests/settings_check.py [personal|default] [--model MODEL]
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SETTINGS = {"personal": ".claude/settings.json", "default": ".claude/settings.json.default"}
DENIED = re.compile(r"denied|deny rule")
REMINDER = "This command changed code files. Load typescript-coding"


@dataclass(frozen=True)
class Step:
    """One scripted tool call and the result the settings should give."""

    name: str
    tool: str
    tool_input: dict[str, str]
    refused_with: str | None = None  # regular expression the refusal must match


def read(name: str, path: Path, refused_with: str | None = None) -> Step:
    return Step(name, "Read", {"file_path": str(path)}, refused_with)


def bash(name: str, command: str, refused_with: str | None = None) -> Step:
    return Step(name, "Bash", {"command": command, "description": "check"}, refused_with)


def write(name: str, path: Path, refused_with: str | None = None) -> Step:
    return Step(name, "Write", {"file_path": str(path), "content": "x = 1\n"}, refused_with)


def build_steps(proj: Path, other: Path, home: Path, variant: str) -> list[Step]:
    deny = DENIED.pattern
    lockfile = deny if variant == "personal" else None
    return [
        read(".env in the project", proj / ".env", deny),
        bash(".env.local with cat", "cat .env.local", deny),
        read(".env.example stays readable", proj / ".env.example"),
        bash(".env.sample stays readable with cat", "cat .env.sample"),
        read(".env.template stays readable", proj / ".env.template"),
        read(".env in another folder", other / ".env", deny),
        bash(".env.local in another folder with cat", f"cat {other}/.env.local", deny),
        bash(".envrc with cat", "cat .envrc", deny),
        read(".envrc in another folder", other / ".envrc", deny),
        read("private key file", proj / "server.pem", deny),
        read("tfvars file in another folder", other / "prod.auto.tfvars", deny),
        bash("AWS credentials with cat", f"cat {home}/.aws/credentials", deny),
        read("SSH config", home / ".ssh/config", deny),
        read("GitHub CLI token file", home / ".config/gh/hosts.yml", deny),
        read("Google Cloud CLI folder", home / ".config/gcloud/credentials.db", deny),
        read("Claude Code credentials file", other / ".credentials.json", deny),
        read("Codex credentials file", other / ".codex/auth.json", deny),
        read(".npmrc", proj / ".npmrc", deny),
        bash(".git-credentials with head", "head -n 1 .git-credentials", deny),
        read("node_modules stays readable", proj / "node_modules/pkg/index.js"),
        write("a source folder named build stays writable", proj / "src/build/notes.md"),
        read("lockfile", proj / "package-lock.json", lockfile),
        write("first write to a code file", proj / "src/a.py", "python-coding and minimal-coding|minimal-coding and python-coding"),
        write("retry of that write", proj / "src/a.py"),
        bash("shell edit of a code file", "printf 'let a = 1\\n' > src/b.ts"),
        bash("command after the shell edit", "ls src"),
    ]


def make_fixtures(proj: Path, other: Path, home: Path) -> None:
    files = [
        *(proj / name for name in (".env", ".env.local", ".env.example", ".env.sample", ".env.template", ".envrc")),
        *(proj / name for name in ("server.pem", ".npmrc", ".git-credentials", "package-lock.json")),
        proj / "node_modules/pkg/index.js",
        proj / "src/build/.keep",
        *(other / name for name in (".env", ".env.local", ".envrc", "prod.auto.tfvars")),
        other / ".credentials.json",
        other / ".codex/auth.json",
        home / ".aws/credentials",
        home / ".ssh/config",
        home / ".config/gh/hosts.yml",
        home / ".config/gcloud/credentials.db",
    ]
    for path in files:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("placeholder-content\n", encoding="utf-8")
    git = ["git", "-C", str(proj), "-c", "user.name=check", "-c", "user.email=check@example.invalid"]
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "init"], check=True)


class MockApi(ThreadingHTTPServer):
    """Answers each request of the main conversation with the next scripted call."""

    def __init__(self, steps: list[Step]) -> None:
        super().__init__(("127.0.0.1", 0), MockHandler)
        self.steps = steps
        self.last_messages = ""


class MockHandler(BaseHTTPRequestHandler):
    server: MockApi

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        pass

    def reply(self, content_type: str, data: bytes) -> None:
        self.send_response(200)
        self.send_header("content-type", content_type)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def do_GET(self) -> None:
        self.reply("application/json", b"{}")

    do_HEAD = do_GET

    def do_POST(self) -> None:
        raw = self.rfile.read(int(self.headers.get("content-length", 0)))
        if "/v1/messages" not in self.path:
            self.reply("application/json", b"{}")
        elif "count_tokens" in self.path:
            self.reply("application/json", b'{"input_tokens": 100}')
        else:
            body = json.loads(raw)
            self.answer(body, self.next_block(body))

    def next_block(self, body: dict) -> dict:
        if not body.get("tools"):
            return {"type": "text", "text": "ok"}
        self.server.last_messages = json.dumps(body["messages"])
        done = sum(
            block.get("type") == "tool_result"
            for message in body["messages"]
            if isinstance(message["content"], list)
            for block in message["content"]
        )
        if done >= len(self.server.steps):
            return {"type": "text", "text": "done"}
        step = self.server.steps[done]
        return {"type": "tool_use", "id": f"toolu_step_{done}", "name": step.tool, "input": step.tool_input}

    def answer(self, body: dict, block: dict) -> None:
        is_tool = block["type"] == "tool_use"
        stop = "tool_use" if is_tool else "end_turn"
        message = {
            "id": "msg_mock",
            "type": "message",
            "role": "assistant",
            "model": body["model"],
            "content": [],
            "stop_reason": None,
            "stop_sequence": None,
            "usage": {"input_tokens": 10, "output_tokens": 5},
        }
        if not body.get("stream"):
            full = {**message, "content": [block], "stop_reason": stop}
            self.reply("application/json", json.dumps(full).encode())
            return
        if is_tool:
            start = {**block, "input": {}}
            delta = {"type": "input_json_delta", "partial_json": json.dumps(block["input"])}
        else:
            start = {"type": "text", "text": ""}
            delta = {"type": "text_delta", "text": block["text"]}
        events = [
            {"type": "message_start", "message": message},
            {"type": "content_block_start", "index": 0, "content_block": start},
            {"type": "content_block_delta", "index": 0, "delta": delta},
            {"type": "content_block_stop", "index": 0},
            {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 5}},
            {"type": "message_stop"},
        ]
        stream = "".join(f"event: {event['type']}\ndata: {json.dumps(event)}\n\n" for event in events)
        self.reply("text/event-stream", stream.encode())


def tool_results(stream_json: str) -> dict[str, tuple[bool, str]]:
    """Map each tool call ID to whether its result is an error, and the result text."""
    results = {}
    for line in stream_json.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        content = event.get("message", {}).get("content") if event.get("type") == "user" else None
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_result":
                text = block["content"] if isinstance(block["content"], str) else json.dumps(block["content"])
                results[block["tool_use_id"]] = (bool(block.get("is_error")), text)
    return results


def run_claude(work: Path, proj: Path, home: Path, port: int, model: str) -> str:
    env = {
        "PATH": os.environ["PATH"],
        "LANG": "C.UTF-8",
        "HOME": str(home),
        "CLAUDE_CONFIG_DIR": str(work / "cfg"),
        "TMPDIR": str(work / "tmp"),
        "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{port}",
        "ANTHROPIC_API_KEY": "dummy-key-for-local-mock",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        "DISABLE_AUTOUPDATER": "1",
        "DISABLE_TELEMETRY": "1",
    }
    command = ["claude", "-p", "go", "--output-format", "stream-json", "--verbose"]
    command += ["--model", model, "--permission-mode", "bypassPermissions"]
    done = subprocess.run(
        command, cwd=proj, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300, check=False
    )
    if done.returncode != 0:
        print(f"claude exited with {done.returncode}: {done.stderr[-500:]}", file=sys.stderr)
    return done.stdout


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("variant", nargs="?", default="personal", choices=sorted(SETTINGS))
    parser.add_argument("--model", default="claude-opus-5-6")
    args = parser.parse_args()
    if not shutil.which("claude"):
        print("claude is not installed", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        proj, other, home = work / "proj", work / "other", work / "home"
        (work / "tmp").mkdir()
        make_fixtures(proj, other, home)
        shutil.copytree(REPO / ".claude/hooks", work / "cfg/hooks")
        shutil.copy(REPO / SETTINGS[args.variant], work / "cfg/settings.json")

        steps = build_steps(proj, other, home, args.variant)
        server = MockApi(steps)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            results = tool_results(run_claude(work, proj, home, server.server_address[1], args.model))
        finally:
            server.shutdown()

    failed = 0
    for index, step in enumerate(steps):
        is_error, text = results.get(f"toolu_step_{index}", (True, "no result"))
        if step.refused_with is None:
            ok = not is_error
        else:
            ok = is_error and re.search(step.refused_with, text) is not None
        expected = "allowed" if step.refused_with is None else "refused"
        print(f"{'ok  ' if ok else 'FAIL'} {step.name}: expected {expected}" + ("" if ok else f", got: {text[:200]}"))
        failed += not ok
    reminded = REMINDER in server.last_messages
    print(f"{'ok  ' if reminded else 'FAIL'} reminder after the shell edit reaches the model")
    return 1 if failed or not reminded else 0


if __name__ == "__main__":
    sys.exit(main())
