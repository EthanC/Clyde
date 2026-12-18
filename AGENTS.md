# Agent Instructions

Clyde is a typed Python library that builds, validates, and sends Discord Webhook messages. It is published to PyPI as `discord-clyde`, supports Python 3.11 and later, and depends only on msgspec and niquests.

## Find your way around

- `clyde/` is the library. `webhook.py` holds `Webhook`, which validates, builds, and sends every request. `transport.py` holds the request limits, `constants.py` holds Discord's limits, and `components/` has one module for each Component.
- `tests/` holds the tests. Most of the files in `tests/clyde/` send real messages to Discord.
- `docs/` holds the documentation. Each API page is a `::: clyde.<module>` directive that renders the docstrings of that module.
- `extensions/screenshots.py` holds the examples that the documentation displays.

## Run the checks

Run every tool through uv. Before you finish a change, run:

```sh
uv run ruff format .
uv run ruff check .
uv run ty check
uv run pytest --cov=clyde --cov-branch --cov-fail-under=100
uv run zensical build --clean
```

- `ruff check` edits files, because `pyproject.toml` sets `fix = true`.
- CI repeats the tests on Python 3.11 through 3.14 with tox. Do not use syntax or standard library features newer than 3.11.

## Test every change

- The tests need `TESTS_WEBHOOK_URL` in `.env`. Without it, `tests/__init__.py` stops every test from loading, including the offline ones. Never print or commit this URL.
- A full run posts real messages to the channel of that webhook and takes several minutes, because every test in a file that sends messages waits one second to avoid rate limits. While you work, run one file or one test, such as `uv run pytest tests/test_markdown.py`. Run the full suite once at the end.
- Coverage of `clyde/` must stay at 100%, branches included. Cover a new branch with a test. Nothing in the code is excluded with `# pragma: no cover`.
- Add a test that sends a message to the matching file in `tests/clyde/`, and take its placeholder values from `tests/clyde/constants.py`. A new file that sends messages needs the autouse `delay` fixture.
- For a test that must not reach Discord, replace the session as `tests/test_transport.py` does, or use a local server as `tests/test_transport_network.py` does.
- For a new limit, add a `pytest.param` to `LIMITS` in `tests/clyde/test_limit.py`. `test_limit` sends a value at the limit to Discord and expects the next value to raise `ValueError`.
- Name a test `test_<object>_<behavior>`, such as `test_webhook_set_content_fail`.

## Follow the code conventions

### Objects

- Every payload object is a `msgspec.Struct` with `kw_only=True`.
- An optional field is `UnsetType | T = msgspec.field(default=UNSET)`. `UNSET` leaves the field out of the payload. Allow `None` only where Discord accepts null, such as an edit that clears a field.
- Write a docstring below each field, and list the field under `Attributes:` in the docstring of the class.
- Change fields through `set_`, `add_`, and `remove_` methods that return `self`. A `remove_` method sets an optional field back to `UNSET`.
- Export public names in `__all__` from `clyde/__init__.py` or `clyde/components/__init__.py`. Start every other name with an underscore.
- Every HTTP method of `Webhook` has an `_async` twin. Change and test both.
- `Seperator` is misspelled in the public API. Keep that spelling.

### Validation

- Nothing is validated when an object is created. `execute` and `edit_message` call `Webhook._validate`, which raises `ValueError` before a request is sent. The one earlier check is the total Component count, which is checked when a Component is added.
- Do not write a limit as a literal. Add a `Final` to `clyde/constants.py` with a docstring and a link to Discord's documentation. Name it `<OBJECT>_<FIELD>_MAX_LENGTH`, `_MAX_COUNT`, `_MAX_VALUE`, or `_MAX_SIZE`.
- Apply a limit on one field with `Annotated[..., Meta(...)]`. `Webhook._validate_limits` enforces it.
- Put a rule that spans several fields, or the whole message, in `Webhook._validate` or one of its helpers.

### Components

To add a Component:

1. Create a module in `clyde/components/` with a subclass of `Component` that sets `kw_only=True` and `tag="<ClassName>"`. Add its type to `ComponentTypes`.
2. Export it from `clyde/components/__init__.py`.
3. Add it to the type alias of each parent that Discord allows, such as `TopLevelComponent` in `clyde/webhook.py` and `ContainerComponent`.
4. If it holds other Components, its `add_` and `remove_` methods must call `_validate_component_addition` and `_synchronize_component_owners`, as `Container.add_component` does. `_iter_components` in `clyde/component.py` must also reach its children. That function follows `components`, `accessory`, `groups`, and `items`.
5. Add `::: clyde.components.<module>` to `docs/component.md`.
6. Add tests, and an example with a screenshot.

### Style

- Annotate everything: parameters, return values, local variables, and `self: Self`.
- Ruff enforces PEP 257 docstrings. Start a docstring of several lines on the line after the opening quotes. Use the sections `Arguments:`, `Returns:`, and `Raises:`, with entries written as `name (type): description` and separated by blank lines.
- Link the page of Discord's documentation in the docstring of each class that represents a Discord object.
- Capitalize Discord's objects in docstrings, comments, and error messages: Webhook, Component, Embed, Text Display.

### Logging

- Log through `_logger` in `clyde/webhook.py`. The library does not set a log level or add an output handler.
- Never log the webhook URL or token, a request or response body, message content, or attachment data. Log counts, lengths, and types instead. `tests/test_logging.py` checks this.
- If you add a record or change its level, update the Logging table in `docs/index.md`.

## Keep the documentation current

- The API reference is built from the docstrings, so keep them accurate when behavior changes.
- `docs/index.md` repeats the features, installation steps, and examples of `README.md`. Change both.
- `docs/transport.md` and the Logging section of `docs/index.md` are written by hand. Update them when the behavior that they describe changes.
- A new module needs a `docs/<module>.md` page with its directive, and a link under API Reference in `docs/index.md`.

## Document visible changes with a screenshot

When you add or change anything that affects how a message looks in Discord, update its example in the documentation as part of the same change. An example is sample code with a screenshot of the result directly below it. Changes with no visible effect, such as validation or transport, do not need one.

- **New feature:** add an example and a screenshot.
- **Changed output:** update the sample code and retake the screenshot.
- **Removed or renamed object:** remove or update its example, and delete unused screenshots.

### Add the example

Examples are functions in `extensions/screenshots.py`. When the documentation is built, that extension adds an Examples section to the end of the object's entry, after Parameters, Returns, and so on. Do not add images to docstrings in `clyde/`, to the pages in `docs/`, or to a separate examples page.

```py
@example("markdown.Markdown.bold")
def markdown_bold(webhook: Webhook) -> None:
    """Bold text."""
    webhook.set_content(f"This is {Markdown.bold('bold')} text.")
```

- The argument is the object's path within the `clyde` package. Choose the most specific object that the screenshot illustrates. The object must have a docstring.
- The function name is the screenshot's file name: `docs/images/examples/markdown_bold.png`. Start it with `message_`, `attachment_`, `component_`, `embed_`, `markdown_`, `poll_`, or `timestamp_`.
- The docstring is the screenshot's alt text. Describe what is visible.
- The body is displayed as the sample code. Show only what is relevant to the screenshot, without imports, webhook setup, or `execute()`.
- Keep lines in the body within 84 columns, or the sample needs horizontal scrolling. Use short variables to shorten long lines.
- If an object has several examples, give each one a `title`, such as `title="Thumbnail:"`.
- If one sample needs several screenshots, such as a closed and an opened menu, pass `screenshots`. See `component_overflow_menu`.

### Take the screenshot

1. Send the message with the webhook in `.env` (`TESTS_WEBHOOK_URL`). Never print or commit this URL.
   - The content must match the sample code. Use placeholder IDs in the sample if the real ones are private.
   - Use the names and avatars from the examples in `README.md`: Heisenberg for plain messages, TARS for components, and Shady for embeds.
   - Set `AllowedMentions(parse=[])` so that nobody is notified.
   - Discord hides the name and avatar on consecutive messages from the same author. Alternate between authors so that every message shows them.
2. Open Discord with the Playwright MCP. Ask the user to log in and open the channel that the webhook posts to.
   - Do not change the theme, window size, or any setting. The existing screenshots use the user's black theme. If the background is a different color, ask the user before you continue.
   - Alt text appears as an **ALT** button only when image descriptions are enabled in the chat settings. Ask the user to enable them if the button is missing.
3. Capture the message at 2x, in a crop 680 CSS pixels wide, with 12 pixels of space above and below it. The PNG must be 1360 pixels wide.
   - Temporarily set `max-width: 680px` on that message's list item so that its content wraps to fit the crop.
   - Wait until every image has loaded and the layout has stopped moving. Move the pointer away from the message.
   - `page.screenshot` follows the display's scale, so use the Chrome DevTools Protocol:

     ```js
     const cdp = await page.context().newCDPSession(page);
     const { data } = await cdp.send("Page.captureScreenshot", {
       format: "png",
       clip: { x, y, width: 680, height, scale: 2 },
     });
     ```

   - Code run through the Playwright MCP cannot write files. Send `data` to a small HTTP server on `127.0.0.1` that saves it.
4. Look at every screenshot before you use it. Retake it if it is cut off or blank, or if it shows a hover state, a popup, a "new messages" line, or another person's message.
5. Ask the user before you delete the messages you sent.

If you cannot take a screenshot, tell the user which one is missing. Do not mock one up, and do not add an example without its screenshot.

### Check the result

```sh
uv run ruff format extensions
uv run ruff check extensions
uv run ty check extensions
uv run zensical build --clean
```

The build fails if an example refers to an object that does not exist, but it does **not** report a missing screenshot. Run `uv run zensical serve` and check each changed entry in the browser: the screenshot loads, it is below its sample code, and the code does not scroll sideways. Restart the server after you edit `extensions/screenshots.py`.

## Write commits

- Use the format `Type(Scope): Summary`, such as `Fix(Webhook): Validate Attachment count`.
- The type is `Feat`, `Fix`, `Docs`, `Test`, `Refactor`, `Chore`, or `CI`.
- The scope is the area that changed, capitalized, such as `Webhook`, `Component`, `Embed`, `Markdown`, `Validation`, or `Deps`. `Docs` can stand without a scope.
- Write the summary in the imperative, capitalized, without a period. Do not add a body.
- Make one change in each commit, together with its tests, documentation, and screenshots.
- Do not change `version` in `pyproject.toml`, create a tag, or publish a release unless the user asks.
