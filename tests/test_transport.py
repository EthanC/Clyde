import asyncio
from base64 import b64encode
from dataclasses import FrozenInstanceError
from pathlib import Path
from threading import Event, get_ident
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import msgspec
import niquests
import pytest

from clyde import (
    UNSET,
    RateLimitExceeded,
    RequestDeadlineExceeded,
    RequestPolicy,
    Webhook,
)

URL = "https://discord.com/api/webhooks/1/test-token"
PNG = b"\x89PNG\r\n\x1a\nimage"
MESSAGE = {
    "id": "2",
    "channel_id": "1",
    "author": {},
    "content": "Test",
    "timestamp": "2026-09-30T00:00:00Z",
    "edited_timestamp": None,
    "tts": False,
    "mention_everyone": False,
    "mentions": [],
    "mention_roles": [],
    "attachments": [],
    "embeds": [],
    "pinned": False,
    "type": 0,
}


class Response(niquests.Response):
    def __init__(self, body: Any = None, status: int = 200) -> None:
        super().__init__()
        self.status_code = status
        self.reason = "Test"
        self.url = URL
        self.encoding = "utf-8"
        self._content = body if isinstance(body, bytes) else msgspec.json.encode(body)
        self._content_consumed = True
        self.closed = False

    def close(self) -> None:
        self.closed = True
        super().close()

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.closed = True
        await super().__aexit__(exc_type, exc_val, exc_tb)


class Transport:
    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.sync = MagicMock()
        self.sync.__enter__.return_value = self.sync
        self.sync.request.return_value = Response({})
        self.async_ = MagicMock()
        self.async_.__aenter__ = AsyncMock(return_value=self.async_)
        self.async_.__aexit__ = AsyncMock(return_value=None)
        self.async_.request = AsyncMock(return_value=Response({}))
        self.sync_factory = MagicMock(return_value=self.sync)
        self.async_factory = MagicMock(return_value=self.async_)
        monkeypatch.setattr("clyde.webhook.Session", self.sync_factory)
        monkeypatch.setattr("clyde.webhook.AsyncSession", self.async_factory)

    def session(self, asynchronous: bool) -> Any:
        return self.async_ if asynchronous else self.sync

    def assert_closed(self, asynchronous: bool) -> None:
        if asynchronous:
            self.async_.__aexit__.assert_awaited_once()
        else:
            self.sync.__exit__.assert_called_once()


@pytest.fixture
def transport(monkeypatch: pytest.MonkeyPatch) -> Transport:
    return Transport(monkeypatch)


def invoke(asynchronous: bool, operation: str = "execute", **kwargs: Any) -> Any:
    method = getattr(
        Webhook(url=f"{URL}?wait=True#fragment", content="Test"),
        operation + ("_async" if asynchronous else ""),
    )
    result = method(**kwargs)
    return asyncio.run(result) if asynchronous else result


@pytest.mark.parametrize("field", ["connect_timeout", "read_timeout", "total_timeout"])
@pytest.mark.parametrize("value", [0, -1, float("inf"), float("nan"), True, "1"])
def test_invalid_time_limits(field: str, value: Any) -> None:
    with pytest.raises(ValueError, match=field):
        RequestPolicy(**{field: value})


@pytest.mark.parametrize("value", [-1, 1.5, True, "3"])
def test_invalid_retry_limits(value: Any) -> None:
    with pytest.raises(ValueError, match="max_rate_limit_retries"):
        RequestPolicy(max_rate_limit_retries=value)


def test_policy_defaults_and_immutability() -> None:
    policy = RequestPolicy()
    assert policy.connect_timeout is None
    assert policy.read_timeout is None
    assert policy.total_timeout is None
    assert policy.max_rate_limit_retries is None
    with pytest.raises(FrozenInstanceError):
        setattr(policy, "total_timeout", 10)


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("explicit_default", [False, True])
def test_existing_calls_keep_transport_defaults(
    transport: Transport, asynchronous: bool, explicit_default: bool
) -> None:
    kwargs: dict[str, Any] = (
        {"request_policy": RequestPolicy()} if explicit_default else {}
    )
    result = invoke(asynchronous, **kwargs)
    session = transport.session(asynchronous)
    assert result is session.request.return_value
    assert result.closed
    assert "timeout" not in session.request.call_args.kwargs
    factory = transport.async_factory if asynchronous else transport.sync_factory
    factory.assert_called_once_with(retries=0)
    transport.assert_closed(asynchronous)


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    ("operation", "arguments", "method", "body"),
    [
        ("execute", {}, "POST", {}),
        ("modify", {"name": "New"}, "PATCH", {}),
        ("get", {}, "GET", {"id": "1"}),
        ("delete", {"reason": "Test"}, "DELETE", {}),
        ("get_message", {"message_id": "2"}, "GET", MESSAGE),
        ("edit_message", {"message_id": "2"}, "PATCH", {}),
        ("delete_message", {"message_id": "2"}, "DELETE", {}),
    ],
)
def test_public_policy_forwarding(
    transport: Transport,
    asynchronous: bool,
    operation: str,
    arguments: dict[str, Any],
    method: str,
    body: Any,
) -> None:
    session = transport.session(asynchronous)
    session.request.return_value = Response(body)
    policy = RequestPolicy(connect_timeout=2, read_timeout=7, max_rate_limit_retries=3)
    invoke(asynchronous, operation, request_policy=policy, **arguments)
    call = session.request.call_args
    assert call.args[0] == method
    assert call.args[1] == URL + ("/messages/2" if "message" in operation else "")
    assert call.kwargs["timeout"] == (2, 7, None)
    if operation == "execute":
        assert msgspec.json.decode(call.kwargs["data"]) == {"content": "Test"}
        assert call.kwargs["params"] == {"wait": "True"}
    elif operation == "modify":
        assert msgspec.json.decode(call.kwargs["data"]) == {"name": "New"}
    transport.assert_closed(asynchronous)


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    ("operation", "policy", "expected"),
    [
        ("execute", RequestPolicy(connect_timeout=2), (2, 120, None)),
        ("get", RequestPolicy(read_timeout=7), (30, 7, None)),
        ("execute", RequestPolicy(total_timeout=5), (5, 5, 5)),
    ],
)
def test_partial_limits_and_budget_clamp(
    transport: Transport,
    monkeypatch: pytest.MonkeyPatch,
    asynchronous: bool,
    operation: str,
    policy: RequestPolicy,
    expected: tuple[float, float, float | None],
) -> None:
    monkeypatch.setattr("clyde.transport.monotonic", lambda: 100)
    transport.session(asynchronous).request.return_value = Response({"id": "1"})
    invoke(asynchronous, operation, request_policy=policy)
    assert (
        transport.session(asynchronous).request.call_args.kwargs["timeout"] == expected
    )


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("operation", ["execute", "modify"])
@pytest.mark.parametrize("retries", [0, 1, 3])
def test_exact_retry_exhaustion(
    transport: Transport,
    monkeypatch: pytest.MonkeyPatch,
    asynchronous: bool,
    operation: str,
    retries: int,
) -> None:
    responses = [Response({"retry_after": 0}, 429) for _ in range(retries + 1)]
    session = transport.session(asynchronous)
    session.request.side_effect = responses
    sleep = AsyncMock() if asynchronous else MagicMock()
    monkeypatch.setattr(
        "clyde.webhook.async_sleep" if asynchronous else "clyde.webhook.sleep", sleep
    )
    with pytest.raises(RateLimitExceeded) as caught:
        invoke(
            asynchronous,
            operation,
            request_policy=RequestPolicy(max_rate_limit_retries=retries),
        )
    assert isinstance(caught.value, niquests.HTTPError)
    assert caught.value.response is responses[-1]
    assert caught.value.attempts == retries + 1
    assert session.request.call_count == retries + 1
    assert sleep.call_count == retries
    assert all(response.closed for response in responses)
    assert URL not in str(caught.value)
    transport.assert_closed(asynchronous)


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    ("body", "delay"),
    [
        ({"retry_after": 0}, 0),
        ({"retry_after": 1.25}, 1.25),
        ({}, 5),
        ([], 5),
        (b"not json", 5),
        ({"retry_after": True}, 5),
        ({"retry_after": -1}, 5),
        ({"retry_after": "1"}, 5),
        (b'{"retry_after": NaN}', 5),
        (b'{"retry_after": Infinity}', 5),
    ],
)
def test_retry_delay_and_recovery(
    transport: Transport,
    monkeypatch: pytest.MonkeyPatch,
    asynchronous: bool,
    body: Any,
    delay: float,
) -> None:
    limited, success = Response(body, 429), Response({})
    session = transport.session(asynchronous)
    session.request.side_effect = [limited, success]
    sleep = AsyncMock() if asynchronous else MagicMock()
    monkeypatch.setattr(
        "clyde.webhook.async_sleep" if asynchronous else "clyde.webhook.sleep", sleep
    )
    assert (
        invoke(asynchronous, request_policy=RequestPolicy(max_rate_limit_retries=1))
        is success
    )
    sleep.assert_called_once_with(delay)
    assert session.request.call_count == 2
    assert limited.closed and success.closed
    transport.assert_closed(asynchronous)


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("body", [{"retry_after": 6}, {"retry_after": 5}, {}])
def test_retry_delay_cannot_fit_budget(
    transport: Transport, monkeypatch: pytest.MonkeyPatch, asynchronous: bool, body: Any
) -> None:
    monkeypatch.setattr("clyde.transport.monotonic", lambda: 100)
    response = Response(body, 429)
    session = transport.session(asynchronous)
    session.request.return_value = response
    sleep = AsyncMock() if asynchronous else MagicMock()
    monkeypatch.setattr(
        "clyde.webhook.async_sleep" if asynchronous else "clyde.webhook.sleep", sleep
    )
    with pytest.raises(RequestDeadlineExceeded, match="retry delay"):
        invoke(asynchronous, request_policy=RequestPolicy(total_timeout=5))
    session.request.assert_called_once()
    sleep.assert_not_called()
    assert response.closed
    transport.assert_closed(asynchronous)


@pytest.mark.parametrize("asynchronous", [False, True])
def test_budget_shared_across_requests_and_waits(
    transport: Transport, monkeypatch: pytest.MonkeyPatch, asynchronous: bool
) -> None:
    clock = [100.0]
    monkeypatch.setattr("clyde.transport.monotonic", lambda: clock[0])
    responses = iter(
        [Response({"retry_after": 2}, 429), Response({"retry_after": 2}, 429)]
    )
    seen: list[Response] = []

    def request(*args: Any, **kwargs: Any) -> Response:
        clock[0] += 2
        response = next(responses)
        seen.append(response)
        return response

    def sleep(delay: float) -> None:
        assert seen[-1].closed
        clock[0] += delay

    async def async_request(*args: Any, **kwargs: Any) -> Response:
        return request(*args, **kwargs)

    async def async_sleep(delay: float) -> None:
        sleep(delay)

    session = transport.session(asynchronous)
    session.request.side_effect = async_request if asynchronous else request
    monkeypatch.setattr(
        "clyde.webhook.async_sleep" if asynchronous else "clyde.webhook.sleep",
        async_sleep if asynchronous else sleep,
    )
    with pytest.raises(RequestDeadlineExceeded, match="retry delay"):
        invoke(
            asynchronous,
            request_policy=RequestPolicy(
                connect_timeout=3, read_timeout=9, total_timeout=7
            ),
        )
    assert [call.kwargs["timeout"] for call in session.request.call_args_list] == [
        (3, 7, 7),
        (3, 3, 3),
    ]
    assert all(response.closed for response in seen)
    transport.assert_closed(asynchronous)


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("expiry", ["initialization", "response", "wait", "failure"])
def test_budget_expiry_boundaries(
    transport: Transport,
    monkeypatch: pytest.MonkeyPatch,
    asynchronous: bool,
    expiry: str,
) -> None:
    clock = [100.0]
    monkeypatch.setattr("clyde.transport.monotonic", lambda: clock[0])
    response = Response({"retry_after": 1}, 429 if expiry == "wait" else 200)

    def expire() -> None:
        clock[0] += 5

    def enter() -> Any:
        expire()
        return transport.sync

    async def async_enter() -> Any:
        expire()
        return transport.async_

    def request(*args: Any, **kwargs: Any) -> Response:
        if expiry != "wait":
            expire()
        if expiry == "failure":
            raise niquests.ReadTimeout("Ambiguous POST failure")
        return response

    async def async_request(*args: Any, **kwargs: Any) -> Response:
        return request(*args, **kwargs)

    async def async_sleep(delay: float) -> None:
        expire()

    session = transport.session(asynchronous)
    if expiry == "initialization":
        if asynchronous:
            session.__aenter__.side_effect = async_enter
        else:
            session.__enter__.side_effect = enter
    session.request.side_effect = async_request if asynchronous else request
    monkeypatch.setattr(
        "clyde.webhook.async_sleep" if asynchronous else "clyde.webhook.sleep",
        async_sleep if asynchronous else lambda _: expire(),
    )
    with pytest.raises(RequestDeadlineExceeded, match="budget expired") as caught:
        invoke(asynchronous, request_policy=RequestPolicy(total_timeout=5))
    assert isinstance(caught.value, niquests.Timeout)
    assert session.request.call_count == (0 if expiry == "initialization" else 1)
    if expiry in {"response", "wait"}:
        assert response.closed
    transport.assert_closed(asynchronous)


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    "error",
    [
        niquests.ConnectTimeout,
        niquests.ReadTimeout,
        niquests.ConnectionError,
        TimeoutError,
    ],
)
def test_transport_errors_are_not_retried_or_reclassified(
    transport: Transport, asynchronous: bool, error: type[Exception]
) -> None:
    failure = error("Request failed")
    session = transport.session(asynchronous)
    session.request.side_effect = failure
    with pytest.raises(error) as caught:
        invoke(
            asynchronous,
            request_policy=RequestPolicy(max_rate_limit_retries=3, total_timeout=30),
        )
    assert caught.value is failure
    session.request.assert_called_once()
    transport.assert_closed(asynchronous)


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("status", [400, 500, 503])
def test_other_http_errors_are_not_retried(
    transport: Transport, asynchronous: bool, status: int
) -> None:
    response = Response({"message": "Rejected"}, status)
    session = transport.session(asynchronous)
    session.request.return_value = response
    with pytest.raises(niquests.HTTPError, match="Rejected"):
        invoke(asynchronous, request_policy=RequestPolicy(max_rate_limit_retries=3))
    session.request.assert_called_once()
    assert response.closed
    transport.assert_closed(asynchronous)


@pytest.mark.parametrize("phase", ["request", "retry_wait", "initialization"])
@pytest.mark.parametrize("deadline", [False, True])
def test_async_cancellation_and_deadline_cleanup(
    transport: Transport, monkeypatch: pytest.MonkeyPatch, phase: str, deadline: bool
) -> None:
    async def scenario() -> None:
        entered, release, finalized = asyncio.Event(), asyncio.Event(), asyncio.Event()
        response = Response({"retry_after": 0}, 429)

        async def block(*args: Any, **kwargs: Any) -> Any:
            entered.set()
            try:
                await release.wait()
            finally:
                finalized.set()

        if phase == "request":
            transport.async_.request.side_effect = block
        elif phase == "retry_wait":
            transport.async_.request.return_value = response
            monkeypatch.setattr("clyde.webhook.async_sleep", block)
        else:
            # Session entry also runs inside the active deadline context.
            transport.async_.__aenter__.side_effect = block

        task = asyncio.create_task(
            Webhook(url=URL, content="Test").execute_async(
                request_policy=RequestPolicy(total_timeout=0.1 if deadline else 30)
            )
        )
        await asyncio.wait_for(entered.wait(), 5)
        # The test task progresses while delivery is suspended.
        assert not task.done()
        if not deadline:
            task.cancel()
        with pytest.raises(
            RequestDeadlineExceeded if deadline else asyncio.CancelledError
        ):
            await asyncio.wait_for(task, 5)
        assert finalized.is_set()
        if phase != "initialization":
            transport.assert_closed(True)
        if phase == "retry_wait":
            assert response.closed

    asyncio.run(scenario())


@pytest.mark.parametrize("phase", ["request", "retry_wait"])
def test_async_progress_and_successful_resume(
    transport: Transport, monkeypatch: pytest.MonkeyPatch, phase: str
) -> None:
    async def scenario() -> None:
        entered, release = asyncio.Event(), asyncio.Event()
        limited, success = Response({"retry_after": 0}, 429), Response({})

        async def block(*args: Any, **kwargs: Any) -> Response:
            entered.set()
            await release.wait()
            return success

        if phase == "request":
            transport.async_.request.side_effect = block
        else:
            transport.async_.request.side_effect = [limited, success]
            monkeypatch.setattr("clyde.webhook.async_sleep", block)
        task = asyncio.create_task(Webhook(url=URL, content="Test").execute_async())
        await asyncio.wait_for(entered.wait(), 5)
        assert not task.done()
        release.set()
        assert await asyncio.wait_for(task, 5) is success
        assert success.closed
        transport.assert_closed(True)

    asyncio.run(scenario())


@pytest.mark.parametrize(
    "avatar",
    [
        UNSET,
        None,
        "data:image/png;base64,aW1hZ2U=",
        PNG,
        b"\xff\xd8\xffimage",
        b"GIF87aimage",
        b"GIF89aimage",
        "path",
    ],
)
def test_avatar_input_payload_parity(
    transport: Transport, tmp_path: Path, avatar: Any
) -> None:
    if avatar == "path":
        path = tmp_path / "avatar.png"
        path.write_bytes(PNG)
        avatar = path
    invoke(False, "modify", avatar=avatar, name="New", reason="Test / café?")
    invoke(True, "modify", avatar=avatar, name="New", reason="Test / café?")
    sync_kwargs = transport.sync.request.call_args.kwargs
    async_kwargs = transport.async_.request.call_args.kwargs
    assert sync_kwargs == async_kwargs
    payload = msgspec.json.decode(sync_kwargs["data"])
    if avatar is UNSET:
        assert "avatar" not in payload
    elif isinstance(avatar, (bytes, Path)):
        data = avatar.read_bytes() if isinstance(avatar, Path) else avatar
        assert payload["avatar"].endswith(b64encode(data).decode("ascii"))
    else:
        assert payload["avatar"] == avatar
    assert sync_kwargs["headers"]["X-Audit-Log-Reason"] == "Test%20%2F%20caf%C3%A9%3F"


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize(
    "problem", ["invalid_bytes", "invalid_file", "missing_file", "reason"]
)
def test_avatar_preparation_errors_create_no_session(
    transport: Transport, tmp_path: Path, asynchronous: bool, problem: str
) -> None:
    path = tmp_path / "avatar.png"
    if problem == "invalid_file":
        path.write_bytes(b"not an image")
    avatar = b"not an image" if problem == "invalid_bytes" else path
    kwargs = {"reason": ""} if problem == "reason" else {"avatar": avatar}
    with pytest.raises(FileNotFoundError if problem == "missing_file" else ValueError):
        invoke(asynchronous, "modify", **kwargs)
    transport.sync_factory.assert_not_called()
    transport.async_factory.assert_not_called()


@pytest.mark.parametrize("stage", ["read", "encode"])
@pytest.mark.parametrize("cancel", [False, True])
def test_async_avatar_work_runs_off_loop(
    transport: Transport,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    stage: str,
    cancel: bool,
) -> None:
    path = tmp_path / "avatar.png"
    path.write_bytes(PNG)
    release = Event()
    worker_threads: list[int] = []

    async def scenario() -> None:
        loop = asyncio.get_running_loop()
        entered = asyncio.Event()
        loop_thread = get_ident()
        original = Path.read_bytes if stage == "read" else b64encode

        def blocked(value: Any) -> Any:
            worker_threads.append(get_ident())
            loop.call_soon_threadsafe(entered.set)
            assert release.wait(5)
            return original(value)

        if stage == "read":
            monkeypatch.setattr(Path, "read_bytes", blocked)
        else:
            monkeypatch.setattr("clyde.webhook.b64encode", blocked)
        task = asyncio.create_task(Webhook(url=URL).modify_async(avatar=path))
        try:
            await asyncio.wait_for(entered.wait(), 5)
            assert len(worker_threads) == 1
            assert worker_threads[0] != loop_thread
            assert not task.done()
            transport.async_factory.assert_not_called()
            if cancel:
                task.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await task
                transport.async_factory.assert_not_called()
            else:
                release.set()
                assert (await asyncio.wait_for(task, 5)).ok
        finally:
            release.set()

    asyncio.run(scenario())


@pytest.mark.parametrize("asynchronous", [False, True])
def test_multipart_payload_kept_across_retries(
    transport: Transport, monkeypatch: pytest.MonkeyPatch, asynchronous: bool
) -> None:
    webhook = Webhook(url=URL, content="Test").add_attachment("test.txt", b"test")
    session = transport.session(asynchronous)
    session.request.side_effect = [Response({"retry_after": 0}, 429), Response({})]
    monkeypatch.setattr(
        "clyde.webhook.async_sleep" if asynchronous else "clyde.webhook.sleep",
        AsyncMock() if asynchronous else MagicMock(),
    )
    policy = RequestPolicy(max_rate_limit_retries=1, read_timeout=2)
    if asynchronous:
        asyncio.run(webhook.execute_async(request_policy=policy))
    else:
        webhook.execute(request_policy=policy)
    first, second = session.request.call_args_list
    assert first == second
    assert first.kwargs["files"]["files[0]"] == ("test.txt", b"test")


@pytest.mark.parametrize("asynchronous", [False, True])
def test_session_initialization_failure_propagates(
    transport: Transport, asynchronous: bool
) -> None:
    factory = transport.async_factory if asynchronous else transport.sync_factory
    factory.side_effect = RuntimeError("Initialization failed")
    with pytest.raises(RuntimeError, match="Initialization failed"):
        invoke(asynchronous, request_policy=RequestPolicy(total_timeout=5))
