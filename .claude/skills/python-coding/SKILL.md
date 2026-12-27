---
name: python-coding
description: Apply when writing or editing Python (.py) files. Behavioral corrections for error handling, async patterns, resource management, data modeling, type safety, security defaults, and common antipatterns.
---

# Python Coding

Project conventions override these defaults. Read 2-3 nearby modules and `pyproject.toml` (Python target, linter, tooling) before writing.

## Never rules

- **Never `except: pass`**, and never a broad `except Exception` without re-raise or logging. Catch specific types; a broad catch makes a typo-induced `KeyError` look like a network failure.
- **Never use naive datetimes.** `datetime.now()` and `datetime.utcnow()` (deprecated since 3.12) return naive values. Use `datetime.now(UTC)` (`from datetime import UTC`), and `zoneinfo.ZoneInfo` rather than `pytz` for other zones.
- **Never `random` for tokens, keys, or session IDs.** Use `secrets`.
- **Never `shell=True` when any argument can contain external input.** Pass an argument list.
- **Never trust external input in parsers or queries.** Parameterize SQL instead of formatting strings, use `yaml.safe_load`, never `pickle.load` untrusted data, and never `eval`/`exec` external input (`ast.literal_eval` for literals).
- **Never block the event loop in `async def`.** No `time.sleep()`, `requests`, or synchronous file I/O. Use `asyncio.sleep()`, `httpx`, or `asyncio.to_thread()`.

## Error handling

- Log an unexpected failure with its traceback: `logger.exception("API call failed")` inside the `except` block, or `exc_info=True` at lower levels, because `logger.error(f"...{e}")` loses it. Log an expected failure, such as a bad input line or a missing config file, as one line that states the reason.
- On 3.14+, `except TimeoutError, ConnectionError:` is valid without brackets unless `as` follows.

## Resources and async

- A module that owns a client or a connection pool hands it out through a context manager, such as a FastAPI lifespan, and not through a `connect()` and `disconnect()` pair. Enter a fixed set of resources in one `async with (a() as x, b() as y):`.
- Prefer `asyncio.TaskGroup` over `gather`, and use `gather(return_exceptions=True)` only when partial results matter. `tg.cancel()` (3.15+) ends a group early without an exception.
- `httpx2` is a fork of `httpx` with the same API, and recent `openai`, `anthropic`, and `mcp` releases depend on it. Use the one the project imports. The two share no classes: `except httpx.RequestError` misses an `httpx2.ConnectError`, and an SDK can reject a client from the other package.

## Types and data

- Use `object`, not `Any`, for "accepts anything".
- Validate configuration from environment variables or files, and API requests and responses, with Pydantic, unless it would be a new dependency for a few settings.
- Use `StrEnum` for a fixed set of values, also when the value comes from the environment.
- Write forward references without quotes or `from __future__ import annotations` (deprecated) when the project targets 3.14+.

## Imports and testing

- Keep imports free of side effects such as connections and file reads. On 3.15+, a module-level `lazy import x` replaces an import inside a function that only speeds up start-up.
- `pytest-asyncio` with `asyncio_mode = "auto"` needs no `@pytest.mark.asyncio`; check for an `anyio` setup.
- Report a test that would still pass if the code under test returned `None`, because it checks nothing. Rewrite it when the task covers that test, and do not delete tests the task did not ask about.
