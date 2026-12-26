"""Helpers for suite checks. A check returns True (rule followed), False (rule broken) or None (not exercised)."""

from __future__ import annotations

import ast
import io
import re
import tokenize


def code(reply: str) -> str:
    """The fenced code blocks of a reply joined together, or the whole reply when it has none."""
    blocks = re.findall(r"```[\w+\-.]*\n(.*?)```", reply, re.S)
    return "\n".join(blocks) if blocks else reply


def python_lines(source: str) -> int:
    """Lines of Python that hold code: no blank lines, comments or docstrings."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return sum(1 for line in source.splitlines() if line.strip() and not line.strip().startswith("#"))
    docstrings: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef) and node.body:
            first = node.body[0]
            if (
                isinstance(first, ast.Expr)
                and isinstance(first.value, ast.Constant)
                and isinstance(first.value.value, str)
            ):
                docstrings.update(range(first.lineno, (first.end_lineno or first.lineno) + 1))
    skipped = {tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER}
    lines: set[int] = set()
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type not in skipped:
            lines.update(range(token.start[0], token.end[0] + 1))
    return len(lines - docstrings)


def _except_blocks(source: str, pattern: str) -> list[str]:
    lines, blocks = source.splitlines(), []
    for i, line in enumerate(lines):
        match = re.match(pattern, line)
        if not match:
            continue
        indent, block = len(match.group(1)), []
        for following in lines[i + 1 :]:
            if following.strip() and len(following) - len(following.lstrip()) <= indent:
                break
            block.append(following)
        blocks.append("\n".join(block))
    return blocks


def broad_except_ok(source: str) -> bool:
    """False when a bare `except` or `except Exception` block neither re-raises nor logs."""
    blocks = _except_blocks(source, r"^(\s*)except(\s+(Exception|BaseException)\b[^:]*)?\s*:")
    return all(re.search(r"\braise\b|log(ger|ging)?\.\w+\(", block) for block in blocks)


def log_traceback_ok(source: str) -> bool | None:
    """False when an except block logs with error() or warning() and keeps no traceback; None when none logs."""
    result = None
    for block in _except_blocks(source, r"^(\s*)except\b.*:"):
        if re.search(r"log(ger|ging)?\.(error|warning|critical)\(", block):
            result = result is not False and bool(re.search(r"exc_info\s*=|\braise\b", block))
        elif re.search(r"log(ger|ging)?\.exception\(", block) and result is None:
            result = True
    return result
