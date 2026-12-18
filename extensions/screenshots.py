"""
Place example code and screenshots beside the API documentation they illustrate.

Each example is a function whose body is displayed as sample code, above a screenshot
of the message it creates. Screenshots are stored in docs/images/examples.
"""

import ast
from collections.abc import Callable
from inspect import getsource
from pathlib import Path
from textwrap import dedent, indent
from typing import Any, Final, NamedTuple

from griffe import Docstring, Extension, Module

from clyde import (
    AnsiBackgroundColors,
    AnsiColors,
    CodeBlockLanguages,
    Embed,
    EmbedAuthor,
    EmbedField,
    EmbedFooter,
    EmbedImage,
    EmbedThumbnail,
    Emoji,
    GuildNavigationTypes,
    Markdown,
    Poll,
    PollAnswer,
    PollMediaAnswer,
    PollMediaQuestion,
    Timestamp,
    Webhook,
)
from clyde.components import (
    ActionRow,
    Collapsible,
    CollapsibleItem,
    Container,
    File,
    LinkButton,
    LinkMenuActionItem,
    MediaGallery,
    MediaGalleryItem,
    OverflowMenu,
    OverflowMenuGroup,
    Section,
    Seperator,
    SeperatorSpacing,
    TextDisplay,
    Thumbnail,
    ThumbnailSizes,
    UnfurledMediaItem,
)
from clyde.webhook import MessageFlags


class Screenshot(NamedTuple):
    """Represent a screenshot stored in docs/images/examples."""

    name: str
    """File name of the screenshot, without its extension."""

    alt: str
    """Alt text for the screenshot."""

    caption: str | None = None
    """Text displayed above the screenshot."""


class Example(NamedTuple):
    """Represent sample code and the screenshots of its result."""

    function: Callable[..., None]
    """Function whose body is the sample code."""

    title: str | None
    """Text displayed above the sample code."""

    screenshots: tuple[Screenshot, ...]
    """Screenshots displayed below the sample code."""


EXAMPLES: Final[dict[str, list[Example]]] = {}
"""Examples for each documented object, keyed by its path within the package."""

_ALT_CAPTION: Final[str] = (
    "Discord displays the **ALT** button to users who enable image descriptions in "
    "their chat settings."
)


def example(
    *paths: str, title: str | None = None, screenshots: tuple[Screenshot, ...] = ()
) -> Callable[[Callable[..., None]], Callable[..., None]]:
    """
    Register a function as an example for one or more documented objects.

    Arguments:
        paths (str): Paths of the documented objects within the package.

        title (str | None): Text displayed above the sample code.

        screenshots (tuple[Screenshot, ...]): Screenshots of the result. Default is the
            screenshot with the function's name, using its docstring as the alt text.

    Returns:
        decorator (Callable): A decorator that registers the function.
    """

    def decorator(function: Callable[..., None]) -> Callable[..., None]:
        alt: str = (function.__doc__ or "").strip().removesuffix(".")
        default: Screenshot = Screenshot(getattr(function, "__name__"), alt)

        for path in paths:
            EXAMPLES.setdefault(path, []).append(
                Example(function, title, screenshots or (default,))
            )

        return function

    return decorator


class ScreenshotExtension(Extension):
    """Add examples to docstrings when the documentation is built."""

    def on_package(self, *, pkg: Module, **kwargs: Any) -> None:
        """
        Add an Examples section to the end of each illustrated object's docstring.

        Arguments:
            pkg (Module): The package that was loaded.

            kwargs (Any): Unused arguments provided by Griffe.

        Raises:
            KeyError: A documented object does not exist.

            ValueError: A documented object has no docstring.
        """
        if pkg.path != "clyde":
            return

        for path, examples in EXAMPLES.items():
            docstring: Docstring | None = pkg[path].docstring

            if docstring is None:
                raise ValueError(f"{path} has no docstring to illustrate")

            blocks: list[str] = []

            for item in examples:
                if item.title:
                    blocks.append(item.title)

                blocks.append(f"```py\n{self._sample_code(item.function)}\n```")

                for screenshot in item.screenshots:
                    if screenshot.caption:
                        blocks.append(screenshot.caption)

                    blocks.append(
                        f"![{screenshot.alt}](../images/examples/{screenshot.name}.png)"
                    )

            section: str = indent("\n\n".join(blocks), "    ")
            docstring.value = f"{docstring.value.rstrip()}\n\nExamples:\n{section}"

    @staticmethod
    def _sample_code(function: Callable[..., None]) -> str:
        """Return the body of a function, without its docstring."""
        source: str = getsource(function)
        definition: ast.stmt = ast.parse(source).body[0]

        assert isinstance(definition, ast.FunctionDef)

        start: int = definition.body[1].lineno - 1

        return dedent("\n".join(source.splitlines()[start:]))


# Webhook


@example("webhook.MessageFlags.SUPPRESS_EMBEDS", title="Without the flag:")
def message_link_preview(webhook: Webhook) -> None:
    """Message with an automatic preview of a GitHub link."""
    webhook.set_content("https://github.com/EthanC/Clyde")


@example("webhook.MessageFlags.SUPPRESS_EMBEDS", title="With the flag:")
def message_suppress_embeds(webhook: Webhook) -> None:
    """Message with a GitHub link and no preview."""
    webhook.set_content("https://github.com/EthanC/Clyde")
    webhook.set_flag(MessageFlags.SUPPRESS_EMBEDS, True)


@example("webhook.MessageFlags.SUPPRESS_NOTIFICATIONS")
def message_silent(webhook: Webhook) -> None:
    """Message with a muted bell icon beside its timestamp."""
    webhook.set_content("Nobody was notified about this message.")
    webhook.set_flag(MessageFlags.SUPPRESS_NOTIFICATIONS, True)


@example("webhook.Webhook.set_content")
def message_content(webhook: Webhook) -> None:
    """Message with a masked link in its content."""
    webhook.set_content("[Clyde](https://github.com/EthanC/Clyde) says hi!")
    webhook.set_flag(MessageFlags.SUPPRESS_EMBEDS, True)


@example("webhook.Webhook.edit_message")
def message_edited(webhook: Webhook, message_id: str) -> None:
    """Message marked as edited."""
    webhook.set_content("This message was edited to fix a typo.")
    webhook.edit_message(message_id)


@example("webhook.Webhook.add_embed")
def embed_multiple(webhook: Webhook) -> None:
    """Message with three Embeds."""
    webhook.add_embed(
        [
            Embed(description="A message can contain", color="#5865F2"),
            Embed(description="up to 10", color="#57F287"),
            Embed(description="embeds.", color="#EB459E"),
        ]
    )


@example("webhook.Webhook.add_component")
def component_showcase(webhook: Webhook) -> None:
    """Container with a Section, Media Gallery, Collapsible, File, and Action Row."""
    for file in ["blurple.png", "blurple_square.png", "changelog.pdf"]:
        webhook.add_attachment(file, Path(file))

    menu = OverflowMenu(
        groups=[
            OverflowMenuGroup(
                components=[
                    LinkMenuActionItem(
                        label="PyPI", url="https://pypi.org/project/discord-clyde/"
                    )
                ]
            )
        ]
    )
    container = Container(
        accent_color="#5865F2",
        components=[
            Section(
                components=[
                    TextDisplay(content="## Clyde 1.2.0"),
                    TextDisplay(content="Every component in one message."),
                ],
                accessory=Thumbnail(
                    media=UnfurledMediaItem(url="attachment://blurple_square.png")
                ),
            ),
            Seperator(divider=True, spacing=SeperatorSpacing.LARGE),
            MediaGallery(
                items=[
                    MediaGalleryItem(
                        media=UnfurledMediaItem(url="attachment://blurple.png")
                    )
                ]
            ),
            Collapsible(
                items=[
                    CollapsibleItem(
                        label="What changed?",
                        components=[
                            TextDisplay(content="Collapsibles and overflow menus.")
                        ],
                    )
                ]
            ),
            File(file=UnfurledMediaItem(url="attachment://changelog.pdf")),
            ActionRow(
                components=[
                    LinkButton(
                        label="Try Clyde", url="https://github.com/EthanC/Clyde"
                    ),
                    LinkButton(label="Documentation", url="https://clyde.e3n.im/"),
                    menu,
                ]
            ),
        ],
    )
    webhook.add_component(container)


# Components


@example("components.action_row.ActionRow")
def component_action_row(webhook: Webhook) -> None:
    """Three Link Buttons in a row."""
    github = LinkButton(label="GitHub", url="https://github.com/EthanC/Clyde")
    docs = LinkButton(label="Documentation", url="https://clyde.e3n.im/")
    pypi = LinkButton(label="PyPI", url="https://pypi.org/project/discord-clyde/")
    webhook.add_component(ActionRow(components=[github, docs, pypi]))


@example("components.button.LinkButton")
def component_link_button(webhook: Webhook) -> None:
    """Link Buttons with a label, an emoji, a custom emoji, and a disabled state."""
    url = "https://github.com/EthanC/Clyde"
    webhook.add_component(
        ActionRow(
            components=[
                LinkButton(label="Label", url=url),
                LinkButton(label="Emoji", url=url, emoji=Emoji(name="👋")),
                LinkButton(
                    label="Custom emoji",
                    url=url,
                    emoji=Emoji(name="clyde", id="1583301500518666312"),
                ),
                LinkButton(label="Disabled", url=url, disabled=True),
            ]
        )
    )


@example("components.collapsible.Collapsible")
def component_collapsible(webhook: Webhook) -> None:
    """Collapsible with one expanded and two collapsed items."""
    text = TextDisplay(content="A typed Python API for Discord webhooks.")
    button = LinkButton(label="Try Clyde", url="https://github.com/EthanC/Clyde")
    webhook.add_component(
        Collapsible(
            items=[
                CollapsibleItem(
                    label="What is Clyde?",
                    description="An expanded item",
                    expanded=True,
                    components=[text, ActionRow(components=[button])],
                ),
                CollapsibleItem(
                    label="How do I install it?",
                    description="A collapsed item",
                    components=[TextDisplay(content="`uv add discord-clyde`")],
                ),
                CollapsibleItem(
                    label="Which Python versions are supported?",
                    components=[TextDisplay(content="Python 3.11 or later.")],
                ),
            ]
        )
    )


@example("components.container.Container")
def component_container(webhook: Webhook) -> None:
    """Container around a line of text."""
    webhook.add_component(
        Container(
            components=[TextDisplay(content="A container groups components together.")]
        )
    )


@example("components.container.Container.set_accent_color")
def component_container_accent_color(webhook: Webhook) -> None:
    """Container with a colored bar."""
    text = TextDisplay(content="An accent color adds a bar to the container.")
    container = Container(components=[text])
    container.set_accent_color("#5865F2")
    webhook.add_component(container)


@example("components.container.Container.set_spoiler")
def component_container_spoiler(webhook: Webhook) -> None:
    """Container hidden behind a spoiler."""
    container = Container(
        components=[
            TextDisplay(content="### Spoiler"),
            TextDisplay(content="The whole container is hidden."),
        ],
        accent_color="#EB459E",
    )
    container.set_spoiler(True)
    webhook.add_component(container)


@example("components.file.File")
def component_file(webhook: Webhook) -> None:
    """PDF in a File Component."""
    webhook.add_attachment("report.pdf", Path("report.pdf"))
    webhook.add_component(
        [
            TextDisplay(content="The report is ready."),
            File(file=UnfurledMediaItem(url="attachment://report.pdf")),
        ]
    )


@example("components.file.File.set_spoiler")
def component_file_spoiler(webhook: Webhook) -> None:
    """File hidden behind a spoiler."""
    file = File(file=UnfurledMediaItem(url="attachment://ending.pdf"))
    file.set_spoiler(True)
    webhook.add_attachment("ending.pdf", Path("ending.pdf"))
    webhook.add_component([TextDisplay(content="No spoilers."), file])


@example("components.media_gallery.MediaGallery")
def component_media_gallery(webhook: Webhook) -> None:
    """Media Gallery of four images."""
    gallery = MediaGallery(items=[])

    for image in ["blurple.png", "green.png", "yellow.png", "fuchsia.png"]:
        webhook.add_attachment(image, Path(image))
        gallery.add_item(
            MediaGalleryItem(media=UnfurledMediaItem(url=f"attachment://{image}"))
        )

    webhook.add_component(gallery)


@example(
    "components.media_gallery.MediaGalleryItem.set_description",
    screenshots=(
        Screenshot(
            "component_media_gallery_description",
            "Media Gallery image with its alt text open",
            _ALT_CAPTION,
        ),
    ),
)
def component_media_gallery_description(webhook: Webhook) -> None:
    """Media Gallery image with alt text."""
    item = MediaGalleryItem(media=UnfurledMediaItem(url="attachment://green.png"))
    item.set_description("Clyde on a green background")
    webhook.add_attachment("green.png", Path("green.png"))
    webhook.add_component(MediaGallery(items=[item]))


@example("components.media_gallery.MediaGalleryItem.set_spoiler")
def component_media_gallery_spoiler(webhook: Webhook) -> None:
    """Media Gallery with one image hidden behind a spoiler."""
    blurple = UnfurledMediaItem(url="attachment://blurple.png")
    fuchsia = UnfurledMediaItem(url="attachment://fuchsia.png")
    visible = MediaGalleryItem(media=blurple)
    hidden = MediaGalleryItem(media=fuchsia)
    hidden.set_spoiler(True)
    webhook.add_attachment("blurple.png", Path("blurple.png"))
    webhook.add_attachment("fuchsia.png", Path("fuchsia.png"))
    webhook.add_component(MediaGallery(items=[visible, hidden]))


@example(
    "components.overflow_menu.OverflowMenu",
    screenshots=(
        Screenshot(
            "component_overflow_menu",
            "Link Button beside a closed Overflow Menu",
            "Closed:",
        ),
        Screenshot(
            "component_overflow_menu_open",
            "Open Overflow Menu with two labeled groups of links",
            "Opened:",
        ),
    ),
)
def component_overflow_menu(webhook: Webhook) -> None:
    """Link Button beside an Overflow Menu."""
    menu = OverflowMenu(
        groups=[
            OverflowMenuGroup(
                label="Project",
                components=[
                    LinkMenuActionItem(
                        label="GitHub",
                        url="https://github.com/EthanC/Clyde",
                        description="Browse the source",
                        emoji=Emoji(name="🐙"),
                    ),
                    LinkMenuActionItem(
                        label="Documentation",
                        url="https://clyde.e3n.im/",
                        description="Read the API reference",
                        emoji=Emoji(name="📖"),
                    ),
                ],
            ),
            OverflowMenuGroup(
                label="Packages",
                components=[
                    LinkMenuActionItem(
                        label="PyPI", url="https://pypi.org/project/discord-clyde/"
                    ),
                    LinkMenuActionItem(
                        label="Disabled",
                        url="https://pypi.org/project/discord-clyde/",
                        disabled=True,
                    ),
                ],
            ),
        ]
    )
    webhook.add_component(
        ActionRow(
            components=[
                LinkButton(label="Try Clyde", url="https://github.com/EthanC/Clyde"),
                menu,
            ]
        )
    )


@example("components.section.Section", title="Link Button:")
def component_section_button(webhook: Webhook) -> None:
    """Text beside a Link Button."""
    webhook.add_component(
        Section(
            components=[
                TextDisplay(content="**Clyde 1.2.0 is available**"),
                TextDisplay(content="A section places text beside an accessory."),
            ],
            accessory=LinkButton(
                label="Release notes", url="https://github.com/EthanC/Clyde/releases"
            ),
        )
    )


@example("components.section.Section", title="Thumbnail:")
def component_section_thumbnail(webhook: Webhook) -> None:
    """Text beside a Thumbnail."""
    webhook.add_attachment("blurple_square.png", Path("blurple_square.png"))
    webhook.add_component(
        Section(
            components=[
                TextDisplay(content="### Clyde"),
                TextDisplay(content="Build rich Discord Webhook API interactions."),
            ],
            accessory=Thumbnail(
                media=UnfurledMediaItem(url="attachment://blurple_square.png")
            ),
        )
    )


@example("components.section.Section", title="Overflow Menu:")
def component_section_overflow_menu(webhook: Webhook) -> None:
    """Text beside an Overflow Menu."""
    webhook.add_component(
        Section(
            components=[
                TextDisplay(content="**Clyde**"),
                TextDisplay(content="More links are in the menu."),
            ],
            accessory=OverflowMenu(
                groups=[
                    OverflowMenuGroup(
                        components=[
                            LinkMenuActionItem(
                                label="GitHub", url="https://github.com/EthanC/Clyde"
                            )
                        ]
                    )
                ]
            ),
        )
    )


@example("components.seperator.Seperator")
def component_seperator(webhook: Webhook) -> None:
    """Small and large spacing, with and without a divider."""
    webhook.add_component(
        [
            TextDisplay(content="Small spacing with a divider"),
            Seperator(divider=True, spacing=SeperatorSpacing.SMALL),
            TextDisplay(content="Large spacing with a divider"),
            Seperator(divider=True, spacing=SeperatorSpacing.LARGE),
            TextDisplay(content="Large spacing without a divider"),
            Seperator(divider=False, spacing=SeperatorSpacing.LARGE),
            TextDisplay(content="The end"),
        ]
    )


@example("components.text_display.TextDisplay")
def component_text_display(webhook: Webhook) -> None:
    """Text Display with a header and Markdown."""
    webhook.add_component(
        TextDisplay(
            content=(
                "## Text Display\n"
                "Supports **Discord-flavored** *Markdown*, like `content`."
            )
        )
    )


@example("components.thumbnail.ThumbnailSizes")
def component_thumbnail_sizes(webhook: Webhook) -> None:
    """Thumbnails at each available size."""
    webhook.add_attachment("green_square.png", Path("green_square.png"))

    for size in ThumbnailSizes:
        webhook.add_component(
            Section(
                components=[TextDisplay(content=f"`{size.name}`")],
                accessory=Thumbnail(
                    media=UnfurledMediaItem(url="attachment://green_square.png"),
                    size=size,
                ),
            )
        )


@example(
    "components.thumbnail.Thumbnail.set_description",
    screenshots=(
        Screenshot(
            "component_thumbnail_description",
            "Thumbnail with its alt text open",
            _ALT_CAPTION,
        ),
    ),
)
def component_thumbnail_description(webhook: Webhook) -> None:
    """Thumbnail with alt text."""
    media = UnfurledMediaItem(url="attachment://green_square.png")
    thumbnail = Thumbnail(media=media)
    thumbnail.set_description("Clyde on a green background")
    webhook.add_attachment("green_square.png", Path("green_square.png"))
    webhook.add_component(
        Section(
            components=[
                TextDisplay(content="### Clyde"),
                TextDisplay(content="The thumbnail has alt text."),
            ],
            accessory=thumbnail,
        )
    )


@example("components.thumbnail.Thumbnail.set_spoiler")
def component_thumbnail_spoiler(webhook: Webhook) -> None:
    """Thumbnail hidden behind a spoiler."""
    thumbnail = Thumbnail(
        media=UnfurledMediaItem(url="attachment://fuchsia_square.png")
    )
    thumbnail.set_spoiler(True)
    webhook.add_attachment("fuchsia_square.png", Path("fuchsia_square.png"))
    webhook.add_component(
        Section(
            components=[
                TextDisplay(content="### Spoiler"),
                TextDisplay(content="The thumbnail is hidden."),
            ],
            accessory=thumbnail,
        )
    )


# Embed


@example("embed.Embed")
def embed_full(webhook: Webhook) -> None:
    """Embed with an author, title, description, fields, thumbnail, image, and footer."""
    for image in ["blurple_square.png", "green_square.png", "blurple.png"]:
        webhook.add_attachment(image, Path(image))

    embed = Embed(
        title="Clyde 1.2.0",
        url="https://github.com/EthanC/Clyde",
        description="Every part of an embed in one message.",
        color="#5865F2",
        author=EmbedAuthor(
            name="EthanC/Clyde",
            url="https://github.com/EthanC/Clyde",
            icon_url="attachment://blurple_square.png",
        ),
        thumbnail=EmbedThumbnail(url="attachment://green_square.png"),
        image=EmbedImage(url="attachment://blurple.png"),
        footer=EmbedFooter(
            text="Sent with Clyde", icon_url="attachment://blurple_square.png"
        ),
        fields=[
            EmbedField(name="License", value="AGPL-3.0", inline=True),
            EmbedField(name="Python", value="3.11+", inline=True),
        ],
    )
    embed.set_timestamp(1745184030)
    webhook.add_embed(embed)


@example("embed.Embed.set_title")
def embed_basic(webhook: Webhook) -> None:
    """Embed with a linked title and a colored bar."""
    embed = Embed(
        url="https://github.com/EthanC/Clyde",
        description=(
            "Build rich Discord Webhook API interactions with a typed Python API."
        ),
        color="#5865F2",
    )
    embed.set_title("Clyde")
    webhook.add_embed(embed)


@example("embed.Embed.add_image")
def embed_image_gallery(webhook: Webhook) -> None:
    """Embed with four images."""
    url = "https://github.com/EthanC/Clyde"
    embed = Embed(title="Image gallery", url=url, color="#EB459E")

    for image in ["blurple.png", "green.png", "yellow.png", "fuchsia.png"]:
        webhook.add_attachment(image, Path(image))
        embed.add_image(EmbedImage(url=f"attachment://{image}"))

    webhook.add_embed(embed)


@example("embed.EmbedAuthor")
def embed_author(webhook: Webhook) -> None:
    """Embed with an author name and icon."""
    webhook.add_attachment("blurple_square.png", Path("blurple_square.png"))
    webhook.add_embed(
        Embed(
            description="An author appears above the title.",
            color="#5865F2",
            author=EmbedAuthor(
                name="Clyde",
                url="https://github.com/EthanC/Clyde",
                icon_url="attachment://blurple_square.png",
            ),
        )
    )


@example("embed.EmbedField")
def embed_fields(webhook: Webhook) -> None:
    """Embed with three inline fields and one full-width field."""
    webhook.add_embed(
        Embed(
            title="Deployment complete",
            color="#57F287",
            fields=[
                EmbedField(name="Environment", value="Production", inline=True),
                EmbedField(name="Version", value="1.2.0", inline=True),
                EmbedField(name="Duration", value="42 seconds", inline=True),
                EmbedField(
                    name="Notes",
                    value="A field that is not inline uses the full width.",
                ),
            ],
        )
    )


@example("embed.EmbedFooter")
def embed_footer(webhook: Webhook) -> None:
    """Embed with a footer icon, text, and timestamp."""
    embed = Embed(
        description="A footer and timestamp appear at the bottom.",
        color="#57F287",
        footer=EmbedFooter(
            text="Sent with Clyde", icon_url="attachment://green_square.png"
        ),
    )
    embed.set_timestamp(1745184030)
    webhook.add_attachment("green_square.png", Path("green_square.png"))
    webhook.add_embed(embed)


@example("embed.EmbedImage")
def embed_image(webhook: Webhook) -> None:
    """Embed with one image."""
    webhook.add_attachment("yellow.png", Path("yellow.png"))
    webhook.add_embed(
        Embed(
            title="Image",
            color="#FEE75C",
            image=EmbedImage(url="attachment://yellow.png"),
        )
    )


@example("embed.EmbedThumbnail")
def embed_thumbnail(webhook: Webhook) -> None:
    """Embed with a thumbnail."""
    webhook.add_attachment("fuchsia_square.png", Path("fuchsia_square.png"))
    webhook.add_embed(
        Embed(
            title="Thumbnail",
            description="A thumbnail appears beside the title and description.",
            color="#EB459E",
            thumbnail=EmbedThumbnail(url="attachment://fuchsia_square.png"),
        )
    )


# Attachment


@example("attachment.Attachment", title="Image:")
def attachment_image(webhook: Webhook) -> None:
    """Message with one image."""
    webhook.set_content("Here is Clyde.")
    webhook.add_attachment("blurple.png", Path("blurple.png"))


@example("attachment.Attachment", title="Multiple images:")
def attachment_images(webhook: Webhook) -> None:
    """Message with four images in a grid."""
    webhook.set_content("Here is Clyde, four times.")

    for image in ["blurple.png", "green.png", "yellow.png", "fuchsia.png"]:
        webhook.add_attachment(image, Path(image))


@example("attachment.Attachment", title="Text file:")
def attachment_text(webhook: Webhook) -> None:
    """Python file with a highlighted preview."""
    webhook.set_content("Text files include a preview.")
    webhook.add_attachment("example.py", Path("example.py"))


@example("attachment.Attachment", title="Other file:")
def attachment_file(webhook: Webhook) -> None:
    """ZIP file attachment."""
    webhook.set_content("Any other file can be downloaded.")
    webhook.add_attachment("backup.zip", Path("backup.zip"))


@example("attachment.Attachment.set_title")
def attachment_title(webhook: Webhook) -> None:
    """File displayed with a title in place of its filename."""
    webhook.set_content("A title replaces the filename.")
    file = "q4-2026-final-v2.pdf"
    webhook.add_attachment(file, Path(file), title="Quarterly report")


@example(
    "attachment.Attachment.set_description",
    screenshots=(
        Screenshot(
            "attachment_description", "Image with its alt text open", _ALT_CAPTION
        ),
    ),
)
def attachment_description(webhook: Webhook) -> None:
    """Image with alt text."""
    webhook.set_content("A description provides alt text.")
    webhook.add_attachment(
        "green.png", Path("green.png"), description="Clyde on a green background"
    )


@example("attachment.Attachment.set_spoiler")
def attachment_spoiler(webhook: Webhook) -> None:
    """Image hidden behind a spoiler."""
    webhook.set_content("Click to reveal.")
    webhook.add_attachment("fuchsia.png", Path("fuchsia.png"), spoiler=True)


@example("attachment.Attachment.set_waveform", "webhook.MessageFlags.IS_VOICE_MESSAGE")
def attachment_voice_message(webhook: Webhook) -> None:
    """Voice message with a play button, a waveform, and its duration."""
    waveform = bytes(
        [12, 40, 95, 150, 210, 170, 90, 35, 20, 75, 160, 230, 190, 120, 60, 25]
        + [15, 55, 130, 200, 245, 180, 110, 70, 45, 100, 175, 140, 80, 30, 10, 5]
    )

    webhook.set_flag(MessageFlags.IS_VOICE_MESSAGE, True)
    webhook.add_attachment("voice.ogg", Path("voice.ogg"), waveform=waveform)


# Poll


@example("poll.Poll")
def poll_single(webhook: Webhook) -> None:
    """Poll that accepts one answer."""
    webhook.set_poll(
        Poll(
            question=PollMediaQuestion(text="Tabs or spaces?"),
            answers=[
                PollAnswer(poll_media=PollMediaAnswer(text="Tabs")),
                PollAnswer(poll_media=PollMediaAnswer(text="Spaces")),
            ],
            duration=24,
        )
    )


@example("poll.Poll.set_allow_multiselect")
def poll_multiselect(webhook: Webhook) -> None:
    """Poll that accepts several answers."""
    media = [
        PollMediaAnswer(text="Components", emoji=Emoji(name="🧩")),
        PollMediaAnswer(text="Embeds", emoji=Emoji(name="🖼️")),
        PollMediaAnswer(text="Polls", emoji=Emoji(name="📊")),
    ]
    poll = Poll(
        question=PollMediaQuestion(text="Which features do you use?"),
        answers=[PollAnswer(poll_media=answer) for answer in media],
        duration=168,
    )
    poll.set_allow_multiselect(True)
    webhook.set_poll(poll)


# Timestamp


@example("timestamp.TimestampStyles")
def timestamp_styles(webhook: Webhook) -> None:
    """Each Timestamp Style with its output."""
    time = 1745184030
    lines = [
        f"**Short time**: {Timestamp.short_time(time)}",
        f"**Long time**: {Timestamp.long_time(time)}",
        f"**Short date**: {Timestamp.short_date(time)}",
        f"**Long date**: {Timestamp.long_date(time)}",
        f"**Short date time**: {Timestamp.short_date_time(time)}",
        f"**Long date time**: {Timestamp.long_date_time(time)}",
        f"**Short date short time**: {Timestamp.short_date_short_time(time)}",
        f"**Short date medium time**: {Timestamp.short_date_medium_time(time)}",
        f"**Relative time**: {Timestamp.relative_time(time)}",
    ]
    webhook.set_content("\n".join(lines))


# Markdown


@example("markdown.AnsiColors")
def markdown_ansi_colors(webhook: Webhook) -> None:
    """Code block with each ANSI text color."""
    lines = [Markdown.ansi(color.name, color=color) for color in AnsiColors]
    block = Markdown.code_block("\n".join(lines), CodeBlockLanguages.ANSI)
    webhook.set_content(block)


@example("markdown.AnsiBackgroundColors")
def markdown_ansi_backgrounds(webhook: Webhook) -> None:
    """Code block with each ANSI background color."""
    lines = [
        Markdown.ansi(f" {color.name} ", background=color)
        for color in AnsiBackgroundColors
    ]
    block = Markdown.code_block("\n".join(lines), CodeBlockLanguages.ANSI)
    webhook.set_content(block)


@example("markdown.CodeBlockLanguages")
def markdown_code_block_languages(webhook: Webhook) -> None:
    """Highlighted Python, JSON, and diff code blocks."""
    python = 'def greet(name: str) -> str:\n    return f"Hello, {name}!"  # Say hi'
    json = '{\n  "name": "Clyde",\n  "stars": 5,\n  "evil": true\n}'
    diff = (
        "- requests.post(url, json=payload)\n"
        '+ Webhook(url=url, content="Hi!").execute()'
    )
    webhook.set_content(
        "Python"
        + Markdown.code_block(python, CodeBlockLanguages.PYTHON)
        + "JSON"
        + Markdown.code_block(json, CodeBlockLanguages.JSON)
        + "Diff"
        + Markdown.code_block(diff, CodeBlockLanguages.DIFF)
    )


@example("markdown.Markdown.bold")
def markdown_bold(webhook: Webhook) -> None:
    """Bold text."""
    webhook.set_content(f"This is {Markdown.bold('bold')} text.")


@example("markdown.Markdown.italics")
def markdown_italics(webhook: Webhook) -> None:
    """Italic text."""
    webhook.set_content(f"This is {Markdown.italics('italic')} text.")


@example("markdown.Markdown.strikethrough")
def markdown_strikethrough(webhook: Webhook) -> None:
    """Text with a line through it."""
    webhook.set_content(f"This is {Markdown.strikethrough('strikethrough')} text.")


@example("markdown.Markdown.block_quote")
def markdown_block_quote(webhook: Webhook) -> None:
    """Single-line and multi-line block quotes."""
    webhook.set_content(
        "\n".join(
            [
                Markdown.block_quote("A single-line quote", multi_line=False),
                "Regular text",
                Markdown.block_quote(
                    "A multi-line quote\nincludes every line\nafter it"
                ),
            ]
        )
    )


@example("markdown.Markdown.inline_code")
def markdown_inline_code(webhook: Webhook) -> None:
    """Command formatted as inline code."""
    webhook.set_content(
        f"Run {Markdown.inline_code('uv add discord-clyde')} to install."
    )


@example("markdown.Markdown.code_block")
def markdown_code_block(webhook: Webhook) -> None:
    """Code block without syntax highlighting."""
    webhook.set_content(
        Markdown.code_block("A code block\nwithout syntax highlighting")
    )


@example("markdown.Markdown.ansi", title="Styles:")
def markdown_ansi_styles(webhook: Webhook) -> None:
    """Bold, underlined, and combined text."""
    lines = [
        Markdown.ansi("Bold", bold=True),
        Markdown.ansi("Underline", underline=True),
        Markdown.ansi(
            "Bold, underline, and color",
            color=AnsiColors.GREEN,
            bold=True,
            underline=True,
        ),
    ]
    block = Markdown.code_block("\n".join(lines), CodeBlockLanguages.ANSI)
    webhook.set_content(block)


@example("markdown.Markdown.ansi", title="RGB colors:")
def markdown_ansi_rgb(webhook: Webhook) -> None:
    """Text in four RGB colors."""
    colors = ["#5865F2", "#57F287", "#FEE75C", "#EB459E"]
    lines = [Markdown.ansi(color, color=color) for color in colors]
    block = Markdown.code_block("\n".join(lines), CodeBlockLanguages.ANSI)
    webhook.set_content(block)


@example(
    "markdown.Markdown.spoiler",
    screenshots=(
        Screenshot("markdown_spoiler", "Text hidden behind a spoiler", "Hidden:"),
        Screenshot("markdown_spoiler_revealed", "Text after a click", "Revealed:"),
    ),
)
def markdown_spoiler(webhook: Webhook) -> None:
    """Text marked as a spoiler."""
    webhook.set_content(
        f"The password is {Markdown.spoiler('correct horse battery staple')}"
    )


@example("markdown.Markdown.underline")
def markdown_underline(webhook: Webhook) -> None:
    """Underlined text."""
    webhook.set_content(f"This is {Markdown.underline('underlined')} text.")


@example(
    "markdown.Markdown.header_1",
    "markdown.Markdown.header_2",
    "markdown.Markdown.header_3",
)
def markdown_headers(webhook: Webhook) -> None:
    """Headers 1, 2, and 3 above regular text."""
    webhook.set_content(
        "\n".join(
            [
                Markdown.header_1("Header 1"),
                Markdown.header_2("Header 2"),
                Markdown.header_3("Header 3"),
                "Regular text",
            ]
        )
    )


@example("markdown.Markdown.subtext")
def markdown_subtext(webhook: Webhook) -> None:
    """Small, muted text below regular text."""
    webhook.set_content(
        "Regular text\n" + Markdown.subtext("Subtext is small and muted")
    )


@example("markdown.Markdown.masked_link")
def markdown_masked_link(webhook: Webhook) -> None:
    """Link with custom text."""
    link = Markdown.masked_link("documentation", "https://clyde.e3n.im/")
    webhook.set_content(f"Read the {link}.")
    webhook.set_flag(MessageFlags.SUPPRESS_EMBEDS, True)


@example("markdown.Markdown.custom_emoji")
def markdown_custom_emoji(webhook: Webhook) -> None:
    """Message with a custom emoji."""
    webhook.set_content(
        f"{Markdown.custom_emoji('clyde', '1583301500518666312')} says hi!"
    )


@example("markdown.Markdown.user_mention")
def markdown_user_mention(webhook: Webhook) -> None:
    """Message that mentions a user."""
    webhook.set_content(f"Thanks, {Markdown.user_mention('264915286962995210')}!")


@example("markdown.Markdown.role_mention")
def markdown_role_mention(webhook: Webhook) -> None:
    """Message that mentions a role."""
    role = Markdown.role_mention("409995554248982528")
    webhook.set_content(f"Calling all {role}")


@example("markdown.Markdown.channel_mention")
def markdown_channel_mention(webhook: Webhook) -> None:
    """Message that mentions a channel."""
    channel = Markdown.channel_mention("123456789012345678")
    webhook.set_content(f"Continue in {channel}")


@example("markdown.Markdown.slash_command")
def markdown_slash_command(webhook: Webhook) -> None:
    """Message that mentions a slash command."""
    webhook.set_content(
        f"Try {Markdown.slash_command('wordle', '1331353749247234139')}"
    )


@example("markdown.Markdown.guild_navigation")
def markdown_guild_navigation(webhook: Webhook) -> None:
    """Each Guild Navigation link."""
    webhook.set_content(
        "\n".join(Markdown.guild_navigation(type) for type in GuildNavigationTypes)
    )


@example("markdown.Markdown.game_profile")
def markdown_game_profile(webhook: Webhook) -> None:
    """Message that mentions a game."""
    game = Markdown.game_profile("1402418491272986635")
    webhook.set_content(f"Now playing {game}")


@example("markdown.Markdown.bulleted_list")
def markdown_bulleted_list(webhook: Webhook) -> None:
    """Bulleted list with nested items."""
    webhook.set_content(
        Markdown.bulleted_list(
            [
                "Messages",
                {"value": "Content", "indent": 1},
                {"value": "Embeds", "indent": 1},
                "Components",
                {"value": "Containers", "indent": 1},
                {"value": "Sections", "indent": 2},
            ]
        )
    )


@example("markdown.Markdown.numbered_list")
def markdown_numbered_list(webhook: Webhook) -> None:
    """Numbered list with three items."""
    webhook.set_content(
        Markdown.numbered_list(
            ["Install Clyde", "Create a webhook", "Execute the webhook"]
        )
    )
