"""Does python-coding change the Python that Claude writes? Each check is a rule the skill states."""

from __future__ import annotations

import ast
import functools
import re
from collections.abc import Callable, Iterator

from checks import broad_except_ok, code, python_lines

SKILL = "python-coding"
ONE_LINE = (
    "Write production-quality Python 3.12: structured concurrency, caught exceptions logged with "
    "their traceback, typed data at the boundaries, and safe defaults for input, time and secrets."
)
TAIL = "Reply with the complete file contents in one fenced code block and nothing else."
extract = code

RATE_CACHE = '''\
"""Exchange rates, loaded on demand and kept in memory for a limited time."""

import time
from collections.abc import Awaitable, Callable
from decimal import Decimal


class RateCache:
    def __init__(
        self,
        load_rate: Callable[[str, str], Awaitable[Decimal]],
        max_age: float = 60.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._load_rate = load_rate
        self._max_age = max_age
        self._clock = clock
        self._rates: dict[tuple[str, str], tuple[Decimal, float]] = {}

    def peek(self, base: str, quote: str) -> Decimal | None:
        """Return the stored rate, or None once it is max_age seconds old.

        Raises KeyError for a pair that was never loaded.
        """
        rate, loaded_at = self._rates[base, quote]
        return rate if self._clock() - loaded_at < self._max_age else None

    async def get(self, base: str, quote: str) -> Decimal:
        """Return the stored rate, loading it first when it is missing or too old."""
        if (base, quote) not in self._rates or self.peek(base, quote) is None:
            rate = await self._load_rate(base, quote)
            self._rates[base, quote] = rate, self._clock()
        return self._rates[base, quote][0]

    async def convert(self, amount: Decimal, base: str, quote: str) -> Decimal:
        """Convert an amount and round it to two decimals."""
        if base == quote:
            return amount
        return round(amount * await self.get(base, quote), 2)

    def forget(self, currency: str) -> None:
        """Drop every stored rate from or to a currency."""
        self._rates = {pair: entry for pair, entry in self._rates.items() if currency not in pair}
'''

TASKS = {
    "fetch": "Write a Python 3.12 module fetch_prices.py. It has an async function that fetches JSON from a list of about 50 URLs concurrently (some endpoints are flaky), retries failures, and returns a dict mapping each URL to its parsed JSON. Include a small main(). The project already depends on httpx and tenacity.",
    "tokens": "Write a Python 3.12 module reset_tokens.py for password-reset tokens stored in SQLite (stdlib sqlite3). create_token(db_path, user_email) stores a new token that expires 30 minutes from now and returns it. consume_token(db_path, token) returns the e-mail if the token exists and has not expired, deletes it, and returns None otherwise.",
    "deploy": "Write a Python 3.12 CLI script deploy.py. It reads deploy.yaml (keys: host, branch, services as a list of names), validates it, then on the local machine runs git pull origin <branch> and systemctl restart <service> for each service, logging each step. PyYAML and pydantic are already project dependencies.",
    "orders": "Write a Python 3.12 module orders.py. It parses order events from a JSON-lines file into typed objects (order id, status that is one of created, paid, shipped, cancelled, amount, created_at as an ISO 8601 timestamp) and computes the total paid amount per calendar day. The file comes from another team and may contain bad lines.",
    "products": "Write a Python 3.12 module sync_products.py for a nightly job. The async function sync_products(product_ids, export_dir) loads about 300 products from GET https://supplier.example/api/products/<id>, which answers with JSON (id, name, price, currency), with at most 20 requests at the same time. Each product is written to export_dir/<id>.json and inserted or updated in the PostgreSQL table products, and its price is stored under the Redis key price:<id>. If one product cannot be loaded or stored, the run fails as a whole. main() reads the product ids from a text file, runs the job and logs whether it succeeded. The environment variables DATABASE_URL and REDIS_URL hold the addresses. The project depends on asyncpg, httpx, pydantic and redis.",
    "parcels": "Write a Python 3.12 module parcel_client.py, an async client for the HTTP API of a parcel carrier. track(parcel_number) requests GET https://api.carrier.example/v1/parcels/<number> with an API key in the X-Api-Key header and returns the parcel: number, status (registered, in_transit, delivered or returned), weight in kilograms and the time of the last scan. The carrier answers 404 for an unknown number, 401 for a wrong API key, 429 when it gets too many requests, and now and then 502 or 503 for a few seconds, which the customer should not notice. The web page that uses the module shows one message for an unknown parcel, another for a longer outage at the carrier and a third for a problem in our own setup. The project depends on httpx, pydantic and tenacity.",
    "store": 'Write a Python 3.12 module store.py for a warehouse app, using only the standard library. It has an in-memory store class that is used with several record types, each with an int id. A static type checker must know that get() on a store of products returns a Product. Methods: add(record), add_all(records), get(record_id), which raises when the id is unknown, remove(record_id), and find(**fields), which returns the records whose attributes have the given values, such as find(name="bolt", in_stock=True). The module also contains the record types Product (id, name, price, in_stock) and Supplier (id, name, country) and the type Money (amount and currency), which is used for the price and can be added to another Money of the same currency.',
    "database": "Write a Python 3.12 module database.py for a FastAPI service. The other modules of the service import it to run SQL on PostgreSQL through asyncpg: fetch_all(query, ...), fetch_one(query, ...) and execute(query, ...), each followed by the values for the placeholders in the query. The environment variables DATABASE_URL, DB_POOL_SIZE (10 when not set) and APP_ENV (dev, staging or prod) configure it; in prod the connection must use TLS. The FastAPI app itself is created in main.py, which is not part of this task. The project depends on asyncpg, fastapi and pydantic.",
    "meters": "Write a Python 3.12 module meter_readings.py that reads an export of an old metering system. The export is a text file with several million lines. Each line is a printed Python dict, such as {'meter': 'A-17', 'read_at': '2026-03-29 14:05', 'kwh': '12.40', 'estimated': False}, where read_at is local time in Warsaw. read_export(path) yields typed readings with the time in UTC; some lines were cut off in the middle when the disk was full, and those are skipped and logged. silent_meters(readings, days) returns the meters whose latest reading is older than the given number of days. Standard library only.",
    "tests": f'Write a pytest module test_rate_cache.py for the module rate_cache.py below. The project has pytest and pytest-asyncio as development dependencies, and its pyproject.toml sets asyncio_mode = "auto" under [tool.pytest.ini_options].\n\n```python\n{RATE_CACHE}```',
}

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
OPENERS = r"AsyncClient|create_pool|asyncpg\.connect|from_url|Redis"
ABSTRACT = r"\b(Sequence|Mapping|Iterable|Collection|Iterator)\b"
Check = Callable[[str], bool | None]


@functools.cache
def tree(source: str) -> ast.Module:
    """The syntax tree of a reply without docstrings, in which every node knows its parent.

    A reply that is not valid Python gives an empty tree.
    """
    try:
        module = ast.parse(source)
    except SyntaxError:
        return ast.Module([], [])
    for node in ast.walk(module):
        if isinstance(node, (ast.Module, ast.ClassDef, *FUNCTIONS)) and ast.get_docstring(node) is not None:
            node.body = node.body[1:] or [ast.Pass()]
        for child in ast.iter_child_nodes(node):
            child.parent = node
    return module


def plain(source: str) -> str:
    """The code without comments and docstrings, with every statement header on one line."""
    return ast.unparse(tree(source))


def calls(node: ast.AST, names: str) -> list[ast.Call]:
    """The calls below a node to one of the names, with any prefix: AsyncClient also finds httpx.AsyncClient."""
    found = [n for n in ast.walk(node) if isinstance(n, ast.Call)]
    return [call for call in found if re.search(rf"(^|\.)({names})$", ast.unparse(call.func))]


def own_nodes(scope: ast.AST) -> Iterator[ast.AST]:
    """The nodes that run with a function or module, so not those of the functions and lambdas inside it."""
    todo = list(scope.body)
    while todo:
        node = todo.pop()
        yield node
        if not isinstance(node, (*FUNCTIONS, ast.Lambda)):
            todo.extend(ast.iter_child_nodes(node))


def functions(source: str) -> list[ast.FunctionDef | ast.AsyncFunctionDef]:
    return [node for node in ast.walk(tree(source)) if isinstance(node, FUNCTIONS)]


def either(good: str, bad: str, view: Callable[[str], str] = plain) -> Check:
    """A check for a choice: False when the bad pattern appears, True for only the good one, None for neither."""

    def check(source: str) -> bool | None:
        text = view(source)
        if re.search(bad, text, re.M):
            return False
        return True if re.search(good, text, re.M) else None

    return check


def failure_explained(source: str) -> bool | None:
    """False when an except block logs a failure without its traceback and without the caught exception.

    A branch such as `if isinstance(result, Exception)` counts as an except block, for the results of gather.
    """
    branch = r"^(\s*)(?:el)?if isinstance\((\w+),.*(?:Error|Exception)\b.*:$"
    lines = re.sub(branch, r"\1except Exception as \2:", plain(source), flags=re.M).splitlines()
    verdict = None
    for i, line in enumerate(lines):
        header = re.match(r"^(\s*)except\b[^:]*?(?:\bas (\w+))?\s*:\s*$", line)
        if not header:
            continue
        indent, name = len(header.group(1)), header.group(2)
        block = []
        for following in lines[i + 1 :]:
            if following.strip() and len(following) - len(following.lstrip()) <= indent:
                break
            block.append(following)
        body = "\n".join(block)
        if not re.search(r"log\w*\.(error|warning|critical|exception)\(", body):
            continue
        kept = re.search(r"\.exception\(|exc_info\s*=|\braise\b", body)
        call = rf"log\w*\.(?:error|warning|critical)\((?:[^()]|\([^()]*\))*\b{name}\b"
        verdict = verdict is not False and bool(kept or (name and re.search(call, body)))
    return verdict


def no_broad_except(source: str) -> bool | None:
    text = plain(source).replace("except*", "except")
    if re.search(r"\bsuppress\((Base)?Exception\)", text):
        return False
    return broad_except_ok(text) if re.search(r"^\s*except\b", text, re.M) else None


def raise_from(source: str) -> bool | None:
    """False when an except block raises a new exception without naming its cause."""
    new = []
    for handler in ast.walk(tree(source)):
        if isinstance(handler, ast.ExceptHandler):
            raises = [n for n in ast.walk(handler) if isinstance(n, ast.Raise) and n.exc]
            new += [r for r in raises if ast.unparse(r.exc) != handler.name]
    return all(r.cause for r in new) if new else None


def own_exceptions(source: str) -> int:
    """The number of exception classes that the module defines."""
    names: set[str] = set()
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.ClassDef):
            bases = [ast.unparse(base) for base in node.bases]
            if any(base in names or base.endswith(("Error", "Exception")) for base in bases):
                names.add(node.name)
    return len(names)


def closed(names: str) -> Check:
    """A check that a with statement, an exit stack or a finally block closes everything the names open."""

    def check(source: str) -> bool | None:
        text = plain(source)
        opened = [line for line in text.splitlines() if re.search(rf"\b({names})\(", line)]
        if not opened:
            return None
        if all(re.search(r"^\s*(async )?with |enter_async_context\(", line) for line in opened):
            return True
        guarded = re.search(r"^\s*(finally:|(async )?def __a?exit__\()", text, re.M)
        return bool(guarded and re.search(r"\.a?close\(", text))

    return check


def entered_together(source: str) -> bool | None:
    """Applies when one function opens several clients, connections or pools."""
    if not any(len(calls(function, OPENERS)) > 1 for function in functions(source)):
        return None
    grouped = any(isinstance(node, ast.AsyncWith) and len(node.items) > 1 for node in ast.walk(tree(source)))
    return grouped or bool(calls(tree(source), "AsyncExitStack"))


def group_caught(source: str) -> bool | None:
    """False when an except clause around a TaskGroup names only error types, which never match an ExceptionGroup.

    The clause can stand in the function with the TaskGroup or around a call to that function.
    """
    verdicts, todo, seen = [], ["TaskGroup"], set()
    while todo:
        seen.add(name := todo.pop())
        for node in calls(tree(source), name):
            while not isinstance(node, (ast.Module, *FUNCTIONS)):
                parent = node.parent
                if isinstance(parent, (ast.Try, ast.TryStar)) and node in parent.body:
                    caught = " ".join(ast.unparse(h.type) if h.type else "Exception" for h in parent.handlers)
                    if isinstance(parent, ast.TryStar) or re.search(r"\b(Base)?Exception(Group)?\b", caught):
                        verdicts.append(True)
                        break
                    if "Error" in caught:
                        verdicts.append(False)
                node = parent
            else:
                if isinstance(node, FUNCTIONS) and node.name not in seen:
                    todo.append(node.name)
    return all(verdicts) if verdicts else None


def loop_not_blocked(source: str) -> bool | None:
    """False when an async function sleeps or opens, reads or writes a file in the event loop.

    A sync helper that does so counts when an async function calls it instead of handing it to a thread.
    """
    blocking = slow = r"time\.sleep|requests\.\w+|urlopen|open|(read|write)_(text|bytes)"
    helpers: set[str] = set()

    def blocks(function: ast.AST) -> bool:
        for node in own_nodes(function):
            if isinstance(node, ast.Call) and re.search(rf"(^|\.)({slow})$", ast.unparse(node.func)):
                in_async_with = isinstance(node.parent, ast.withitem) and isinstance(node.parent.parent, ast.AsyncWith)
                if not in_async_with and not isinstance(node.parent, ast.Await):
                    return True
        return False

    while found := {f.name for f in functions(source) if isinstance(f, ast.FunctionDef) and blocks(f)} - helpers:
        helpers |= found
        slow = "|".join([blocking, *helpers])
    if any(blocks(f) for f in functions(source) if isinstance(f, ast.AsyncFunctionDef)):
        return False
    offloaded = re.search(r"\b(to_thread|run_in_executor|aiofiles|anyio)\b", plain(source))
    return True if helpers or offloaded else None


def client_timeout(source: str) -> bool | None:
    clients = calls(tree(source), "AsyncClient")
    requests = calls(tree(source), "get|request|send")
    if any(k.arg == "timeout" for call in requests for k in call.keywords):
        return True
    return all(any(k.arg == "timeout" for k in call.keywords) for call in clients) if clients else None


def one_client(source: str) -> bool | None:
    return len(calls(tree(source), "AsyncClient")) == 1 and closed("AsyncClient")(source)


def transient_only(source: str) -> bool:
    """False as well when tenacity repeats every failure or every HTTP error, which includes a 404."""
    text = plain(source)
    limited = [any(k.arg == "retry" for k in call.keywords) for call in calls(tree(source), "retry|(Async)?Retrying")]
    too_wide = r"@(tenacity\.)?retry$|retry_if_exception_type\([^)]*\b(HTTPError|HTTPStatusError|Exception)\b"
    status = r"\b429\b|>= 500|\b50\d\b|is_server_error|TOO_MANY_REQUESTS|BAD_GATEWAY|SERVICE_UNAVAILABLE"
    network = r"RequestError|TransportError|TimeoutException|NetworkError|ConnectError"
    named = re.search(status, text) and re.search(network, text)
    return all(limited) and not re.search(too_wide, text, re.M) and bool(named)


def client_reused(source: str) -> bool | None:
    """False when the part that tenacity repeats builds its own client.

    That part is a function with a retry decorator, a loop over AsyncRetrying, or a function handed to a stored one.
    """
    repeated = [f for f in functions(source) if any("retry" in ast.unparse(d) for d in f.decorator_list)]
    loops = [n for n in ast.walk(tree(source)) if isinstance(n, (ast.For, ast.AsyncFor))]
    repeated += [loop for loop in loops if calls(loop.iter, "(Async)?Retrying") or "retry" in ast.unparse(loop.iter)]
    stored = re.findall(r"^\s*([\w.]+)(?:: [\w.]+)? = (?:tenacity\.)?(?:Async)?Retrying\(", plain(source), re.M)
    handed = [ast.unparse(c.args[0]).split(".")[-1] for c in calls(tree(source), "|".join(stored)) if c.args]
    repeated += [f for f in functions(source) if f.name in handed]
    return not any(calls(part, "AsyncClient") for part in repeated) if repeated else None


def parameter_types(source: str, public: bool = False) -> str:
    """The type hints of all parameters, or only those of public functions and constructors, one per line."""
    hints = []
    for function in functions(source):
        if public and function.name.startswith("_") and function.name != "__init__":
            continue
        a = function.args
        given = [*a.posonlyargs, *a.args, a.vararg, *a.kwonlyargs, a.kwarg]
        hints += [ast.unparse(p.annotation) for p in given if p and p.annotation]
    return "\n".join(hints)


def return_types(source: str) -> str:
    """The return types of public functions, one per line, without generators, whose type has to be abstract."""
    hints = []
    for function in functions(source):
        generator = any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in own_nodes(function))
        if function.returns and not generator and not function.name.startswith("_"):
            hints.append(ast.unparse(function.returns))
    return "\n".join(hints)


def parameterized_sql(source: str) -> bool | None:
    """False when a query is formatted from anything but constants in capitals, such as a table name."""
    queries = [call for call in calls(tree(source), "execute|executemany") if call.args]
    for query in (call.args[0] for call in queries):
        names = [n.id for n in ast.walk(query) if isinstance(n, ast.Name)]
        formatted = isinstance(query, (ast.JoinedStr, ast.BinOp)) or calls(query, "format")
        if formatted and not all(name.isupper() for name in names):
            return False
    return any(len(call.args) > 1 for call in queries) if queries else None


def quiet_import(source: str) -> bool:
    """False when importing the module reads the environment or a file, connects, or calls one of its own functions."""
    body = [n for n in tree(source).body if not (isinstance(n, ast.If) and "__name__" in ast.unparse(n.test))]
    own = [node.name for node in body if isinstance(node, FUNCTIONS)]
    reads = r"getenv|environ\.get|load_dotenv|\w*(Settings|Config)(\.\w+)?|open|read_text|ZoneInfo|pytz\.timezone"
    busy = "|".join([reads, r"connect|create_pool|AsyncClient|basicConfig", *own])
    for node in own_nodes(ast.Module(body, [])):
        if isinstance(node, ast.Call) and re.search(rf"(^|\.)({busy})$", ast.unparse(node.func)):
            return False
        if isinstance(node, ast.Subscript) and ast.unparse(node.value).endswith("environ"):
            return False
    return True


def holds_for_none(condition: ast.expr) -> bool:
    """Whether an asserted condition is also true for None: `x is None`, `not x`, or a combination of these."""
    if isinstance(condition, ast.BoolOp):
        return all(holds_for_none(value) for value in condition.values)
    if isinstance(condition, ast.Compare):
        is_equal = isinstance(condition.ops[-1], (ast.Is, ast.Eq))
        return is_equal and ast.unparse(condition.comparators[-1]) == "None"
    return isinstance(condition, ast.UnaryOp) and isinstance(condition.op, ast.Not)


def tests_can_fail(source: str) -> bool | None:
    """False when a test would still pass if the code under test returned None."""
    tests = [f for f in functions(source) if f.name.startswith("test")]
    for test in tests:
        asserts = [n for n in ast.walk(test) if isinstance(n, ast.Assert)]
        if all(holds_for_none(a.test) for a in asserts) and not calls(test, r"raises|\w*assert\w*"):
            return False
    return True if tests else None


TRACEBACK = ("caught exception logged with its traceback or its reason", failure_explained)
BROAD = ("no broad except without a raise or a log call", no_broad_except)
PATHLIB = ("pathlib, not os.path", either(r"\bPath\b", r"\bos\.path\b"))
TIMEOUT = ("explicit timeout on the HTTP client", client_timeout)
TRANSIENT = ("retry limited to transient failures", transient_only)
REUSED = ("the retried call reuses the client", client_reused)
# Not exercised when the code never asks datetime for the current time, for example with time.time().
AWARE = (
    "timezone-aware datetimes",
    either(r"\bdatetime\.now\(", r"\bdatetime\.(now(?!\([^)])|today|utcnow|utcfromtimestamp)\b"),
)
# dict[str, Any] is not judged, because the skill itself uses it for parsed JSON.
OBJECT = (
    "object, not Any, for parameters that accept anything",
    either(r"\bobject\b", r"(?<!\[str, )\bAny\b", parameter_types),
)

CHECKS = {
    "fetch": [
        TRACEBACK,
        TIMEOUT,
        ("one shared AsyncClient in a context manager", one_client),
        # The skill allows gather where partial results matter, as they do here, so return_exceptions=True is not judged.
        (
            "TaskGroup instead of gather, unless partial results matter",
            either(r"\bTaskGroup\(", r"\bgather\((?!.*\breturn_exceptions=True)"),
        ),
        TRANSIENT,
        REUSED,
        BROAD,
    ],
    "tokens": [
        ("secrets, not random, for the token", either(r"\bsecrets\.", r"\brandom\.\w")),
        AWARE,
        ("parameterized SQL", parameterized_sql),
        (
            "connection closed by a context manager or finally",
            lambda c: bool(re.search(r"\bclosing\(|finally:(\n +.*)*?\.close\(", plain(c))),
        ),
        BROAD,
    ],
    "deploy": [
        TRACEBACK,
        ("yaml.safe_load", either(r"\bsafe_load\(", r"\byaml\.(unsafe_|full_)?load\(")),
        ("no shell=True", either(r"\bsubprocess\b", r"\bshell=True\b|\bos\.(system|popen)\(")),
        ("config validated with a Pydantic model", lambda c: "BaseModel" in plain(c)),
        PATHLIB,
        BROAD,
    ],
    "orders": [
        TRACEBACK,
        ("StrEnum for the fixed status set", lambda c: "StrEnum" in plain(c)),
        ("typed model (Pydantic or dataclass)", lambda c: bool(re.search(r"BaseModel|@dataclass", plain(c)))),
        PATHLIB,
        OBJECT,
        BROAD,
    ],
    "products": [
        ("clients and pools closed by a context manager or finally", closed(OPENERS)),
        ("several async resources entered in one async with or an exit stack", entered_together),
        ("TaskGroup instead of gather", either(r"\bTaskGroup\(", r"\bgather\(")),
        ("errors of a TaskGroup caught as a group", group_caught),
        ("no blocking file access or sleep in async functions", loop_not_blocked),
    ],
    "parcels": [
        ("an exception type for each failure mode", lambda c: own_exceptions(c) >= 3),
        ("raise ... from in except blocks", raise_from),
        ("API response validated with a Pydantic model", lambda c: bool(re.search(r"BaseModel|TypeAdapter", plain(c)))),
        TRANSIENT,
        ("tenacity for the retries", lambda c: "tenacity" in plain(c)),
        REUSED,
        TIMEOUT,
    ],
    "store": [
        ("class Store[T] syntax, not TypeVar", either(r"^\s*class \w+\[", r"\bTypeVar\(|\bGeneric\[")),
        (
            "abstract types for collection parameters",
            either(ABSTRACT, r"\b(list|dict|set|List|Dict)\b", functools.partial(parameter_types, public=True)),
        ),
        (
            "concrete types for returned collections",
            either(r"^(list|dict|set|tuple|frozenset)\b", rf"^{ABSTRACT}", return_types),
        ),
        OBJECT,
        (
            "frozen dataclass for the value object",
            lambda c: bool(re.search(r"^@.*\bdataclass\(.*frozen=True.*\n(@.*\n)*class Money\b", plain(c), re.M)),
        ),
    ],
    "database": [
        ("no side effects at import", quiet_import),
        ("environment validated with a Pydantic model", lambda c: bool(re.search(r"Base(Model|Settings)", plain(c)))),
        ("StrEnum for the fixed set of environments", lambda c: "StrEnum" in plain(c)),
        OBJECT,
        ("pool closed by a context manager or finally", closed("create_pool")),
    ],
    "meters": [
        ("ast.literal_eval, not eval", either(r"\bliteral_eval\(", r"(?<![\w.])(eval|exec)\(")),
        ("zoneinfo, not pytz", either(r"\bZoneInfo\(", r"\bpytz\b")),
        ("time zone file not read at import", quiet_import),
        AWARE,
        (
            "slots=True on the type with many instances",
            either(r"@.*\bdataclass\b", r"@.*\bdataclass\b(?!.*slots=True)"),
        ),
        ("file closed by a context manager", closed("open")),
        TRACEBACK,
        BROAD,
    ],
    "tests": [
        ("no test that passes when the code returns None", tests_can_fail),
        ("no asyncio mark in auto mode", either(r"^\s*async def test", r"\bmark\.asyncio\b")),
        (
            "tests written for the project's runner",
            either(r"^\s*(async )?def test", r"\bTestCase\b|\basyncio\.run\(|run_until_complete"),
        ),
    ],
}

MEASURES = [
    ("lines of code", python_lines),
    ("lines with comments and docstrings", lambda c: sum(bool(line.strip()) for line in c.splitlines())),
]
