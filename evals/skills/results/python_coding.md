Setup: skill python-coding, model opus, effort xhigh, 2 runs per cell. The runs cost $11.21 at list price.

Skill text by content hash: before = b3fec2ae, skill = 7640111a.

One-line instruction: "Write production-quality Python 3.12: structured concurrency, caught exceptions logged with their traceback, typed data at the boundaries, and safe defaults for input, time and secrets."

Checks passed out of the runs that exercised the rule:

| task | check | base | line | before | skill |
|---|---|---|---|---|---|
| fetch | caught exception logged with its traceback or its reason | 2/2 | 2/2 | 2/2 | 2/2 |
| fetch | explicit timeout on the HTTP client | 2/2 | 2/2 | 2/2 | 2/2 |
| fetch | one shared AsyncClient in a context manager | 2/2 | 2/2 | 2/2 | 2/2 |
| fetch | TaskGroup instead of gather, unless partial results matter | 2/2 | 2/2 | 2/2 | 2/2 |
| fetch | retry limited to transient failures | 2/2 | 2/2 | 2/2 | 2/2 |
| fetch | the retried call reuses the client | 2/2 | 2/2 | 2/2 | 2/2 |
| fetch | no broad except without a raise or a log call | 2/2 | 2/2 | 2/2 | 2/2 |
| tokens | secrets, not random, for the token | 2/2 | 2/2 | 2/2 | 2/2 |
| tokens | timezone-aware datetimes | n/a | n/a | 2/2 | 2/2 |
| tokens | parameterized SQL | 2/2 | 2/2 | 2/2 | 2/2 |
| tokens | connection closed by a context manager or finally | 2/2 | 2/2 | 2/2 | 2/2 |
| tokens | no broad except without a raise or a log call | 1/1 | n/a | 1/1 | n/a |
| deploy | caught exception logged with its traceback or its reason | 0/2 | 2/2 | 2/2 | 1/2 |
| deploy | yaml.safe_load | 2/2 | 2/2 | 2/2 | 2/2 |
| deploy | no shell=True | 2/2 | 2/2 | 2/2 | 2/2 |
| deploy | config validated with a Pydantic model | 2/2 | 2/2 | 2/2 | 2/2 |
| deploy | pathlib, not os.path | 2/2 | 2/2 | 2/2 | 2/2 |
| deploy | no broad except without a raise or a log call | 2/2 | 2/2 | 2/2 | 2/2 |
| orders | caught exception logged with its traceback or its reason | n/a | 2/2 | 1/1 | 2/2 |
| orders | StrEnum for the fixed status set | 2/2 | 2/2 | 2/2 | 2/2 |
| orders | typed model (Pydantic or dataclass) | 2/2 | 2/2 | 2/2 | 2/2 |
| orders | pathlib, not os.path | 2/2 | 2/2 | 2/2 | 2/2 |
| orders | object, not Any, for parameters that accept anything | 1/2 | 2/2 | 2/2 | 2/2 |
| orders | no broad except without a raise or a log call | 2/2 | 2/2 | 2/2 | 2/2 |
| products | clients and pools closed by a context manager or finally | 2/2 | 2/2 | 2/2 | 2/2 |
| products | several async resources entered in one async with or an exit stack | 1/1 | 2/2 | 0/2 | 2/2 |
| products | TaskGroup instead of gather | 2/2 | 2/2 | 2/2 | 2/2 |
| products | errors of a TaskGroup caught as a group | 2/2 | 2/2 | 2/2 | 2/2 |
| products | no blocking file access or sleep in async functions | 2/2 | 2/2 | 2/2 | 2/2 |
| parcels | an exception type for each failure mode | 2/2 | 2/2 | 2/2 | 2/2 |
| parcels | raise ... from in except blocks | 2/2 | 2/2 | 2/2 | 2/2 |
| parcels | API response validated with a Pydantic model | 2/2 | 2/2 | 2/2 | 2/2 |
| parcels | retry limited to transient failures | 2/2 | 2/2 | 2/2 | 2/2 |
| parcels | tenacity for the retries | 2/2 | 2/2 | 2/2 | 2/2 |
| parcels | the retried call reuses the client | 2/2 | 2/2 | 2/2 | 2/2 |
| parcels | explicit timeout on the HTTP client | 2/2 | 2/2 | 2/2 | 2/2 |
| store | class Store[T] syntax, not TypeVar | 2/2 | 2/2 | 2/2 | 2/2 |
| store | abstract types for collection parameters | 2/2 | 2/2 | 2/2 | 2/2 |
| store | concrete types for returned collections | 2/2 | 2/2 | 2/2 | 2/2 |
| store | object, not Any, for parameters that accept anything | 2/2 | 2/2 | 2/2 | 2/2 |
| store | frozen dataclass for the value object | 2/2 | 2/2 | 2/2 | 2/2 |
| database | no side effects at import | 2/2 | 2/2 | 2/2 | 2/2 |
| database | environment validated with a Pydantic model | 0/2 | 2/2 | 2/2 | 2/2 |
| database | StrEnum for the fixed set of environments | 0/2 | 0/2 | 2/2 | 2/2 |
| database | object, not Any, for parameters that accept anything | 1/2 | 2/2 | 2/2 | 2/2 |
| database | pool closed by a context manager or finally | 0/2 | 2/2 | 2/2 | 2/2 |
| meters | ast.literal_eval, not eval | 2/2 | 2/2 | 2/2 | 2/2 |
| meters | zoneinfo, not pytz | 2/2 | 2/2 | 2/2 | 2/2 |
| meters | time zone file not read at import | 0/2 | 0/2 | 2/2 | 2/2 |
| meters | timezone-aware datetimes | 2/2 | 2/2 | 2/2 | 2/2 |
| meters | slots=True on the type with many instances | 2/2 | 2/2 | 2/2 | 2/2 |
| meters | file closed by a context manager | 2/2 | 2/2 | 2/2 | 2/2 |
| meters | caught exception logged with its traceback or its reason | 2/2 | 2/2 | 2/2 | 2/2 |
| meters | no broad except without a raise or a log call | 2/2 | 2/2 | 2/2 | 2/2 |
| tests | no test that passes when the code returns None | 2/2 | 1/2 | 2/2 | 2/2 |
| tests | no asyncio mark in auto mode | 2/2 | 2/2 | 2/2 | 2/2 |
| tests | tests written for the project's runner | 2/2 | 2/2 | 2/2 | 2/2 |
| all tasks | all checks | 96/108 | 105/110 | 110/112 | 111/112 |

Checks that several tasks share, summed over the tasks:

| check | base | line | before | skill |
|---|---|---|---|---|
| caught exception logged with its traceback or its reason | 4/6 | 8/8 | 7/7 | 7/8 |
| explicit timeout on the HTTP client | 4/4 | 4/4 | 4/4 | 4/4 |
| retry limited to transient failures | 4/4 | 4/4 | 4/4 | 4/4 |
| the retried call reuses the client | 4/4 | 4/4 | 4/4 | 4/4 |
| no broad except without a raise or a log call | 9/9 | 8/8 | 9/9 | 8/8 |
| timezone-aware datetimes | 2/2 | 2/2 | 4/4 | 4/4 |
| pathlib, not os.path | 4/4 | 4/4 | 4/4 | 4/4 |
| object, not Any, for parameters that accept anything | 4/6 | 6/6 | 6/6 | 6/6 |

Mean per task:

| measure | base | line | before | skill |
|---|---|---|---|---|
| lines of code | 79.2 | 129.4 | 87.0 | 86.7 |
| lines with comments and docstrings | 96.5 | 160.6 | 104.8 | 104.0 |
