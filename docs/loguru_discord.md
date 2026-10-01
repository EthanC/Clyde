# Loguru-Discord integration

## Public contract

Use `from clyde import RequestPolicy, RateLimitExceeded, RequestDeadlineExceeded`.
Supply `request_policy: RequestPolicy | None = None` as a keyword on synchronous
`execute()` and `modify()` calls and asynchronous `execute_async()` and
`modify_async()` calls. The same keyword is available on every other Webhook
HTTP method.

The immutable policy fields are:

- `connect_timeout: float | None = None`, in seconds.
- `read_timeout: float | None = None`, in seconds of read inactivity.
- `max_rate_limit_retries: int | None = None`, excluding the initial attempt.
- `total_timeout: float | None = None`, in seconds across transport delivery.

For the proposed consumer limits, construct a policy with
`max_rate_limit_retries=3` and `total_timeout=30.0`. Set finite connection/read
limits explicitly as needed. The [four usage examples](transport.md#finite-limit-examples)
use connection and read limits of five and ten seconds. Clyde's global retry
and total defaults remain unbounded.

`RateLimitExceeded` is an HTTP error with the final `.response` and the exact
`.attempts` count. Three retries permit four attempts; zero permits one.
`RequestDeadlineExceeded` is a niquests timeout, distinct from network phase
timeouts. Other failures preserve their original niquests exception types and
are not retried. Invalid policy values raise `ValueError` at construction.

The async transport has a total deadline and propagates external
`asyncio.CancelledError` after cleanup. Sync delivery has clamped network
timeouts and a retry budget, without a guarantee that DNS or an active
response can be interrupted at the budget boundary. A sink's timed-out thread
wait does not cancel an HTTP request already running in that thread.

Budgets start after payload preparation. Async avatar file reading and base64
encoding run in a worker thread; cancelling preparation prevents a subsequent
HTTP request but cannot stop the worker itself. Apply a caller-level async
timeout if the sink also needs to budget avatar preparation.

## Dependency handoff

Clyde 1.2.0 provides this contract; version 1.1.0 does not. The source package
metadata identifies this version as `1.2.0`. Use this source revision for
integration development. Once 1.2.0 is published, require
`discord-clyde>=1.2.0` in Loguru-Discord and regenerate its lockfile.

## Verification

The regression suite covers policy validation and defaults, forwarding on all
public HTTP methods, exact retry counts, retry delay validation, shared budgets,
timeout exceptions, response/session cleanup, external cancellation, event-loop
progress, avatar input parity, and ambiguous failures without retries. Local
HTTP-server tests exercise actual network read timeouts, async deadlines, and
cancellation. The existing live Discord tests also exercise payloads, avatar
modification, and rate-limit recovery.

Checks completed for this implementation:

- `uv run ruff format --check .`, `uv run ruff check .`, and `uv run ty check` passed.
- `uv run pytest --cov=clyde --cov-branch --cov-report=xml --cov-fail-under=100`
  passed on Python 3.14 with 250 passing tests, 5 expected failures, and 100%
  statement and branch coverage.
- The full tox suite passed on Python 3.11, 3.12, 3.13, and 3.14, with 250
  passing tests and 5 expected failures on each version. Tox was run through
  `uvx --with tox-uv tox`.
- `uv run zensical build --clean` and `uv build` passed.

Live Discord checks used a test webhook supplied for the implementation; its
URL is not stored in the repository.
