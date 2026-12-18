"""Define public transport limits and delivery failure types."""

from asyncio import timeout
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from math import isfinite
from time import monotonic

from niquests import HTTPError, Response, Timeout


@dataclass(frozen=True, kw_only=True)
class RequestPolicy:
    """Configure network waits and HTTP 429 retries for one Webhook operation.

    All times are in seconds. Time values must be finite and positive when set.
    ``None`` connection/read limits inherit niquests' method defaults: currently
    120 seconds for writes and 30 seconds for reads. ``None`` retry and total
    limits are unbounded, preserving Clyde's existing rate-limit behavior.

    ``max_rate_limit_retries`` excludes the initial attempt: three retries allow
    four attempts; zero allows only the initial attempt. Only HTTP 429 responses
    are retried. Transport failures and other HTTP errors are never retried.

    The total budget starts after payload preparation and includes session
    initialization, requests, and retry waits. Async delivery enforces a
    cancellable deadline. Sync delivery bounds network waits and retries, but
    cannot interrupt DNS resolution or a response that keeps producing data.
    """

    connect_timeout: float | None = None
    """Connection timeout in seconds; None inherits the transport default."""

    read_timeout: float | None = None
    """Read inactivity timeout in seconds; None inherits the transport default."""

    max_rate_limit_retries: int | None = None
    """Maximum retries after HTTP 429 responses; None permits unlimited retries."""

    total_timeout: float | None = None
    """Transport delivery/retry budget in seconds; None sets no total budget."""

    def __post_init__(self) -> None:
        """Reject invalid limits before starting an operation."""
        for name in ("connect_timeout", "read_timeout", "total_timeout"):
            value = getattr(self, name)
            if value is not None and (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not isfinite(value)
                or value <= 0
            ):
                raise ValueError(f"{name} must be a finite positive number or None")

        retries = self.max_rate_limit_retries
        if retries is not None and (
            isinstance(retries, bool) or not isinstance(retries, int) or retries < 0
        ):
            raise ValueError(
                "max_rate_limit_retries must be a non-negative integer or None"
            )


class RateLimitExceeded(HTTPError):
    """Report exhausted HTTP 429 retries, retaining the last response and attempts."""

    def __init__(self, response: Response, attempts: int) -> None:
        """Initialize an HTTP error without including Webhook credentials."""
        self.attempts = attempts
        super().__init__(
            f"Discord rate-limit retries exhausted after {attempts} attempts",
            response=response,
        )


class RequestDeadlineExceeded(Timeout):
    """Report an expired total budget or a retry delay that cannot fit within it."""


class _RequestBudget:
    """Keep one monotonic deadline across network attempts and retry waits."""

    def __init__(self, policy: RequestPolicy | None) -> None:
        self.policy = policy if policy is not None else RequestPolicy()
        self.deadline = (
            None
            if self.policy.total_timeout is None
            else monotonic() + self.policy.total_timeout
        )

    def remaining(self) -> float | None:
        """Return remaining seconds, or raise when the budget has expired."""
        if self.deadline is None:
            return None
        remaining = self.deadline - monotonic()
        if remaining <= 0:
            raise RequestDeadlineExceeded("Discord webhook delivery budget expired")
        return remaining

    def request_options(
        self, method: str
    ) -> dict[str, tuple[float, float, float | None]]:
        """Clamp connection/read timeouts to the remaining delivery budget."""
        remaining = self.remaining()
        if (
            remaining is None
            and self.policy.connect_timeout is None
            and self.policy.read_timeout is None
        ):
            return {}
        default = 120.0 if method in {"POST", "PUT", "PATCH", "DELETE"} else 30.0
        connect = self.policy.connect_timeout or default
        read = self.policy.read_timeout or default
        if remaining is not None:
            connect = min(connect, remaining)
            read = min(read, remaining)
        return {"timeout": (connect, read, remaining)}

    def check_retry(self, response: Response, retry_count: int) -> None:
        """Reject retries beyond the configured count or total budget."""
        self.remaining()
        limit = self.policy.max_rate_limit_retries
        if limit is not None and retry_count >= limit:
            raise RateLimitExceeded(response, retry_count + 1)

    def check_delay(self, delay: float) -> None:
        """Reject a retry wait that leaves no time for another attempt."""
        remaining = self.remaining()
        if remaining is not None and delay >= remaining:
            raise RequestDeadlineExceeded(
                "Discord retry delay exceeds the remaining delivery budget"
            )

    @asynccontextmanager
    async def limit(self) -> AsyncGenerator[None]:
        """Enforce an async deadline while preserving external cancellation."""
        deadline = timeout(self.remaining())
        try:
            async with deadline:
                yield
        except TimeoutError as error:
            if deadline.expired():
                raise RequestDeadlineExceeded(
                    "Discord webhook delivery budget expired"
                ) from error
            raise
