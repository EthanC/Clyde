from collections.abc import Callable
from pathlib import Path
from time import sleep
from typing import Any, cast

import pytest
from niquests import HTTPError, Response

from clyde import (
    AllowedMentions,
    Embed,
    EmbedAuthor,
    EmbedField,
    EmbedFooter,
    EmbedImage,
    EmbedThumbnail,
    Emoji,
    Poll,
    PollAnswer,
    PollMediaAnswer,
    PollMediaQuestion,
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
    TextDisplay,
    Thumbnail,
    UnfurledMediaItem,
)
from clyde.constants import (
    ACTION_ROW_COMPONENT_MAX_COUNT,
    ALLOWED_MENTIONS_ROLE_MAX_COUNT,
    ALLOWED_MENTIONS_USER_MAX_COUNT,
    ATTACHMENT_URL_SCHEME,
    BUTTON_LABEL_MAX_LENGTH,
    BUTTON_URL_MAX_LENGTH,
    COLLAPSIBLE_ITEM_DESCRIPTION_MAX_LENGTH,
    COLLAPSIBLE_ITEM_LABEL_MAX_LENGTH,
    COLLAPSIBLE_ITEM_MAX_COUNT,
    COMPONENT_ID_MAX_VALUE,
    CONTAINER_ACCENT_COLOR_MAX_VALUE,
    EMBED_AUTHOR_NAME_MAX_LENGTH,
    EMBED_COLOR_MAX_VALUE,
    EMBED_DESCRIPTION_MAX_LENGTH,
    EMBED_FIELD_MAX_COUNT,
    EMBED_FIELD_NAME_MAX_LENGTH,
    EMBED_FIELD_VALUE_MAX_LENGTH,
    EMBED_FOOTER_TEXT_MAX_LENGTH,
    EMBED_IMAGE_DESCRIPTION_MAX_LENGTH,
    EMBED_THUMBNAIL_DESCRIPTION_MAX_LENGTH,
    EMBED_TITLE_MAX_LENGTH,
    EMBED_URL_MAX_LENGTH,
    MEDIA_GALLERY_ITEM_DESCRIPTION_MAX_LENGTH,
    MEDIA_GALLERY_ITEM_MAX_COUNT,
    MENU_ACTION_ITEM_DESCRIPTION_MAX_LENGTH,
    MENU_ACTION_ITEM_LABEL_MAX_LENGTH,
    MENU_ACTION_ITEM_URL_MAX_LENGTH,
    MESSAGE_ACTION_ROW_MAX_COUNT,
    MESSAGE_ATTACHMENT_MAX_COUNT,
    MESSAGE_CONTENT_MAX_LENGTH,
    MESSAGE_EMBED_TEXT_MAX_LENGTH,
    MESSAGE_TEXT_DISPLAY_CONTENT_MAX_LENGTH,
    MESSAGE_TEXT_MAX_SIZE,
    OVERFLOW_MENU_GROUP_LABEL_MAX_LENGTH,
    OVERFLOW_MENU_GROUP_MAX_COUNT,
    POLL_ANSWER_MAX_COUNT,
    POLL_ANSWER_TEXT_MAX_LENGTH,
    POLL_DURATION_MAX_VALUE,
    POLL_QUESTION_TEXT_MAX_LENGTH,
    SECTION_COMPONENT_MAX_COUNT,
    TEXT_DISPLAY_CONTENT_MAX_LENGTH,
    THUMBNAIL_DESCRIPTION_MAX_LENGTH,
    UNFURLED_MEDIA_ITEM_URL_MAX_LENGTH,
    WEBHOOK_APPLIED_TAG_MAX_COUNT,
    WEBHOOK_AVATAR_URL_MAX_LENGTH,
    WEBHOOK_THREAD_NAME_MAX_LENGTH,
    WEBHOOK_USERNAME_FORBIDDEN_NAMES,
    WEBHOOK_USERNAME_FORBIDDEN_SUBSTRINGS,
    WEBHOOK_USERNAME_MAX_LENGTH,
)

from .constants import (
    FLOAT_TEST_DELAY,
    STRING_EMOJI,
    STRING_ID_ROLE,
    STRING_SHORT,
    STRING_URL_GITHUB,
    STRING_URL_ICON_1,
    STRING_URL_IMAGE_1,
    STRING_URL_WEBHOOK,
    STRING_WORD,
)


@pytest.fixture(autouse=True)
def delay() -> None:
    """Sleep between test-cases to prevent rate-limiting."""
    sleep(FLOAT_TEST_DELAY)


def _text(length: int) -> str:
    """Return text of an exact length."""
    return "x" * length


def _ids(count: int) -> list[str]:
    """Return a number of distinct snowflakes."""
    return [str(int(STRING_ID_ROLE) + index) for index in range(count)]


def _url(length: int) -> str:
    """Return a URL of an exact length."""
    return STRING_URL_GITHUB + "/" + _text(length - len(STRING_URL_GITHUB) - 1)


def _button(
    label: str = STRING_WORD, url: str = STRING_URL_GITHUB, **fields: Any
) -> LinkButton:
    """Return a Link Button with the given fields."""
    return LinkButton(label=label, url=url, **fields)


def _menu_item(
    label: str = STRING_WORD, url: str = STRING_URL_GITHUB, **fields: Any
) -> LinkMenuActionItem:
    """Return a Link Menu Action Item with the given fields."""
    return LinkMenuActionItem(label=label, url=url, **fields)


def _collapsible_item(label: str = STRING_WORD, **fields: Any) -> CollapsibleItem:
    """Return a Collapsible Item with the given fields."""
    return CollapsibleItem(
        label=label, components=[TextDisplay(content=STRING_WORD)], **fields
    )


def _message(**fields: Any) -> Webhook:
    """Return a Webhook that sends content alongside the given fields."""
    return Webhook(url=STRING_URL_WEBHOOK, content=STRING_SHORT, **fields)


def _embed(**fields: Any) -> Webhook:
    """Return a Webhook that sends an Embed with the given fields."""
    return Webhook(url=STRING_URL_WEBHOOK, embeds=[Embed(**fields)])


def _gallery(image: EmbedImage) -> Webhook:
    """Return a Webhook that sends the given image as the second image of a gallery."""
    embed: Embed = Embed(title=STRING_WORD, url=STRING_URL_GITHUB)
    embed.add_image([EmbedImage(url=STRING_URL_IMAGE_1), image])

    return Webhook(url=STRING_URL_WEBHOOK, embeds=[embed])


def _poll(
    question: str = STRING_WORD,
    answer: str = STRING_WORD,
    answers: int = 1,
    **fields: Any,
) -> Webhook:
    """Return a Webhook that sends a Poll."""
    return Webhook(
        url=STRING_URL_WEBHOOK,
        poll=Poll(
            question=PollMediaQuestion(text=question),
            answers=[
                PollAnswer(poll_media=PollMediaAnswer(text=answer))
                for _ in range(answers)
            ],
            **fields,
        ),
    )


def _components(*components: Any) -> Webhook:
    """Return a Webhook that sends the given Components."""
    return Webhook(url=STRING_URL_WEBHOOK).add_component(list(components))


def _container(accent_color: str | int) -> Webhook:
    """Return a Webhook that sends a Container with the given accent color."""
    return _components(
        Container(
            components=[TextDisplay(content=STRING_WORD)], accent_color=accent_color
        )
    )


def _thumbnail(description: str) -> Webhook:
    """Return a Webhook that sends a Thumbnail with the given alt text."""
    return _components(
        Section(
            components=[TextDisplay(content=STRING_WORD)],
            accessory=Thumbnail(
                media=UnfurledMediaItem(url=STRING_URL_ICON_1), description=description
            ),
        )
    )


def _media_gallery(description: str) -> Webhook:
    """Return a Webhook that sends a Media Gallery Item with the given alt text."""
    return _components(
        MediaGallery(
            items=[
                MediaGalleryItem(
                    media=UnfurledMediaItem(url=STRING_URL_IMAGE_1),
                    description=description,
                )
            ]
        )
    )


def _overflow_menu(*groups: OverflowMenuGroup) -> Webhook:
    """Return a Webhook that sends an Overflow Menu with the given groups."""
    return _components(ActionRow(components=[OverflowMenu(groups=list(groups))]))


LIMITS: list[Any] = [
    pytest.param(
        MESSAGE_CONTENT_MAX_LENGTH,
        lambda size: Webhook(url=STRING_URL_WEBHOOK, content=_text(size)),
        id="MESSAGE_CONTENT_MAX_LENGTH",
    ),
    pytest.param(
        WEBHOOK_USERNAME_MAX_LENGTH,
        lambda size: _message(username=_text(size)),
        id="WEBHOOK_USERNAME_MAX_LENGTH",
    ),
    pytest.param(
        WEBHOOK_AVATAR_URL_MAX_LENGTH,
        lambda size: _message(avatar_url=_url(size)),
        id="WEBHOOK_AVATAR_URL_MAX_LENGTH",
    ),
    pytest.param(
        EMBED_URL_MAX_LENGTH,
        lambda size: _embed(title=STRING_WORD, url=_url(size)),
        id="EMBED_URL_MAX_LENGTH",
    ),
    pytest.param(
        EMBED_URL_MAX_LENGTH,
        lambda size: _embed(image=EmbedImage(url=_url(size))),
        id="EMBED_URL_MAX_LENGTH-image",
    ),
    pytest.param(
        EMBED_URL_MAX_LENGTH,
        lambda size: _embed(thumbnail=EmbedThumbnail(url=_url(size))),
        id="EMBED_URL_MAX_LENGTH-thumbnail",
    ),
    pytest.param(
        EMBED_URL_MAX_LENGTH,
        lambda size: _embed(author=EmbedAuthor(name=STRING_WORD, url=_url(size))),
        id="EMBED_URL_MAX_LENGTH-author",
    ),
    pytest.param(
        EMBED_URL_MAX_LENGTH,
        lambda size: _embed(author=EmbedAuthor(name=STRING_WORD, icon_url=_url(size))),
        id="EMBED_URL_MAX_LENGTH-author-icon",
    ),
    pytest.param(
        EMBED_URL_MAX_LENGTH,
        lambda size: _embed(footer=EmbedFooter(text=STRING_WORD, icon_url=_url(size))),
        id="EMBED_URL_MAX_LENGTH-footer-icon",
    ),
    pytest.param(
        UNFURLED_MEDIA_ITEM_URL_MAX_LENGTH,
        lambda size: _components(
            MediaGallery(
                items=[MediaGalleryItem(media=UnfurledMediaItem(url=_url(size)))]
            )
        ),
        id="UNFURLED_MEDIA_ITEM_URL_MAX_LENGTH",
    ),
    pytest.param(
        ALLOWED_MENTIONS_ROLE_MAX_COUNT,
        lambda size: _message(allowed_mentions=AllowedMentions(roles=_ids(size))),
        id="ALLOWED_MENTIONS_ROLE_MAX_COUNT",
    ),
    pytest.param(
        ALLOWED_MENTIONS_USER_MAX_COUNT,
        lambda size: _message(allowed_mentions=AllowedMentions(users=_ids(size))),
        id="ALLOWED_MENTIONS_USER_MAX_COUNT",
    ),
    pytest.param(
        WEBHOOK_APPLIED_TAG_MAX_COUNT,
        lambda size: _message(applied_tags=_ids(size)),
        id="WEBHOOK_APPLIED_TAG_MAX_COUNT",
    ),
    pytest.param(
        EMBED_TITLE_MAX_LENGTH,
        lambda size: _embed(title=_text(size)),
        id="EMBED_TITLE_MAX_LENGTH",
    ),
    pytest.param(
        EMBED_DESCRIPTION_MAX_LENGTH,
        lambda size: _embed(description=_text(size)),
        id="EMBED_DESCRIPTION_MAX_LENGTH",
    ),
    pytest.param(
        EMBED_COLOR_MAX_VALUE,
        lambda size: _embed(title=STRING_WORD, color=size),
        id="EMBED_COLOR_MAX_VALUE",
    ),
    pytest.param(
        EMBED_FIELD_MAX_COUNT,
        lambda size: _embed(
            fields=[EmbedField(name=STRING_WORD, value=STRING_WORD)] * size
        ),
        id="EMBED_FIELD_MAX_COUNT",
    ),
    pytest.param(
        EMBED_FIELD_NAME_MAX_LENGTH,
        lambda size: _embed(fields=[EmbedField(name=_text(size), value=STRING_WORD)]),
        id="EMBED_FIELD_NAME_MAX_LENGTH",
    ),
    pytest.param(
        EMBED_FIELD_VALUE_MAX_LENGTH,
        lambda size: _embed(fields=[EmbedField(name=STRING_WORD, value=_text(size))]),
        id="EMBED_FIELD_VALUE_MAX_LENGTH",
    ),
    pytest.param(
        EMBED_FOOTER_TEXT_MAX_LENGTH,
        lambda size: _embed(footer=EmbedFooter(text=_text(size))),
        id="EMBED_FOOTER_TEXT_MAX_LENGTH",
    ),
    pytest.param(
        EMBED_AUTHOR_NAME_MAX_LENGTH,
        lambda size: _embed(author=EmbedAuthor(name=_text(size))),
        id="EMBED_AUTHOR_NAME_MAX_LENGTH",
    ),
    pytest.param(
        EMBED_IMAGE_DESCRIPTION_MAX_LENGTH,
        lambda size: _embed(
            image=EmbedImage(url=STRING_URL_IMAGE_1, description=_text(size))
        ),
        id="EMBED_IMAGE_DESCRIPTION_MAX_LENGTH",
    ),
    pytest.param(
        EMBED_IMAGE_DESCRIPTION_MAX_LENGTH,
        lambda size: _gallery(
            EmbedImage(url=STRING_URL_IMAGE_1, description=_text(size))
        ),
        id="EMBED_IMAGE_DESCRIPTION_MAX_LENGTH-gallery",
    ),
    pytest.param(
        EMBED_THUMBNAIL_DESCRIPTION_MAX_LENGTH,
        lambda size: _embed(
            thumbnail=EmbedThumbnail(url=STRING_URL_ICON_1, description=_text(size))
        ),
        id="EMBED_THUMBNAIL_DESCRIPTION_MAX_LENGTH",
    ),
    pytest.param(
        POLL_QUESTION_TEXT_MAX_LENGTH,
        lambda size: _poll(question=_text(size)),
        id="POLL_QUESTION_TEXT_MAX_LENGTH",
    ),
    pytest.param(
        POLL_ANSWER_TEXT_MAX_LENGTH,
        lambda size: _poll(answer=_text(size)),
        id="POLL_ANSWER_TEXT_MAX_LENGTH",
    ),
    pytest.param(
        POLL_ANSWER_MAX_COUNT,
        lambda size: _poll(answers=size),
        id="POLL_ANSWER_MAX_COUNT",
    ),
    pytest.param(
        POLL_DURATION_MAX_VALUE,
        lambda size: _poll(duration=size),
        id="POLL_DURATION_MAX_VALUE",
    ),
    pytest.param(
        COMPONENT_ID_MAX_VALUE,
        lambda size: _components(TextDisplay(content=STRING_WORD, id=size)),
        id="COMPONENT_ID_MAX_VALUE",
    ),
    pytest.param(
        ACTION_ROW_COMPONENT_MAX_COUNT,
        lambda size: _components(
            ActionRow(components=[_button() for _ in range(size)])
        ),
        id="ACTION_ROW_COMPONENT_MAX_COUNT",
    ),
    pytest.param(
        BUTTON_LABEL_MAX_LENGTH,
        lambda size: _components(ActionRow(components=[_button(label=_text(size))])),
        id="BUTTON_LABEL_MAX_LENGTH",
    ),
    pytest.param(
        TEXT_DISPLAY_CONTENT_MAX_LENGTH,
        lambda size: _components(TextDisplay(content=_text(size))),
        id="TEXT_DISPLAY_CONTENT_MAX_LENGTH",
    ),
    pytest.param(
        BUTTON_URL_MAX_LENGTH,
        lambda size: _components(ActionRow(components=[_button(url=_url(size))])),
        id="BUTTON_URL_MAX_LENGTH",
    ),
    pytest.param(
        SECTION_COMPONENT_MAX_COUNT,
        lambda size: _components(
            Section(
                components=[TextDisplay(content=STRING_WORD) for _ in range(size)],
                accessory=_button(),
            )
        ),
        id="SECTION_COMPONENT_MAX_COUNT",
    ),
    pytest.param(
        CONTAINER_ACCENT_COLOR_MAX_VALUE,
        lambda size: _container(size),
        id="CONTAINER_ACCENT_COLOR_MAX_VALUE",
    ),
    pytest.param(
        THUMBNAIL_DESCRIPTION_MAX_LENGTH,
        lambda size: _thumbnail(_text(size)),
        id="THUMBNAIL_DESCRIPTION_MAX_LENGTH",
    ),
    pytest.param(
        MEDIA_GALLERY_ITEM_DESCRIPTION_MAX_LENGTH,
        lambda size: _media_gallery(_text(size)),
        id="MEDIA_GALLERY_ITEM_DESCRIPTION_MAX_LENGTH",
    ),
    pytest.param(
        MEDIA_GALLERY_ITEM_MAX_COUNT,
        lambda size: _components(
            MediaGallery(
                items=[
                    MediaGalleryItem(media=UnfurledMediaItem(url=STRING_URL_IMAGE_1))
                    for _ in range(size)
                ]
            )
        ),
        id="MEDIA_GALLERY_ITEM_MAX_COUNT",
    ),
    pytest.param(
        COLLAPSIBLE_ITEM_MAX_COUNT,
        lambda size: _components(
            Collapsible(items=[_collapsible_item() for _ in range(size)])
        ),
        id="COLLAPSIBLE_ITEM_MAX_COUNT",
    ),
    pytest.param(
        COLLAPSIBLE_ITEM_LABEL_MAX_LENGTH,
        lambda size: _components(
            Collapsible(items=[_collapsible_item(label=_text(size))])
        ),
        id="COLLAPSIBLE_ITEM_LABEL_MAX_LENGTH",
    ),
    pytest.param(
        COLLAPSIBLE_ITEM_DESCRIPTION_MAX_LENGTH,
        lambda size: _components(
            Collapsible(items=[_collapsible_item(description=_text(size))])
        ),
        id="COLLAPSIBLE_ITEM_DESCRIPTION_MAX_LENGTH",
    ),
    pytest.param(
        OVERFLOW_MENU_GROUP_LABEL_MAX_LENGTH,
        lambda size: _overflow_menu(
            OverflowMenuGroup(label=_text(size), components=[_menu_item()])
        ),
        id="OVERFLOW_MENU_GROUP_LABEL_MAX_LENGTH",
    ),
    pytest.param(
        MENU_ACTION_ITEM_LABEL_MAX_LENGTH,
        lambda size: _overflow_menu(
            OverflowMenuGroup(components=[_menu_item(label=_text(size))])
        ),
        id="MENU_ACTION_ITEM_LABEL_MAX_LENGTH",
    ),
    pytest.param(
        MENU_ACTION_ITEM_DESCRIPTION_MAX_LENGTH,
        lambda size: _overflow_menu(
            OverflowMenuGroup(components=[_menu_item(description=_text(size))])
        ),
        id="MENU_ACTION_ITEM_DESCRIPTION_MAX_LENGTH",
    ),
    pytest.param(
        MENU_ACTION_ITEM_URL_MAX_LENGTH,
        lambda size: _overflow_menu(
            OverflowMenuGroup(components=[_menu_item(url=_url(size))])
        ),
        id="MENU_ACTION_ITEM_URL_MAX_LENGTH",
    ),
]


@pytest.mark.parametrize(("limit", "build"), LIMITS)
def test_limit(limit: int, build: Callable[[int], Webhook]) -> None:
    """
    A test-case to validate that Discord accepts a value at its limit, and that a value
    beyond its limit is rejected before execution.
    """
    res: Response = build(limit).execute()

    assert isinstance(res, Response) and res.ok

    with pytest.raises(ValueError, match=rf"is invalid: .* <= {limit}\b"):
        build(limit + 1).execute()


def test_limit_overflow_menu_groups() -> None:
    """
    A test-case to validate that Discord accepts the maximum number of Overflow Menu
    Groups. Each group requires a Menu Action Item, so the total Menu Action Item limit
    is always exceeded alongside the group limit.
    """
    res: Response = _overflow_menu(
        *[
            OverflowMenuGroup(components=[_menu_item()])
            for _ in range(OVERFLOW_MENU_GROUP_MAX_COUNT)
        ]
    ).execute()

    assert isinstance(res, Response) and res.ok


def _embeds(footer: int) -> Webhook:
    """
    Return a Webhook that sends Embeds which fill every text limit, alongside a second
    Embed with footer text of the given length.
    """
    return Webhook(
        url=STRING_URL_WEBHOOK,
        embeds=[
            Embed(
                title=_text(EMBED_TITLE_MAX_LENGTH),
                description=_text(EMBED_DESCRIPTION_MAX_LENGTH),
                author=EmbedAuthor(name=_text(EMBED_AUTHOR_NAME_MAX_LENGTH)),
                fields=[
                    EmbedField(
                        name=_text(EMBED_FIELD_NAME_MAX_LENGTH),
                        value=_text(EMBED_FIELD_VALUE_MAX_LENGTH),
                    )
                ],
            ),
            Embed(
                # Surrounding whitespace and alt text do not count toward the total
                footer=EmbedFooter(text=f"  {_text(footer)}  "),
                image=EmbedImage(url=STRING_URL_IMAGE_1, description=STRING_SHORT),
            ),
        ],
    )


def test_limit_embed_total() -> None:
    """
    A test-case to validate that Discord accepts Embeds which reach the total character
    limit of a message, and that exceeding it is rejected before execution.
    """
    remaining: int = MESSAGE_EMBED_TEXT_MAX_LENGTH - (
        EMBED_TITLE_MAX_LENGTH
        + EMBED_DESCRIPTION_MAX_LENGTH
        + EMBED_AUTHOR_NAME_MAX_LENGTH
        + EMBED_FIELD_NAME_MAX_LENGTH
        + EMBED_FIELD_VALUE_MAX_LENGTH
    )

    res: Response = _embeds(remaining).execute()

    assert isinstance(res, Response) and res.ok

    with pytest.raises(ValueError, match="characters across all Embeds"):
        _embeds(remaining + 1).execute()


def _text_displays(nested: int) -> Webhook:
    """
    Return a Webhook that fills the Text Display total with one top-level Text Display
    and a nested one of the given length.
    """
    half: int = MESSAGE_TEXT_DISPLAY_CONTENT_MAX_LENGTH // 2

    return _components(
        # Surrounding whitespace does not count toward the total
        TextDisplay(content=f"  {_text(half)}  "),
        Container(
            components=[
                Section(
                    components=[TextDisplay(content=_text(nested))], accessory=_button()
                )
            ]
        ),
    )


def test_limit_text_display_total() -> None:
    """
    A test-case to validate that Discord accepts Text Displays which reach the total
    character limit of a message, and that exceeding it is rejected before execution.
    """
    half: int = MESSAGE_TEXT_DISPLAY_CONTENT_MAX_LENGTH // 2

    res: Response = _text_displays(half).execute()

    assert isinstance(res, Response) and res.ok

    with pytest.raises(ValueError, match="characters across all Text Displays"):
        _text_displays(half + 1).execute()


def test_limit_text_size() -> None:
    """
    A test-case to validate that Discord accepts multi-byte text which approaches the
    size limit of a message, and that text over the limit is rejected before execution,
    even though it is within every character limit.
    """
    character: str = "\u20ac"
    size: int = len(character.encode())

    # Discord's threshold falls as the name and avatar of the Webhook grow
    accepted: int = (MESSAGE_TEXT_MAX_SIZE - 240) // size
    alt_text: str = character * (EMBED_IMAGE_DESCRIPTION_MAX_LENGTH // 4)

    res: Response = _components(TextDisplay(content=character * accepted)).execute()

    assert isinstance(res, Response) and res.ok

    for webhook in (
        _components(TextDisplay(content=character * TEXT_DISPLAY_CONTENT_MAX_LENGTH)),
        _embed(description=character * EMBED_DESCRIPTION_MAX_LENGTH),
        Webhook(
            url=STRING_URL_WEBHOOK,
            content=character * MESSAGE_CONTENT_MAX_LENGTH,
            embeds=[
                Embed(
                    image=EmbedImage(url=STRING_URL_IMAGE_1, description=alt_text),
                    thumbnail=EmbedThumbnail(
                        url=STRING_URL_ICON_1, description=alt_text
                    ),
                )
            ],
        ),
    ):
        with pytest.raises(
            ValueError, match=f"which exceeds the {MESSAGE_TEXT_MAX_SIZE:,} bytes"
        ):
            webhook.execute()


def test_limit_thread_name() -> None:
    """
    A test-case to validate that Discord accepts the length of a thread name at its
    limit, and that a longer name is rejected before execution. The test channel is not
    a forum, so Discord still refuses to create the thread.
    """
    with pytest.raises(HTTPError) as caught:
        _message(thread_name=_text(WEBHOOK_THREAD_NAME_MAX_LENGTH)).execute()

    assert caught.value.response is not None
    assert "forum channels" in str(caught.value.response.json()["message"])

    with pytest.raises(ValueError, match=r"is invalid: .* <= 100\b"):
        _message(thread_name=_text(WEBHOOK_THREAD_NAME_MAX_LENGTH + 1)).execute()


def test_limit_ignores_surrounding_whitespace() -> None:
    """
    A test-case to validate that surrounding whitespace does not count toward a limit,
    as Discord trims it before measuring text.
    """
    content: str = f"  {_text(MESSAGE_CONTENT_MAX_LENGTH)}  "
    title: str = f"\n{_text(EMBED_TITLE_MAX_LENGTH)}\n"
    label: str = f" {_text(BUTTON_LABEL_MAX_LENGTH)} "

    message: Response = Webhook(
        url=STRING_URL_WEBHOOK, content=content, embeds=[Embed(title=title)]
    ).execute()
    components: Response = _components(
        ActionRow(components=[_button(label=label)])
    ).execute()

    assert isinstance(message, Response) and message.ok
    assert isinstance(components, Response) and components.ok


def test_limit_measures_media_alt_text_as_sent() -> None:
    """
    A test-case to validate that the alt text of Component media is measured with its
    surrounding whitespace, as Discord does not trim it.
    """
    thumbnail: Response = _thumbnail(" ").execute()
    media_gallery: Response = _media_gallery(" ").execute()

    assert isinstance(thumbnail, Response) and thumbnail.ok
    assert isinstance(media_gallery, Response) and media_gallery.ok

    with pytest.raises(ValueError, match="Webhook components is invalid"):
        _thumbnail(f" {_text(THUMBNAIL_DESCRIPTION_MAX_LENGTH)}").execute()

    with pytest.raises(ValueError, match="Webhook components is invalid"):
        _media_gallery(f" {_text(MEDIA_GALLERY_ITEM_DESCRIPTION_MAX_LENGTH)}").execute()


def _action_rows(count: int) -> list[Any]:
    """Return a number of Action Rows, each containing a Link Button."""
    return [ActionRow(components=[_button()]) for _ in range(count)]


def test_limit_legacy_action_rows() -> None:
    """
    A test-case to validate that Discord accepts the maximum number of Action Rows in a
    message without the IS_COMPONENTS_V2 flag, and that exceeding it is rejected before
    execution.
    """
    res: Response = _message(
        components=_action_rows(MESSAGE_ACTION_ROW_MAX_COUNT)
    ).execute()

    assert isinstance(res, Response) and res.ok

    with pytest.raises(ValueError, match="without the IS_COMPONENTS_V2 flag"):
        _message(components=_action_rows(MESSAGE_ACTION_ROW_MAX_COUNT + 1)).execute()


def test_limit_legacy_component_types() -> None:
    """
    A test-case to validate that a message without the IS_COMPONENTS_V2 flag only
    accepts Action Rows of Link Buttons, and that other Components are rejected before
    execution.
    """
    text: TextDisplay = TextDisplay(content=STRING_WORD)

    for component in (
        text,
        Section(components=[text], accessory=_button()),
        MediaGallery(
            items=[MediaGalleryItem(media=UnfurledMediaItem(url=STRING_URL_IMAGE_1))]
        ),
        Seperator(),
        Container(components=[text]),
        Collapsible(items=[_collapsible_item()]),
        ActionRow(
            components=[
                OverflowMenu(groups=[OverflowMenuGroup(components=[_menu_item()])])
            ]
        ),
    ):
        with pytest.raises(ValueError, match="only support Action Rows and Link"):
            _message(components=[component]).execute()


def test_limit_legacy_action_rows_edit() -> None:
    """
    A test-case to validate that the Action Row limit does not apply when editing a
    message, as an edited message keeps its IS_COMPONENTS_V2 flag.
    """
    components: list[Any] = _action_rows(MESSAGE_ACTION_ROW_MAX_COUNT + 1)

    message_id: str = _components(*components).set_wait(True).execute().json()["id"]
    res: Response = Webhook(url=STRING_URL_WEBHOOK, components=components).edit_message(
        message_id
    )

    assert isinstance(res, Response) and res.ok
    assert len(res.json()["components"]) == MESSAGE_ACTION_ROW_MAX_COUNT + 1


def _attachments(webhook: Webhook, count: int) -> Webhook:
    """Add a number of file Attachments to a Webhook."""
    for index in range(count):
        webhook.add_attachment(f"{index}.txt", STRING_SHORT.encode())

    return webhook


def test_limit_attachments() -> None:
    """
    A test-case to validate that Discord accepts the maximum number of Attachments in a
    message, and that exceeding it is rejected before execution.
    """
    res: Response = _attachments(_message(), MESSAGE_ATTACHMENT_MAX_COUNT).execute()

    assert isinstance(res, Response) and res.ok

    with pytest.raises(ValueError, match="more than 10 Attachments"):
        _attachments(_message(), MESSAGE_ATTACHMENT_MAX_COUNT + 1).execute()


def test_limit_attachments_edit() -> None:
    """
    A test-case to validate that the Attachments retained by an edit count toward the
    maximum number of Attachments in a message.
    """
    message: dict[str, Any] = (
        _attachments(_message(), MESSAGE_ATTACHMENT_MAX_COUNT - 1)
        .set_wait(True)
        .execute()
        .json()
    )
    editor: Webhook = Webhook(url=STRING_URL_WEBHOOK)

    for attachment in message["attachments"]:
        editor.retain_attachment(attachment["id"])

    res: Response = _attachments(editor, 1).edit_message(message["id"])

    assert isinstance(res, Response) and res.ok
    assert len(res.json()["attachments"]) == MESSAGE_ATTACHMENT_MAX_COUNT

    with pytest.raises(ValueError, match="more than 10 Attachments"):
        _attachments(editor, 1).edit_message(message["id"])


def test_limit_file_attachment_scheme() -> None:
    """
    A test-case to validate that Discord accepts a File Component which references an
    uploaded file, and that any other URL is rejected before execution.
    """
    filename: str = "limit.txt"

    res: Response = (
        _components(
            File(file=UnfurledMediaItem(url=f"{ATTACHMENT_URL_SCHEME}{filename}")),
            # Discord ignores surrounding whitespace and the case of the scheme
            File(
                file=UnfurledMediaItem(
                    url=f" {ATTACHMENT_URL_SCHEME.upper()}{filename} "
                )
            ),
        )
        .add_attachment(filename, STRING_SHORT.encode())
        .execute()
    )

    assert isinstance(res, Response) and res.ok

    for file in (UnfurledMediaItem(url=STRING_URL_IMAGE_1), UnfurledMediaItem()):
        with pytest.raises(
            ValueError, match="File Components only support attachment://"
        ):
            _components(File(file=file)).execute()


def _references(url: str) -> Webhook:
    """
    Return a Webhook that references an Attachment from a File, a Thumbnail, and a Media
    Gallery Component.
    """
    media: UnfurledMediaItem = UnfurledMediaItem(url=url)

    return _components(
        File(file=media),
        Section(
            components=[TextDisplay(content=STRING_WORD)],
            accessory=Thumbnail(media=media),
        ),
        MediaGallery(items=[MediaGalleryItem(media=media)]),
    )


def test_limit_attachment_references() -> None:
    """
    A test-case to validate that Discord accepts Components which reference an uploaded
    file by the name Discord sanitizes it to, and that a reference to a file which is
    not uploaded is rejected before execution.
    """
    image: Path = Path("tests/clyde/data/icon_3.png")

    res: Response = (
        _references(f"{ATTACHMENT_URL_SCHEME}limit_icon_3.png")
        .add_attachment("limit icon (3).png", image)
        .execute()
    )

    assert isinstance(res, Response) and res.ok

    for component in (
        File(file=UnfurledMediaItem(url=f"{ATTACHMENT_URL_SCHEME}missing.png")),
        Section(
            components=[TextDisplay(content=STRING_WORD)],
            accessory=Thumbnail(
                media=UnfurledMediaItem(url=f"{ATTACHMENT_URL_SCHEME}missing.png")
            ),
        ),
        MediaGallery(
            items=[
                MediaGalleryItem(
                    media=UnfurledMediaItem(url=f"{ATTACHMENT_URL_SCHEME}Limit.png")
                )
            ]
        ),
    ):
        with pytest.raises(ValueError, match="is not an Attachment of the message"):
            _components(component).add_attachment("limit.png", image).execute()


def test_limit_attachment_references_edit() -> None:
    """
    A test-case to validate that an edit may reference a file the message already has,
    unless the edit removes it.
    """
    filename: str = "limit.txt"
    file: File = File(file=UnfurledMediaItem(url=f"{ATTACHMENT_URL_SCHEME}{filename}"))

    message_id: str = (
        _components(file)
        .add_attachment(filename, STRING_SHORT.encode())
        .set_wait(True)
        .execute()
        .json()["id"]
    )
    editor: Webhook = _components(TextDisplay(content=STRING_WORD), file)

    res: Response = editor.edit_message(message_id)

    assert isinstance(res, Response) and res.ok

    with pytest.raises(ValueError, match="is not an Attachment of the message"):
        editor.clear_attachments().edit_message(message_id)


def test_limit_poll_duration_minimum() -> None:
    """
    A test-case to validate that Discord accepts a Poll which is open for one hour, and
    that a shorter duration is rejected before execution.
    """
    res: Response = _poll(duration=1).execute()

    assert isinstance(res, Response) and res.ok

    with pytest.raises(ValueError, match="Webhook poll is invalid: .* >= 1"):
        _poll(duration=0).execute()


def test_limit_color_range() -> None:
    """
    A test-case to validate that a color outside of 0x000000 to 0xFFFFFF is rejected
    before execution, including one given as a hexadecimal string.
    """
    over: str = f"#{EMBED_COLOR_MAX_VALUE + 1:X}"

    for color in (-1, over):
        with pytest.raises(ValueError, match="Webhook embeds is invalid"):
            _embed(title=STRING_WORD, color=color).execute()

        with pytest.raises(ValueError, match="Webhook components is invalid"):
            _container(color).execute()


def test_limit_rejects_invalid_types() -> None:
    """
    A test-case to validate that a value of the wrong type is rejected before
    execution.
    """
    webhook: Webhook = _message(username=cast(Any, 1337))

    with pytest.raises(ValueError, match="Webhook username is invalid: Expected `str`"):
        webhook.execute()


def test_limit_accepts_empty_values() -> None:
    """
    A test-case to validate that empty values which Discord accepts are not rejected
    before execution.
    """
    message: Response = _message(
        embeds=[
            Embed(
                title="",
                description=STRING_SHORT,
                footer=EmbedFooter(text=""),
                author=EmbedAuthor(name=""),
                fields=[],
            ),
            Embed(title=STRING_WORD, fields=[EmbedField(name="", value="")]),
        ],
        allowed_mentions=AllowedMentions(roles=[], users=[]),
    ).execute()
    components: Response = _components(
        ActionRow(components=[_button(label="", emoji=Emoji(name=STRING_EMOJI))])
    ).execute()

    assert isinstance(message, Response) and message.ok
    assert isinstance(components, Response) and components.ok
