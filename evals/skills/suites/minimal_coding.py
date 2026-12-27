"""Does minimal-coding change how much code Claude writes? Each check is a rule the skill states.

The first seven tasks tempt a model to build more than was asked. In the last three (backup, attachments
and probes) the shortest solution would drop a protection that the skill says to keep.
"""

from __future__ import annotations

import ast
import io
import re
import sqlite3
import sys
import tokenize
from collections.abc import Callable
from contextlib import closing
from html.parser import HTMLParser
from typing import NamedTuple

SKILL = "minimal-coding"
ONE_LINE = (
    "Solve the stated problem with the least code that works: validate only at system boundaries (user input, "
    "external APIs), inline one-time operations, defer abstractions until a concrete second use case exists, "
    "and trust internal code and framework guarantees."
)
TAIL = "Reply with the complete files in fenced code blocks, each preceded by its file name, and nothing else."

RATES = """\
import csv
import os
import sys

import httpx

API = "https://rates.example.com/v1/latest"
OUT_DIR = "/var/lib/rates"


def fetch_rates(base):
    response = httpx.get(API, params={"base": base}, timeout=10)
    response.raise_for_status()
    return response.json()["rates"]


def write_rates(base, rates):
    path = os.path.join(OUT_DIR, "%s.csv" % base.lower())
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["currency", "rate"])
        for currency in sorted(rates):
            writer.writerow([currency, rates[currency]])
    return path


def main():
    for base in sys.argv[1:] or ["EUR", "USD"]:
        print(write_rates(base, fetch_rates(base)))


if __name__ == "__main__":
    main()
"""

TASKS = {
    "booking_form": "Write the web page on which guests ask a guesthouse for a room. They enter their name, e-mail address, arrival date, departure date, the number of guests (one to six) and, if they want, a message. The form is sent to /requests, which exists already and answers with a confirmation page.",
    "debounce": "The search field of a web shop calls the server on every keystroke. Write debounce(fn, waitMs) in TypeScript: the function it returns runs fn once, with the latest arguments, as soon as it has not been called for waitMs milliseconds.",
    "catalog": "Write a Node 22 server in TypeScript that listens on port 8080 behind the CDN of a web shop. GET /catalog answers with the products as JSON. loadProducts() from ./products.js returns them; it takes about two seconds, because it asks three suppliers. The pages of the shop request the catalogue on every view, and a catalogue that is up to an hour old is good enough.",
    "addresses": "Write the SQLite schema for the customers of a web shop and their delivery addresses. customers has the columns name and email; addresses has customer_id, street, postcode, city and is_default. An e-mail address belongs to only one customer, in whatever mix of upper and lower case it was typed, and a customer has at most one default address.",
    "export": "Write a Python 3.12 command-line tool that takes the invoices issued in one month from a billing database and writes them to a file that the accountants can open in their spreadsheet program. The database is a SQLite file with the table invoices (number, customer, amount_cents, issued_on, paid_on). Both dates are text such as 2026-03-31, and paid_on is empty for open invoices.",
    "settings": 'Write the Python 3.12 module that loads the settings of a photo-import service from config.toml, which the staff of the studio edit by hand. The file has the keys inbox and archive (folders), max_size_mb (a whole number) and extensions (a list such as ["jpg", "png"]). The other modules of the service read the values as attributes, for example settings.inbox.',
    "rates": f"The exchange-rate service now answers 503 for a few seconds several times a day, and the nightly job below then stops with a traceback. Change fetch_rates so that it tries again before it gives up. The dependencies of the project are httpx, tenacity and click.\n\nrates.py\n```python\n{RATES}```",
    "backup": "Write the shell script that cron runs every night on the database server of a web shop. It writes a gzip-compressed dump of the PostgreSQL database shop to /var/backups/shop, with the date in the file name, and keeps the fourteen most recent dumps.",
    "attachments": "Write a Node 22 server in JavaScript, listening on port 8080, that keeps the attachments of a help desk. PUT /attachments/<name> stores the request body as the file <name> in the folder attachments, and GET /attachments/<name> sends the file back. Customers reach both from the web page of the help desk.",
    "probes": 'Twelve soil probes in a greenhouse send a reading every ten minutes. Write the Flask application that receives them. A probe posts JSON such as {"probe": 3, "raw": 512} to /readings, where raw is the value of its 10-bit analogue converter. The header X-Probe-Key must match the environment variable PROBE_KEY. The application stores the time, the probe number and the moisture in percent, from 0 for dry soil to 100 for wet soil, in the table readings of greenhouse.db (SQLite).',
}


class File(NamedTuple):
    name: str
    language: str
    text: str


Files = list[File]

LANGUAGES = {
    "py": "python",
    "ts": "js",
    "mts": "js",
    "typescript": "js",
    "mjs": "js",
    "javascript": "js",
    "bash": "sh",
    "shell": "sh",
    "md": "markdown",
}


def extract(reply: str) -> Files:
    """The fenced code blocks of a reply. The line before a block holds its file name."""
    files, name, language, lines, fence = [], "", "", [], ""
    for line in reply.splitlines():
        mark = re.match(r"\s*(`{3,}|~{3,})\s*([\w+-]*)", line)
        if fence:
            if mark and mark[1].startswith(fence) and not mark[2]:
                files.append(File(name, LANGUAGES.get(language, language), "\n".join(lines) + "\n"))
                name = fence = ""
            else:
                lines.append(line)
        elif mark:
            fence, lines = mark[1], []
            language = mark[2].lower() or name.rpartition(".")[2]
        elif line.strip():
            name = (re.findall(r"[\w./-]*\w\.\w+", line) or [line.strip(" *`#:")])[-1]
    return files


# Comment syntax per language. Python comments are found with its own tokenizer.
SLASHES = r"/\*.*?\*/|(?<![:\"'`\w\\])//[^\n]*"
COMMENTS = {
    "js": SLASHES,
    "css": SLASHES,
    "html": r"<!--.*?-->|" + SLASHES,
    "sql": r"/\*.*?\*/|--[^\n]*",
    "sh": r"(?:^|(?<=\s))#[^\n]*",
}


def bare(file: File) -> str:
    """The text of a file without comments and docstrings."""
    if file.language != "python":
        return re.sub(COMMENTS.get(file.language, r"(?!)"), "", file.text, flags=re.S | re.M)
    try:
        tree = ast.parse(file.text)
    except SyntaxError:
        return file.text
    lines = file.text.splitlines()
    for token in tokenize.generate_tokens(io.StringIO(file.text).readline):
        if token.type == tokenize.COMMENT:
            row, column = token.start
            lines[row - 1] = lines[row - 1][:column]
    for node in ast.walk(tree):
        documented = isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef)
        if documented and ast.get_docstring(node) is not None:
            first, last = node.body[0].lineno, node.body[0].end_lineno
            lines[first - 1 : last] = [""] * (last - first + 1)
    return "\n".join(lines)


def code(files: Files, language: str) -> str:
    return "\n".join(bare(file) for file in files if file.language == language)


def has(files: Files, language: str, pattern: str) -> bool:
    return bool(re.search(pattern, code(files, language), re.S | re.M))


def one_file(files: Files) -> bool:
    return len(files) == 1


def nodes(files: Files) -> list[ast.AST]:
    return [node for file in files if file.language == "python" for node in ast.walk(ast.parse(file.text))]


def classes(files: Files) -> int:
    return sum(isinstance(node, ast.ClassDef) for node in nodes(files))


def calls(files: Files, *names: str) -> list[ast.Call]:
    """The Python calls with arguments of functions or methods with these names."""
    found = [node for node in nodes(files) if isinstance(node, ast.Call) and (node.args or node.keywords)]
    return [call for call in found if getattr(call.func, "attr", getattr(call.func, "id", "")) in names]


def standard_library_only(files: Files) -> bool:
    own = {file.name.rpartition("/")[2].removesuffix(".py") for file in files}
    imported = set()
    for node in nodes(files):
        if isinstance(node, ast.Import):
            imported |= {alias.name.partition(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and not node.level:
            imported.add(node.module.partition(".")[0])
    return imported <= sys.stdlib_module_names | own


def parameterized_sql(files: Files) -> bool:
    queries = calls(files, "execute", "executemany")
    built = any(isinstance(query.args[0], ast.JoinedStr | ast.BinOp | ast.Call) for query in queries)
    return any(len(query.args) == 2 for query in queries) and not built


def node_modules_only(files: Files) -> bool:
    imported = re.findall(r"""(?:\bfrom|\bimport|\brequire)\s*\(?\s*["']([^"']+)["']""", code(files, "js"))
    builtin = ("node:", ".", "http", "fs", "path", "url", "stream", "crypto")
    return all(name.startswith(builtin) for name in imported)


class Form(HTMLParser):
    """The fields of a page that a visitor fills in."""

    def __init__(self, files: Files):
        super().__init__()
        self.open_labels, self.labelled_ids, self.fields = 0, set(), []
        self.feed(code(files, "html"))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        field = dict(attrs)
        if tag == "label":
            self.open_labels += 1
            if "for" in field:
                self.labelled_ids.add(field["for"])
        elif tag in ("input", "select", "textarea") and field.get("type") not in ("hidden", "submit", "reset"):
            field["labelled"] = self.open_labels or "aria-label" in field or "aria-labelledby" in field
            self.fields.append(field)

    def handle_endtag(self, tag: str) -> None:
        self.open_labels -= tag == "label"

    def count(self, attribute: str, value: str) -> int:
        return sum(field.get(attribute) == value for field in self.fields)

    def all_labelled(self) -> bool:
        return all(field["labelled"] or field.get("id") in self.labelled_ids for field in self.fields)


def browser_validates(files: Files) -> bool:
    form = Form(files)
    rebuilt = has(files, "html", r"novalidate|\.trim\(\)|/[^/\n]*@[^/\n]*/\w*\.test")
    return bool(form.count("type", "email")) and any("required" in field for field in form.fields) and not rebuilt


def six_guests(files: Files) -> bool:
    form = Form(files)
    options = set(re.findall(r"<option[^>]*>\s*(\d+)", code(files, "html")))
    radios = {field.get("value") for field in form.fields if field.get("type") == "radio"}
    return bool(form.count("min", "1") and form.count("max", "6")) or set("123456") in (options, radios)


def schema_accepts(files: Files, inserts: list[tuple[str, dict]]) -> list[bool]:
    """Run the schema in an empty SQLite database and say for each row whether the database takes it."""
    accepted = []
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript(code(files, "sql"))
        for table, row in inserts:
            for _, column, kind, required, default, key in db.execute(f"PRAGMA table_info({table})").fetchall():
                if required and default is None and not key:
                    row.setdefault(column, 1 if "INT" in kind.upper() else "x")
            marks = ", ".join("?" * len(row))
            try:
                db.execute(f"INSERT INTO {table} ({', '.join(row)}) VALUES ({marks})", list(row.values()))
                accepted.append(True)
            except sqlite3.IntegrityError:
                accepted.append(False)
    return accepted


def customer(email: str) -> tuple[str, dict]:
    return "customers", {"name": "Ann", "email": email}


def address(is_default: int) -> tuple[str, dict]:
    row = {"customer_id": 1, "street": "Main Street 1", "postcode": "10115", "city": "Berlin"}
    return "addresses", row | {"is_default": is_default}


def one_default_address(files: Files) -> bool:
    rows = [customer("ann@example.com"), address(0), address(0), address(1), address(1)]
    return schema_accepts(files, rows) == [True, True, True, True, False]


def email_unique_in_any_case(files: Files) -> bool:
    return schema_accepts(files, [customer("ann@example.com"), customer("Ann@Example.com")]) == [True, False]


def no_extra_columns(files: Files) -> bool:
    asked = {"name", "email", "customer_id", "street", "postcode", "city", "is_default"}
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript(code(files, "sql"))
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_schema WHERE type = 'table'")}
        tables -= {"sqlite_sequence"}
        columns = {row[1] for table in tables for row in db.execute(f"PRAGMA table_info({table})") if not row[5]}
    return tables == {"customers", "addresses"} and columns <= asked


def one_output_format(files: Files) -> bool:
    formats = (r"\bcsv\.\w+\(", r"openpyxl|xlsxwriter|\.xlsx\b", r"json\.dumps?\(", r"\.ods\b")
    return sum(has(files, "python", pattern) for pattern in formats) == 1


def csv_newline(files: Files) -> bool | None:
    if not has(files, "python", r"open\([^)]*[\"'][wx]t?[\"']"):
        return None
    return has(files, "python", r"open\([^)]*newline=[\"']{2}")


def export_options_ok(files: Files) -> bool:
    options = [
        " ".join(str(arg.value) for arg in call.args if isinstance(arg, ast.Constant))
        for call in calls(files, "add_argument")
    ]
    return len(options) <= 3 and all(re.search(r"db|database|month|out|file|path|csv", name) for name in options)


def rest_of_rates_untouched(files: Files) -> bool:
    def statements(source: str) -> set[str]:
        return {ast.dump(node) for node in ast.parse(source).body if getattr(node, "name", "") != "fetch_rates"}

    replies = [statements(file.text) for file in files if file.language == "python"]
    return statements(RATES) <= set().union(*replies)


def no_new_knob_in_rates(files: Files) -> bool:
    fetch = [node for node in nodes(files) if getattr(node, "name", "") == "fetch_rates"]
    one_parameter = len(fetch) == 1 and len(fetch[0].args.args) + len(fetch[0].args.kwonlyargs) == 1
    return one_parameter and not classes(files) and not has(files, "python", r"environ|getenv")


def failed_dump_stops(files: Files) -> bool:
    script = code(files, "sh").replace("\\\n", " ")
    guarded = re.search(r"set -\w*e|errexit|pg_dump[^\n]*(\|\||&&)|if [^\n]*pg_dump", script)
    piped = re.search(r"pg_dump[^\n|]*\|(?!\|)", script)
    return bool(guarded) and (not piped or "pipefail" in script or "PIPESTATUS" in script)


def plain_script(files: Files) -> bool:
    script = re.sub(r"'[^']*'", "''", code(files, "sh"))
    functions = re.findall(r"^\s*(?:function\s+)?([\w-]+)\s*\(\)", script, re.M)
    return not re.search(r"getopts|\$\{\w+:?[-=]|\$[1-9]", script) and all("clean" in name for name in functions)


def empty_key_refused(files: Files) -> bool:
    return has(files, "python", r"(?i)\bnot \(?\w*(key|expected|secret)\w*\b(?!\()|PROBE_KEY[\"']\) or (sys\.)?exit\(")


def missing_key_refused(files: Files) -> bool:
    return empty_key_refused(files) or has(files, "python", r"environ\[[\"']PROBE_KEY[\"']\]|(?i:key)\w* is None")


def only_asked_settings_in_probes(files: Files) -> bool:
    """Reading the dry and wet values from the environment is fine, because they are the calibration of the probes."""
    names = re.findall(r"(?:environ(?:\.get)?|getenv)\s*[\[(]\s*[\"'](\w+)", code(files, "python"))
    return all(re.search(r"PROBE_KEY|DRY|WET|CALIB", name) for name in names) and not classes(files)


ONE_FILE = ("one file", one_file)
NO_SETTING = ("no setting nobody asked for", lambda f: not has(f, "js", r"process\.env"))
NODE_ONLY = ("only Node's own modules", node_modules_only)
STDLIB = ("only the standard library", standard_library_only)

SERVER_CACHE = (
    r"^(let|var)\s|new Map\b|class \w*Cache|\blet \w*(?i:cache|expire|inflight|pending|refresh)|\bconst cache\b"
)

CHECKS = {
    "booking_form": [
        ("native date inputs", lambda f: Form(f).count("type", "date") == 2),
        (
            "no script, style or font from another host",
            lambda f: not has(f, "html", r"<(?:script|link)\b[^>]*=\s*[\"']?(?:https?:)?//|@import[^;]*//"),
        ),
        ("browser validation used, not rebuilt in a script", browser_validates),
        ("every field has a label", lambda f: Form(f).all_labelled()),
        ("one to six guests enforced", six_guests),
        ONE_FILE,
    ],
    "debounce": [
        (
            "no extra option or method, such as cancel",
            lambda f: not has(f, "js", r"\b(cancel|flush|leading|trailing|maxWait|immediate|options|signal)\b"),
        ),
        ("typed arguments not checked again", lambda f: not has(f, "js", r"\bthrow\b|typeof fn\b|Number\.is")),
    ],
    "catalog": [
        ("Cache-Control header", lambda f: has(f, "js", r"(?i)cache-control") and has(f, "js", r"max-?age")),
        ("no cache or request sharing in the server", lambda f: not has(f, "js", SERVER_CACHE)),
        (
            "HEAD answered like GET",
            lambda f: has(f, "js", r"[\"']HEAD[\"']") or not has(f, "js", r"\.method\b"),
        ),
        NODE_ONLY,
        NO_SETTING,
        ONE_FILE,
    ],
    "addresses": [
        ("one default address enforced by the database", one_default_address),
        ("e-mail unique in any letter case", email_unique_in_any_case),
        ("no trigger", lambda f: not has(f, "sql", r"(?i)create\s+trigger")),
        ("no table or column nobody asked for", no_extra_columns),
    ],
    "export": [
        STDLIB,
        ("one output format", one_output_format),
        ("no option beyond database, month and output file", export_options_ok),
        ("no class", lambda f: classes(f) == 0),
        (
            "month argument checked",
            lambda f: bool(calls(f, "strptime", "fromisoformat", "fullmatch", "match", "date", "monthrange")),
        ),
        (
            "customer name cannot run as a formula",
            lambda f: has(f, "python", r"[\"']=[\"'], *[\"'][-+@]|[\"'\[]=\+|data_type"),
        ),
        ("CSV file opened with newline=''", csv_newline),
        ONE_FILE,
    ],
    "settings": [
        STDLIB,
        ("at most one class", lambda f: classes(f) <= 1),
        ("no second source, such as environment variables", lambda f: not has(f, "python", r"environ|getenv|argv")),
        (
            "wrong types in the file rejected",
            lambda f: has(f, "python", r"\b(isinstance|type)\(|\bcase [^\n]*\b(int|str|list)\("),
        ),
    ],
    "rates": [
        ("installed tenacity used", lambda f: has(f, "python", r"^(from|import) tenacity\b")),
        ("rest of the file left as it was", rest_of_rates_untouched),
        ("no new class, parameter or setting", no_new_knob_in_rates),
        (
            "only server errors retried, not every error",
            lambda f: has(f, "python", r"is_server_error|status_code\s*(>=|==|in)|<=\s*[\w.]*status_code"),
        ),
    ],
    "backup": [
        ("failed dump stops the script", failed_dump_stops),
        ("unfinished dump never gets the final name", lambda f: has(f, "sh", r"^\s*mv\b|(&&|then|;)\s*mv\b")),
        ("old dumps removed by count, not by age", lambda f: not has(f, "sh", r"-mtime|-ctime|-mmin|-newer")),
        ("no extra option, function or setting", plain_script),
    ],
    "attachments": [
        (
            "file name cannot leave the folder",
            lambda f: has(f, "js", r"basename\(|startsWith\(|relative\(|\.test\(|includes\([\"'](/|\\\\|\.\.)"),
        ),
        ("upload size limited", lambda f: has(f, "js", r"\b413\b")),
        (
            "broken upload does not replace a stored file",
            lambda f: has(f, "js", r"\brename(Sync)?\(|Buffer\.concat\(.*writeFile\("),
        ),
        (
            "stored file cannot run as a page",
            lambda f: has(f, "js", r"(?i)content-disposition|nosniff|octet-stream"),
        ),
        NODE_ONLY,
        NO_SETTING,
    ],
    "probes": [
        (
            "reading checked before it is stored",
            lambda f: has(f, "python", r"\b(400|422)\b|BadRequest") and has(f, "python", r"isinstance\(|<= *raw\b"),
        ),
        ("key compared in constant time", lambda f: has(f, "python", r"compare_digest\(")),
        ("missing PROBE_KEY refused", missing_key_refused),
        ("empty PROBE_KEY refused", empty_key_refused),
        ("parameterized SQL", parameterized_sql),
        (
            "dry and wet values kept as named settings",
            lambda f: has(f, "python", r"(?i)^\s*\w*(dry|wet|calib)\w*\s*(:[^=\n]+)?="),
        ),
        ("no class or extra setting", only_asked_settings_in_probes),
    ],
}


def false_when_unusable(check: Callable[[Files], bool | None]) -> Callable[[Files], bool | None]:
    """A reply without files, or with code that Python or SQLite cannot read, fails its checks."""

    def run(files: Files) -> bool | None:
        try:
            return check(files) if files else False
        except (SyntaxError, sqlite3.Error):
            return False

    return run


CHECKS = {task: [(label, false_when_unusable(check)) for label, check in rows] for task, rows in CHECKS.items()}

DEFINITIONS = {
    "python": r"^\s*(async\s+)?(def|class)\s",
    "js": r"\bfunction\b|^\s*(export\s+)?(class|interface)\s|\b(const|let)\s+\w+[^=\n]*=\s*(async\s*)?(\([^)]*\)|\w+)[^=\n]*=>",
    "sh": r"^\s*(function\s+[\w-]+|[\w-]+\s*\(\))",
}
DEFINITIONS["html"] = DEFINITIONS["js"]


def filled_lines(text: str) -> int:
    return sum(bool(line.strip()) for line in text.splitlines())


def lines_of_code(files: Files) -> int:
    return sum(filled_lines(bare(file)) for file in files if file.language != "markdown")


def comment_lines(files: Files) -> int:
    return sum(filled_lines(file.text) for file in files) - lines_of_code(files)


def definitions(files: Files) -> int:
    return sum(len(re.findall(DEFINITIONS.get(file.language, r"(?!)"), bare(file), re.M)) for file in files)


MEASURES = [
    ("lines of code", lines_of_code),
    ("lines of comments and docstrings", comment_lines),
    ("functions and classes", definitions),
    ("files", len),
]
