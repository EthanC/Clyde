from time import sleep
from typing import Any

import msgspec
import pytest
from msgspec import UNSET
from niquests import Response

from clyde import (
    Emoji,
    Markdown,
    Poll,
    PollAnswer,
    PollMediaAnswer,
    PollMediaQuestion,
    Webhook,
)
from clyde.components import (
    ActionRow,
    LinkButton,
    LinkMenuActionItem,
    OverflowMenu,
    OverflowMenuGroup,
    TextDisplay,
)

from .constants import (
    FLOAT_TEST_DELAY,
    STRING_EMOJI,
    STRING_EMOJI_NAME,
    STRING_EMOJI_SEQUENCE,
    STRING_ID_EMOJI,
    STRING_SHORT,
    STRING_URL_DISCORD,
    STRING_URL_GITHUB,
    STRING_URL_WEBHOOK,
    STRING_WORD,
)

DICT_EMOJI_CUSTOM: dict[str, str] = {"id": STRING_ID_EMOJI, "name": STRING_EMOJI_NAME}


@pytest.fixture(autouse=True)
def delay() -> None:
    """Sleep between test-cases to prevent rate-limiting."""
    sleep(FLOAT_TEST_DELAY)


def test_emoji_name_validate() -> None:
    """
    A test-case to validate that Discord accepts a standard emoji which includes ASCII
    characters, and that an Emoji which cannot identify an emoji is rejected before
    execution.
    """
    res: Response = (
        Webhook(url=STRING_URL_WEBHOOK)
        .add_component(
            ActionRow(
                components=[
                    LinkButton(url=STRING_URL_GITHUB, emoji=Emoji(name=name))
                    for name in ("\u00a9", "1\ufe0f\u20e3", "#\u20e3")
                ]
            )
        )
        .execute()
    )

    assert isinstance(res, Response) and res.ok

    for emoji, message in (
        (Emoji(), "require a name or an ID"),
        (Emoji(animated=True), "require a name or an ID"),
        (Emoji(name=""), "require a name or an ID"),
        (Emoji(name="wave"), "must be a Unicode emoji"),
        (Emoji(name="1"), "must be a Unicode emoji"),
    ):
        webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK).add_component(
            ActionRow(
                components=[
                    OverflowMenu(
                        groups=[
                            OverflowMenuGroup(
                                components=[
                                    LinkMenuActionItem(
                                        label=STRING_WORD,
                                        url=STRING_URL_DISCORD,
                                        emoji=emoji,
                                    )
                                ]
                            )
                        ]
                    )
                ]
            )
        )

        with pytest.raises(ValueError, match=message):
            webhook.execute()


def test_emoji_custom_components() -> None:
    """
    A test-case to validate the successful execution of a Webhook with a custom emoji on
    a Link Button Component and a Menu Action Item Component.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK).set_wait(True)
    webhook.add_component(
        ActionRow(
            components=[
                LinkButton(url=STRING_URL_GITHUB, emoji=Emoji(id=STRING_ID_EMOJI)),
                OverflowMenu(
                    groups=[
                        OverflowMenuGroup(
                            components=[
                                LinkMenuActionItem(
                                    label=STRING_WORD,
                                    url=STRING_URL_DISCORD,
                                    emoji=Emoji(
                                        id=STRING_ID_EMOJI, name=STRING_EMOJI_NAME
                                    ),
                                )
                            ]
                        )
                    ]
                ),
            ]
        )
    )
    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok

    components: list[dict[str, Any]] = res.json()["components"][0]["components"]

    # Discord resolves the name of a custom emoji from its ID
    assert components[0]["emoji"] == DICT_EMOJI_CUSTOM
    assert components[1]["groups"][0]["components"][0]["emoji"] == DICT_EMOJI_CUSTOM


def test_emoji_custom_poll() -> None:
    """
    A test-case to validate the successful execution of a Webhook with a custom emoji on
    a Poll answer.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK).set_wait(True)
    webhook.set_poll(
        Poll(
            question=PollMediaQuestion(text=STRING_SHORT),
            answers=[
                PollAnswer(
                    poll_media=PollMediaAnswer(
                        text="A", emoji=Emoji(id=STRING_ID_EMOJI)
                    )
                ),
                PollAnswer(
                    poll_media=PollMediaAnswer(text="B", emoji=Emoji(name=STRING_EMOJI))
                ),
            ],
        )
    )
    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok

    answers: list[dict[str, Any]] = res.json()["poll"]["answers"]

    assert answers[0]["poll_media"]["emoji"] == DICT_EMOJI_CUSTOM


def test_emoji_custom_markdown() -> None:
    """
    A test-case to validate the successful execution of a Webhook with a custom emoji in
    message content and in a Text Display Component.
    """

    content: str = Markdown.custom_emoji(STRING_EMOJI_NAME, STRING_ID_EMOJI)

    assert content == f"<:{STRING_EMOJI_NAME}:{STRING_ID_EMOJI}>"

    res: Response = (
        Webhook(url=STRING_URL_WEBHOOK, content=content).set_wait(True).execute()
    )

    assert isinstance(res, Response) and res.ok

    # Discord replaces a custom emoji that the Webhook cannot use with its shortcode
    assert res.json()["content"] == content

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK).set_wait(True)
    webhook.add_component(TextDisplay(content=content))
    res = webhook.execute()

    assert isinstance(res, Response) and res.ok
    assert res.json()["components"][0]["content"] == content


def test_emoji_mutator_branches() -> None:
    """Validate every Emoji mutator before sending the result to Discord."""
    emoji: Emoji = Emoji(name=STRING_EMOJI_NAME, id=STRING_ID_EMOJI, animated=True)
    assert msgspec.to_builtins(emoji) == {**DICT_EMOJI_CUSTOM, "animated": True}
    assert emoji.remove_animated() is emoji
    assert emoji.animated is UNSET
    assert emoji.set_animated(False) is emoji
    assert emoji.remove_animated() is emoji
    assert emoji.remove_id() is emoji
    assert emoji.id is UNSET
    assert emoji.set_id(STRING_ID_EMOJI) is emoji
    assert msgspec.to_builtins(emoji) == DICT_EMOJI_CUSTOM
    assert emoji.remove_id() is emoji
    assert emoji.remove_name() is emoji
    assert emoji.name is UNSET
    assert msgspec.to_builtins(emoji) == {}
    assert emoji.set_name(STRING_EMOJI_SEQUENCE) is emoji
    assert emoji.set_name(STRING_EMOJI) is emoji
    assert msgspec.to_builtins(emoji) == {"name": STRING_EMOJI}

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    webhook.add_component(
        ActionRow(components=[LinkButton(url=STRING_URL_GITHUB, emoji=emoji)])
    )
    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok
