# Webhook

All synchronous and asynchronous HTTP methods accept a keyword-only
`request_policy: RequestPolicy | None = None`. See [Transport limits](transport.md)
for defaults, retry counts, deadlines, exceptions, and finite-limit examples.

`modify_async()` reads avatar files and encodes image bytes in a worker thread
before constructing the request. It sends the modification through native async
HTTP. The transport budget starts after avatar preparation.

::: clyde.webhook
