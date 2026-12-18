# Transport limits

Import `RequestPolicy`, `RateLimitExceeded`, and `RequestDeadlineExceeded` from
`clyde`. A policy is an immutable, keyword-only configuration object, reusable
across calls. Pass it through the keyword-only `request_policy` parameter on any
Webhook HTTP method, including `execute()`, `execute_async()`, `modify()`, and
`modify_async()`.

## Policy fields and defaults

| Field | Type | Units | Default |
| --- | --- | --- | --- |
| `connect_timeout` | `float \| None` | Seconds | `None`: use the method's default connection timeout |
| `read_timeout` | `float \| None` | Seconds of read inactivity | `None`: use the method's default read timeout |
| `max_rate_limit_retries` | `int \| None` | Retries after the initial attempt | `None`: unlimited HTTP 429 retries |
| `total_timeout` | `float \| None` | Seconds across transport delivery and retry waits | `None`: no total budget |

The current method defaults are 120 seconds for POST, PATCH, and DELETE, and
30 seconds for GET. With no policy, or with `RequestPolicy()`, Clyde leaves
network timeout selection to niquests. If any network or total limit is set,
Clyde supplies separate connection/read timeouts, using those method defaults
for unspecified fields and clamping both to the remaining budget.

Time limits accept positive, finite numbers. Zero, negative values, infinity,
NaN, strings, and booleans raise `ValueError`. Retry limits accept non-negative
integers or `None`; booleans and non-integer values raise `ValueError`.

Three retries permit at most four attempts. Zero retries permits only the
initial attempt. Clyde retries only HTTP 429 responses. Other HTTP errors and
transport failures propagate without an automatic retry, including ambiguous
POST failures that could otherwise produce duplicate messages.

## Budgets, retry delays, and cancellation

The budget starts when transport delivery begins, after validation and payload
preparation. It includes session initialization, every network attempt, and
every retry wait. One monotonic deadline is retained across retries. Avatar
reading/encoding and message serialization are outside this budget.

Discord's JSON `retry_after` field is interpreted as seconds. A finite,
non-negative number, including zero, is used as supplied. Missing fields,
malformed JSON, non-object JSON, strings, booleans, negative numbers, and
non-finite values retain Clyde's five-second fallback. A delay greater than or
equal to the remaining budget raises `RequestDeadlineExceeded` immediately,
without sleeping or starting another request. An already expired budget takes
precedence over retry exhaustion.

**Async operations** use native async HTTP and retry waits. An async timeout
cancels the in-progress transport task at the total deadline. External task
cancellation remains `asyncio.CancelledError`; Clyde does not translate it into
a delivery failure. Responses and sessions are closed as the operation unwinds.
Cleanup is awaited and can finish after the deadline.

**Synchronous operations** use network timeouts and budget checks before and
after requests and before retries. The remaining budget is also passed to
niquests as a per-attempt total timeout. This is a bounded retry budget, not a
hard wall-clock cancellation guarantee: DNS resolution, thread scheduling, or a
response that keeps producing data can outlast it. A late response is rejected
after the network call returns. Timing out an external thread wait does not
cancel that thread's HTTP request.

`modify_async(avatar=Path(...))` reads the file, validates the PNG/JPEG/GIF
signature, and base64-encodes it off the event loop. Bytes are validated and
encoded off the event loop as well. `UNSET`, `None`, and image data URI strings
retain their existing payload behavior. File errors and invalid-image
`ValueError` exceptions propagate before a session is created. Cancelling avatar
preparation stops awaiting the worker and prevents delivery, but does not
interrupt work already running in the thread.

## Failure types

| Failure | Exception | Details |
| --- | --- | --- |
| Invalid policy value | `ValueError` | Raised when constructing the policy |
| Exhausted HTTP 429 retries | `clyde.RateLimitExceeded` | Subclass of `niquests.HTTPError`; `.attempts` counts all attempts and `.response` retains the final 429 response |
| Expired total budget or retry delay that cannot fit | `clyde.RequestDeadlineExceeded` | Subclass of `niquests.Timeout`, distinct from connection/read timeouts |
| Connection/read timeout before total expiry | Original `niquests.ConnectTimeout` or `niquests.ReadTimeout` | The transport's exception type is retained |
| Other network failure | Original `niquests.RequestException` subclass | No automatic retry |
| Non-429 HTTP error | `niquests.HTTPError` | Includes Clyde's existing Discord error details |
| External async cancellation | `asyncio.CancelledError` | Propagates after transport cleanup |

Both new delivery exceptions are also `niquests.RequestException` subclasses.
Network body-decoding failures retain niquests' original exception type, which
can be a `ConnectionError` rather than a `ReadTimeout`. Catch specific Clyde
exceptions before catching the broader niquests exceptions.

## Finite-limit examples

The following policy allows three rate-limit retries within a 30-second
transport budget. The five-second connection timeout and ten-second read
timeout are example values; callers choose their own phase limits.

```py
from pathlib import Path

from clyde import RequestPolicy, Webhook

policy = RequestPolicy(
    connect_timeout=5.0, read_timeout=10.0, max_rate_limit_retries=3, total_timeout=30.0
)
webhook = Webhook(
    url="https://discord.com/api/webhooks/00000/XXXXXXXXXX", content="A log message"
)

webhook.execute(request_policy=policy)
webhook.modify(
    name="Application logs", avatar=Path("avatar.png"), request_policy=policy
)


async def deliver() -> None:
    await webhook.execute_async(request_policy=policy)
    await webhook.modify_async(
        name="Application logs", avatar=Path("avatar.png"), request_policy=policy
    )
```

Each call gets its own budget even when the policy object is shared. For
`get()`, `delete()`, `get_message()`, `edit_message()`, and `delete_message()`
and their async counterparts, pass the same `request_policy=policy` keyword.

## API reference

::: clyde.transport.RequestPolicy

::: clyde.transport.RateLimitExceeded

::: clyde.transport.RequestDeadlineExceeded
