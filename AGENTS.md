# Agent Instructions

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
