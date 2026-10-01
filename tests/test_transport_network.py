import asyncio
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Event, Thread
from typing import Any, Iterator

import niquests
import pytest

from clyde import RequestDeadlineExceeded, RequestPolicy, Webhook


class LocalServer:
    def __init__(self) -> None:
        self.received = Event()
        self.release = Event()
        self.attempts = 0
        state = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                self.rfile.read(int(self.headers["Content-Length"]))
                state.attempts += 1
                state.received.set()
                state.release.wait(5)
                self.send_response(204)
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, format: str, *args: Any) -> None:
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_port}/webhooks/test"

    def close(self) -> None:
        self.release.set()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(5)


@pytest.fixture
def server() -> Iterator[LocalServer]:
    instance = LocalServer()
    try:
        yield instance
    finally:
        instance.close()


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("total_limit", [False, True])
def test_real_network_read_timeout_and_budget(
    server: LocalServer, asynchronous: bool, total_limit: bool
) -> None:
    policy = RequestPolicy(
        connect_timeout=2,
        read_timeout=2 if total_limit else 0.1,
        total_timeout=0.1 if total_limit else 5,
        max_rate_limit_retries=3,
    )
    webhook = Webhook(url=server.url, content="Test")
    with pytest.raises(
        RequestDeadlineExceeded if total_limit else niquests.ReadTimeout
    ) as caught:
        if asynchronous:
            asyncio.run(webhook.execute_async(request_policy=policy))
        else:
            webhook.execute(request_policy=policy)
    if not total_limit:
        assert not isinstance(caught.value, RequestDeadlineExceeded)
    assert server.received.is_set()
    assert server.attempts == 1


def test_real_async_request_progress_and_cancellation(server: LocalServer) -> None:
    async def scenario() -> None:
        task = asyncio.create_task(
            Webhook(url=server.url, content="Test").execute_async(
                request_policy=RequestPolicy(
                    connect_timeout=2, read_timeout=5, total_timeout=10
                )
            )
        )
        assert await asyncio.to_thread(server.received.wait, 5)
        assert not task.done()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await asyncio.wait_for(task, 5)
        assert server.attempts == 1

    asyncio.run(scenario())
