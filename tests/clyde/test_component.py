from time import sleep

import msgspec
import pytest
from msgspec import UNSET
from niquests import Response

from clyde import Emoji, Webhook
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
from clyde.components.button import ButtonStyles
from clyde.components.collapsible import CollapsibleItemComponent
from clyde.components.container import ContainerComponent
from clyde.components.overflow_menu import MenuActionItemStyles

from .constants import (
    FLOAT_TEST_DELAY,
    INT_MEDIUM,
    INT_SHORT,
    STRING_COLOR_BLACK,
    STRING_EMOJI,
    STRING_EMOJI_SEQUENCE,
    STRING_EMOJI_SHORTCODE,
    STRING_EXTRA_LONG,
    STRING_EXTRA_SHORT,
    STRING_LONG,
    STRING_LONG_MARKDOWN,
    STRING_MEDIUM,
    STRING_SHORT,
    STRING_URL_DISCORD,
    STRING_URL_GITHUB,
    STRING_URL_ICON_1,
    STRING_URL_ICON_2,
    STRING_URL_ICON_3,
    STRING_URL_ICON_4,
    STRING_URL_IMAGE_1,
    STRING_URL_IMAGE_2,
    STRING_URL_IMAGE_3,
    STRING_URL_IMAGE_4,
    STRING_URL_WEBHOOK,
    STRING_WORD,
)


@pytest.fixture(autouse=True)
def delay() -> None:
    """Sleep between test-cases to prevent rate-limiting."""
    sleep(FLOAT_TEST_DELAY)


def test_component_action_row() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with an Action Row
    Component.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    action_row: ActionRow = ActionRow(components=[])

    action_row.add_component(
        LinkButton(label=STRING_EXTRA_SHORT, url=STRING_URL_GITHUB)
    )
    webhook.add_component(action_row)

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_action_row_empty() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with an empty
    Action Row Component.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    action_row: ActionRow = ActionRow(components=[])

    webhook.add_component(action_row)

    # Webhook execution is expected to fail due to no Components within Action Row
    with pytest.raises(ValueError, match="Webhook components is invalid"):
        webhook.execute()


def test_component_id() -> None:
    """
    A test-case to validate that Discord accepts and returns Component identifiers, and
    that an identifier reused within a message is rejected before execution.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK).set_wait(True)
    button: LinkButton = LinkButton(label=STRING_WORD, url=STRING_URL_GITHUB)

    assert button.set_id(INT_MEDIUM) is button
    webhook.add_component(
        [
            TextDisplay(content=STRING_WORD, id=INT_SHORT),
            # Discord treats an identifier of 0 as empty, so it may repeat
            TextDisplay(content=STRING_WORD, id=0),
            TextDisplay(content=STRING_WORD, id=0),
            ActionRow(components=[button]),
        ]
    )

    res: Response = webhook.execute()
    components: list[dict] = res.json()["components"]

    assert isinstance(res, Response) and res.ok
    assert components[0]["id"] == INT_SHORT
    assert components[3]["components"][0]["id"] == INT_MEDIUM
    assert len({component["id"] for component in components}) == len(components)

    assert button.remove_id() is button
    assert button.id is UNSET
    assert "id" not in msgspec.to_builtins(button)

    button.set_id(INT_SHORT)

    with pytest.raises(ValueError, match=f"Component id {INT_SHORT} is used more than"):
        webhook.execute()


def test_component_link_button() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with a Link Button
    Component.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    action_row: ActionRow = ActionRow(components=[])
    button: LinkButton = LinkButton(label=STRING_WORD, url=STRING_URL_GITHUB)

    button.set_label(STRING_WORD)
    button.set_url(STRING_URL_DISCORD)
    action_row.add_component(button)
    webhook.add_component(action_row)

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_link_button_disabled() -> None:
    """
    A test-case to validate that Discord accepts and returns the disabled state of a
    Link Button Component.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK).set_wait(True)
    button: LinkButton = LinkButton(label=STRING_WORD, url=STRING_URL_GITHUB)

    assert button.set_disabled(True) is button
    webhook.add_component(
        ActionRow(
            components=[button, LinkButton(label=STRING_WORD, url=STRING_URL_DISCORD)]
        )
    )

    res: Response = webhook.execute()
    buttons: list[dict] = res.json()["components"][0]["components"]

    assert isinstance(res, Response) and res.ok
    assert buttons[0]["disabled"] is True
    assert not buttons[1].get("disabled")


def test_component_link_button_emoji() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with Link Button
    Components that display an emoji.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    button: LinkButton = LinkButton(
        label=STRING_WORD, url=STRING_URL_GITHUB, emoji=Emoji(name=STRING_EMOJI)
    )
    emoji_button: LinkButton = LinkButton(url=STRING_URL_DISCORD)

    emoji_button.set_emoji(STRING_EMOJI_SEQUENCE)
    webhook.add_component(ActionRow(components=[button, emoji_button]))

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


@pytest.mark.xfail
def test_component_link_button_emoji_validate() -> None:
    """
    A test-case to validate the failure to execute a Webhook with a Link Button Component
    whose emoji is a shortcode.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)

    webhook.add_component(
        ActionRow(
            components=[
                LinkButton(
                    label=STRING_WORD,
                    url=STRING_URL_GITHUB,
                    emoji=Emoji(name=STRING_EMOJI_SHORTCODE),
                )
            ]
        )
    )

    res: Response = webhook.execute()

    # Webhook execution is expected to fail due to the emoji name being a shortcode
    assert isinstance(res, Response) and res.ok


def test_component_link_button_empty() -> None:
    """
    A test-case to validate the failure to execute a Webhook with a Link Button Component
    that has neither a label nor an emoji.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)

    webhook.add_component(ActionRow(components=[LinkButton(url=STRING_URL_GITHUB)]))

    # Webhook execution is expected to fail due to no label or emoji within Link Button
    with pytest.raises(ValueError, match="require a label or an emoji"):
        webhook.execute()

    # A label of only whitespace is not a label
    webhook = Webhook(url=STRING_URL_WEBHOOK).add_component(
        ActionRow(components=[LinkButton(label="   ", url=STRING_URL_GITHUB)])
    )

    with pytest.raises(ValueError, match="require a label or an emoji"):
        webhook.execute()


def test_component_collapsible() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with a Collapsible
    Component.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    item: CollapsibleItem = CollapsibleItem(label=STRING_WORD, components=[])
    collapsible: Collapsible = Collapsible(items=[])

    item.set_label(STRING_EXTRA_SHORT)
    item.set_description(STRING_SHORT)
    item.set_expanded(True)
    item.add_component(TextDisplay(content=STRING_MEDIUM))
    collapsible.add_item(item)
    collapsible.add_item(
        CollapsibleItem(
            label=STRING_WORD,
            components=[
                Section(
                    components=[TextDisplay(content=STRING_SHORT)],
                    accessory=Thumbnail(media=UnfurledMediaItem(url=STRING_URL_ICON_1)),
                ),
                Seperator(divider=True),
                MediaGallery(
                    items=[
                        MediaGalleryItem(
                            media=UnfurledMediaItem(url=STRING_URL_IMAGE_1)
                        )
                    ]
                ),
                ActionRow(
                    components=[
                        LinkButton(label=STRING_EXTRA_SHORT, url=STRING_URL_GITHUB)
                    ]
                ),
            ],
        )
    )
    webhook.add_component(TextDisplay(content=STRING_SHORT))
    webhook.add_component(collapsible)

    collapsible.add_item(
        CollapsibleItem(
            label=STRING_WORD, components=[TextDisplay(content=STRING_EXTRA_LONG)]
        )
    )
    collapsible.remove_item(-1)

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_collapsible_container() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with a Collapsible
    Component within a Container.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    collapsible: Collapsible = Collapsible(
        items=[
            CollapsibleItem(
                label=STRING_EXTRA_SHORT,
                description=STRING_SHORT,
                components=[TextDisplay(content=STRING_MEDIUM)],
            ),
            CollapsibleItem(
                label=STRING_WORD,
                expanded=True,
                components=[TextDisplay(content=STRING_LONG)],
            ),
        ]
    )
    container: Container = Container(
        components=[TextDisplay(content=STRING_SHORT)], accent_color=STRING_COLOR_BLACK
    )

    container.add_component(collapsible)
    webhook.add_component(container)

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_collapsible_file() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with a File
    Component within a Collapsible Component.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    webhook.set_wait(True)
    webhook.add_attachment("collapsible.txt", b"Collapsible attachment")
    webhook.add_component(
        Collapsible(
            items=[
                CollapsibleItem(
                    label=STRING_EXTRA_SHORT,
                    expanded=True,
                    components=[
                        TextDisplay(content=STRING_SHORT),
                        File(
                            file=UnfurledMediaItem(url="attachment://collapsible.txt")
                        ),
                    ],
                )
            ]
        )
    )

    res: Response = webhook.execute()
    data: dict = res.json()

    assert isinstance(res, Response) and res.ok
    assert data["components"][0]["type"] == 24

    file_data: dict = data["components"][0]["items"][0]["components"][1]

    assert file_data["type"] == 13
    assert file_data["name"] == "collapsible.txt"


def test_component_container() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with a Container
    Component.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    container: Container = Container(components=[])
    body: TextDisplay = TextDisplay(content=STRING_WORD)

    body.set_content(STRING_LONG)
    container.set_spoiler(True)
    container.set_accent_color(STRING_COLOR_BLACK)
    container.add_component(body)
    webhook.add_component(container)

    container.add_component(TextDisplay(content=STRING_EXTRA_LONG))
    container.remove_component(-1)

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_media_gallery() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with a Media Gallery
    Component.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    gallery: MediaGallery = MediaGallery(items=[])

    gallery.add_item(
        MediaGalleryItem(
            media=UnfurledMediaItem(url=STRING_URL_IMAGE_1), description=STRING_LONG
        )
    )
    gallery.add_item(
        MediaGalleryItem(
            media=UnfurledMediaItem(url=STRING_URL_IMAGE_2),
            description=STRING_MEDIUM,
            spoiler=False,
        )
    )
    gallery.add_item(
        MediaGalleryItem(
            media=UnfurledMediaItem(url=STRING_URL_IMAGE_3),
            description=STRING_SHORT,
            spoiler=True,
        )
    )
    gallery.add_item(
        MediaGalleryItem(
            media=UnfurledMediaItem(url=STRING_URL_IMAGE_4),
            description=STRING_EXTRA_SHORT,
        )
    )
    gallery.add_item(
        MediaGalleryItem(
            media=UnfurledMediaItem(url=STRING_URL_IMAGE_1), description=STRING_LONG
        )
    )
    gallery.add_item(
        MediaGalleryItem(
            media=UnfurledMediaItem(url=STRING_URL_ICON_1),
            description=STRING_MEDIUM,
            spoiler=False,
        )
    )
    gallery.add_item(
        MediaGalleryItem(
            media=UnfurledMediaItem(url=STRING_URL_IMAGE_3),
            description=STRING_SHORT,
            spoiler=True,
        )
    )
    gallery.add_item(
        MediaGalleryItem(
            media=UnfurledMediaItem(url=STRING_URL_ICON_2),
            description=STRING_EXTRA_SHORT,
        )
    )
    gallery.add_item(
        MediaGalleryItem(
            media=UnfurledMediaItem(url=STRING_URL_ICON_3), description=STRING_LONG
        )
    )
    gallery.add_item(
        MediaGalleryItem(
            media=UnfurledMediaItem(url=STRING_URL_ICON_4),
            description=STRING_MEDIUM,
            spoiler=False,
        )
    )
    webhook.add_component(gallery)

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_overflow_menu() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with an Overflow Menu
    Component within an Action Row.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    item: LinkMenuActionItem = LinkMenuActionItem(
        label=STRING_WORD, url=STRING_URL_GITHUB
    )
    group: OverflowMenuGroup = OverflowMenuGroup(components=[])
    overflow_menu: OverflowMenu = OverflowMenu(groups=[])

    item.set_label(STRING_EXTRA_SHORT)
    item.set_url(STRING_URL_DISCORD)
    item.set_description(STRING_SHORT)
    group.set_label(STRING_WORD)
    group.add_component(item)
    overflow_menu.add_group(group)
    overflow_menu.add_group(
        OverflowMenuGroup(
            components=[
                LinkMenuActionItem(
                    label=STRING_WORD, url=STRING_URL_GITHUB, disabled=True
                )
            ]
        )
    )
    webhook.add_component(
        ActionRow(
            components=[
                LinkButton(label=STRING_EXTRA_SHORT, url=STRING_URL_GITHUB),
                overflow_menu,
            ]
        )
    )

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_overflow_menu_emoji() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with an Overflow Menu
    Component whose Menu Action Items display an emoji.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    item: LinkMenuActionItem = LinkMenuActionItem(
        label=STRING_WORD, url=STRING_URL_GITHUB
    )

    item.set_emoji(STRING_EMOJI)
    webhook.add_component(
        ActionRow(
            components=[
                OverflowMenu(
                    groups=[
                        OverflowMenuGroup(
                            components=[
                                item,
                                LinkMenuActionItem(
                                    label=STRING_EXTRA_SHORT,
                                    url=STRING_URL_DISCORD,
                                    description=STRING_SHORT,
                                    emoji=Emoji(name=STRING_EMOJI_SEQUENCE),
                                ),
                            ]
                        )
                    ]
                )
            ]
        )
    )

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_overflow_menu_accessory() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with an Overflow Menu
    Component as a Section Accessory.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    section: Section = Section(
        components=[TextDisplay(content=STRING_SHORT)],
        accessory=LinkButton(label=STRING_WORD, url=STRING_URL_DISCORD),
    )

    section.set_accessory(
        OverflowMenu(
            groups=[
                OverflowMenuGroup(
                    label=STRING_WORD,
                    components=[
                        LinkMenuActionItem(label=STRING_WORD, url=STRING_URL_GITHUB),
                        LinkMenuActionItem(
                            label=STRING_EXTRA_SHORT,
                            url=STRING_URL_DISCORD,
                            description=STRING_SHORT,
                        ),
                    ],
                )
            ]
        )
    )
    webhook.add_component(section)

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_section() -> None:
    """A test-case to validate the creation and execution of a Webhook with a Section Component."""

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    section: Section = Section(
        components=[], accessory=LinkButton(label=STRING_WORD, url=STRING_URL_DISCORD)
    )

    section.add_component(TextDisplay(content=STRING_SHORT))
    section.add_component(TextDisplay(content=STRING_MEDIUM))

    bad_text: TextDisplay = TextDisplay(content=STRING_EXTRA_LONG)
    section.add_component(bad_text)
    section.remove_component(bad_text)

    section.add_component(TextDisplay(content=STRING_LONG))

    section.set_accessory(LinkButton(label=STRING_EXTRA_SHORT, url=STRING_URL_GITHUB))

    webhook.add_component(section)

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_seperator() -> None:
    """A test-case to validate the creation and execution of a Webhook with a Seperator Component."""

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    seperator: Seperator = Seperator()

    seperator.set_divider(True)
    seperator.set_spacing(SeperatorSpacing.LARGE)
    webhook.add_component(TextDisplay(content=STRING_SHORT))
    webhook.add_component(seperator)
    webhook.add_component(TextDisplay(content=STRING_SHORT))

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_text_display() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with a Text Display
    Component.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    text_display: TextDisplay = TextDisplay(content=STRING_WORD)

    text_display.set_content(STRING_LONG_MARKDOWN)
    webhook.add_component(text_display)

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_text_display_validate() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with a Text Display
    Component.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    text_display: TextDisplay = TextDisplay(content=STRING_WORD)

    text_display.set_content(STRING_EXTRA_LONG)
    webhook.add_component(text_display)

    # Webhook execution is expected to fail due to too many characters
    with pytest.raises(ValueError, match="Webhook components is invalid"):
        webhook.execute()


def test_component_thumbnail() -> None:
    """A test-case to validate the creation and execution of a Webhook with a Thumbnail Component."""

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    thumbnail: Thumbnail = Thumbnail(media=UnfurledMediaItem(url=STRING_URL_ICON_4))
    section: Section = Section(
        components=[], accessory=LinkButton(label=STRING_WORD, url=STRING_URL_GITHUB)
    )

    thumbnail.set_media(STRING_URL_ICON_1)
    thumbnail.set_description(STRING_SHORT)
    thumbnail.set_spoiler(True)
    thumbnail.set_size(ThumbnailSizes.SMALL)
    section.add_component(TextDisplay(content=STRING_SHORT))
    section.add_component(TextDisplay(content=STRING_MEDIUM))
    section.add_component(TextDisplay(content=STRING_SHORT))
    section.set_accessory(thumbnail)
    webhook.add_component(section)

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_unfurled_media_item() -> None:
    """
    A test-case to validate the creation and execution of a Webhook with an Unfurled Media
    Item Component.
    """

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    gallery: MediaGallery = MediaGallery(items=[])
    frame: MediaGalleryItem = MediaGalleryItem(
        media=UnfurledMediaItem(url=STRING_URL_ICON_2)
    )
    picture: UnfurledMediaItem = UnfurledMediaItem()

    picture.set_url(STRING_URL_IMAGE_3)
    frame.set_media(picture)
    gallery.add_item(frame)
    webhook.add_component(gallery)

    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok


def test_component_mutator_branches() -> None:
    """Validate every Component collection and optional-field mutation."""
    buttons: list[LinkButton] = [
        LinkButton(label=f"Link {index}", url=STRING_URL_GITHUB) for index in range(5)
    ]
    action_row: ActionRow = ActionRow(components=[*buttons[:3]])
    assert action_row.add_component([*buttons[3:]]) is action_row
    assert action_row.remove_component(buttons[0]) is action_row
    assert action_row.remove_component(0) is action_row
    assert action_row.remove_component([buttons[2], buttons[4]]) is action_row
    assert buttons[3].set_style(ButtonStyles.LINK) is buttons[3]

    button_emoji: Emoji = Emoji(name=STRING_EMOJI_SEQUENCE)
    assert buttons[3].set_emoji(STRING_EMOJI) is buttons[3]
    assert buttons[3].emoji == Emoji(name=STRING_EMOJI)
    assert buttons[3].remove_label() is buttons[3]
    assert buttons[3].label is UNSET
    assert Webhook._strip_internal_fields(msgspec.to_builtins(buttons[3])) == {
        "type": 2,
        "style": 5,
        "url": STRING_URL_GITHUB,
        "emoji": {"name": STRING_EMOJI},
    }
    assert buttons[3].set_emoji(button_emoji) is buttons[3]
    assert buttons[3].emoji is button_emoji
    assert buttons[3].set_label(STRING_WORD) is buttons[3]
    assert buttons[3].remove_emoji() is buttons[3]
    assert buttons[3].emoji is UNSET
    assert "emoji" not in msgspec.to_builtins(buttons[3])
    assert buttons[3].set_disabled(True) is buttons[3]
    assert msgspec.to_builtins(buttons[3])["disabled"] is True
    assert buttons[3].remove_disabled() is buttons[3]
    assert buttons[3].disabled is UNSET
    assert "disabled" not in msgspec.to_builtins(buttons[3])

    menu_items: list[LinkMenuActionItem] = [
        LinkMenuActionItem(label=f"Item {index}", url=STRING_URL_GITHUB)
        for index in range(5)
    ]
    first_menu_item: LinkMenuActionItem = menu_items[0]
    assert first_menu_item.set_style(MenuActionItemStyles.LINK) is first_menu_item
    assert first_menu_item.set_label(STRING_WORD) is first_menu_item
    assert first_menu_item.set_url(STRING_URL_DISCORD) is first_menu_item
    assert first_menu_item.set_description(STRING_SHORT) is first_menu_item
    assert first_menu_item.remove_description() is first_menu_item
    assert first_menu_item.description is UNSET
    menu_item_emoji: Emoji = Emoji(name=STRING_EMOJI_SEQUENCE)
    assert first_menu_item.set_emoji(STRING_EMOJI) is first_menu_item
    assert first_menu_item.emoji == Emoji(name=STRING_EMOJI)
    assert first_menu_item.set_emoji(menu_item_emoji) is first_menu_item
    assert first_menu_item.emoji is menu_item_emoji
    assert first_menu_item.remove_emoji() is first_menu_item
    assert first_menu_item.emoji is UNSET
    assert menu_items[3].set_emoji(STRING_EMOJI) is menu_items[3]
    assert first_menu_item.set_disabled(True) is first_menu_item
    assert first_menu_item.remove_disabled() is first_menu_item
    assert first_menu_item.disabled is UNSET

    menu_group: OverflowMenuGroup = OverflowMenuGroup(
        label=STRING_WORD, components=menu_items[:2]
    )
    assert menu_group.add_component(menu_items[2]) is menu_group
    assert menu_group.add_component(menu_items[3:]) is menu_group
    assert menu_group.remove_component(menu_items[0]) is menu_group
    assert menu_group.remove_component(0) is menu_group
    assert menu_group.remove_component([menu_items[2], menu_items[4]]) is menu_group
    assert menu_group.components == [menu_items[3]]
    assert menu_group.set_label(STRING_EXTRA_SHORT) is menu_group
    assert menu_group.remove_label() is menu_group
    assert menu_group.label is UNSET

    menu_groups: list[OverflowMenuGroup] = [
        OverflowMenuGroup(
            label=f"Group {index}",
            components=[
                LinkMenuActionItem(label=f"Grouped {index}", url=STRING_URL_GITHUB)
            ],
        )
        for index in range(5)
    ]
    overflow_menu: OverflowMenu = OverflowMenu(groups=menu_groups[:2])
    assert overflow_menu.add_group(menu_groups[2]) is overflow_menu
    assert overflow_menu.add_group(menu_groups[3:]) is overflow_menu
    assert overflow_menu.remove_group(menu_groups[0]) is overflow_menu
    assert overflow_menu.remove_group(0) is overflow_menu
    assert overflow_menu.remove_group([menu_groups[2], menu_groups[4]]) is overflow_menu
    assert overflow_menu.groups == [menu_groups[3]]
    assert overflow_menu.add_group(menu_group) is overflow_menu
    assert Webhook._strip_internal_fields(msgspec.to_builtins(overflow_menu)) == {
        "type": 25,
        "groups": [
            {
                "label": "Group 3",
                "components": [
                    {
                        "type": 26,
                        "style": 3,
                        "label": "Grouped 3",
                        "url": STRING_URL_GITHUB,
                    }
                ],
            },
            {
                "components": [
                    {
                        "type": 26,
                        "style": 3,
                        "label": "Item 3",
                        "url": STRING_URL_GITHUB,
                        "emoji": {"name": STRING_EMOJI},
                    }
                ]
            },
        ],
    }
    assert action_row.add_component(overflow_menu) is action_row
    assert action_row.remove_component(overflow_menu) is action_row
    assert action_row.add_component([overflow_menu]) is action_row

    collapsible_text: list[CollapsibleItemComponent] = [
        TextDisplay(content=f"Collapsible {index}") for index in range(5)
    ]
    collapsible_item: CollapsibleItem = CollapsibleItem(
        label=STRING_WORD,
        description=STRING_SHORT,
        expanded=True,
        components=collapsible_text[:2],
    )
    assert collapsible_item.add_component(collapsible_text[2]) is collapsible_item
    assert collapsible_item.add_component(collapsible_text[3:]) is collapsible_item
    assert collapsible_item.remove_component(collapsible_text[0]) is collapsible_item
    assert collapsible_item.remove_component(0) is collapsible_item
    assert (
        collapsible_item.remove_component([collapsible_text[2], collapsible_text[4]])
        is collapsible_item
    )
    assert collapsible_item.components == [collapsible_text[3]]
    assert collapsible_item.set_label(STRING_EXTRA_SHORT) is collapsible_item
    assert collapsible_item.remove_description() is collapsible_item
    assert collapsible_item.description is UNSET
    assert collapsible_item.set_description(STRING_SHORT) is collapsible_item
    assert collapsible_item.remove_expanded() is collapsible_item
    assert collapsible_item.expanded is UNSET
    assert "expanded" not in msgspec.to_builtins(collapsible_item)
    assert collapsible_item.set_expanded(True) is collapsible_item

    collapsible_items: list[CollapsibleItem] = [
        CollapsibleItem(
            label=f"Item {index}",
            components=[TextDisplay(content=f"Collapsed {index}")],
        )
        for index in range(5)
    ]
    collapsible: Collapsible = Collapsible(items=collapsible_items[:2])
    assert collapsible.add_item(collapsible_items[2]) is collapsible
    assert collapsible.add_item(collapsible_items[3:]) is collapsible
    assert collapsible.remove_item(collapsible_items[0]) is collapsible
    assert collapsible.remove_item(0) is collapsible
    assert (
        collapsible.remove_item([collapsible_items[2], collapsible_items[4]])
        is collapsible
    )
    assert collapsible.items == [collapsible_items[3]]
    assert collapsible.add_item(collapsible_item) is collapsible
    assert Webhook._strip_internal_fields(msgspec.to_builtins(collapsible)) == {
        "type": 24,
        "items": [
            {"label": "Item 3", "components": [{"type": 10, "content": "Collapsed 3"}]},
            {
                "label": STRING_EXTRA_SHORT,
                "description": STRING_SHORT,
                "expanded": True,
                "components": [{"type": 10, "content": "Collapsible 3"}],
            },
        ],
    }

    container_text: list[ContainerComponent] = [
        TextDisplay(content=f"Container {index}") for index in range(5)
    ]
    container: Container = Container(
        components=container_text[:2], accent_color=STRING_COLOR_BLACK, spoiler=True
    )
    assert container.add_component(container_text[2:]) is container
    assert container.remove_component(container_text[0]) is container
    assert container.remove_component(0) is container
    assert (
        container.remove_component([container_text[2], container_text[4]]) is container
    )
    assert container.remove_accent_color() is container
    assert container.accent_color is UNSET
    assert container.set_accent_color(0x0E0E0E) is container
    assert container.remove_spoiler() is container
    assert container.spoiler is UNSET
    plain_container = Container(components=[TextDisplay(content="No accent color")])
    assert plain_container.add_component(collapsible) is plain_container
    assert plain_container.remove_component(collapsible) is plain_container
    assert plain_container.add_component([collapsible]) is plain_container

    gallery_items: list[MediaGalleryItem] = [
        MediaGalleryItem(media=UnfurledMediaItem(url=url))
        for url in (
            STRING_URL_IMAGE_1,
            STRING_URL_IMAGE_2,
            STRING_URL_IMAGE_3,
            STRING_URL_IMAGE_4,
            STRING_URL_ICON_1,
        )
    ]
    first_item: MediaGalleryItem = gallery_items[0]
    assert first_item.set_media(STRING_URL_IMAGE_1) is first_item
    assert first_item.set_description(STRING_SHORT) is first_item
    assert first_item.remove_description() is first_item
    assert first_item.description is UNSET
    assert first_item.set_spoiler(True) is first_item
    assert first_item.remove_spoiler() is first_item
    assert first_item.spoiler is UNSET

    gallery: MediaGallery = MediaGallery(items=gallery_items[:3])
    assert gallery.add_item(gallery_items[3:]) is gallery
    assert gallery.remove_item(gallery_items[0]) is gallery
    assert gallery.remove_item(0) is gallery
    assert gallery.remove_item([gallery_items[2], gallery_items[4]]) is gallery

    section_text: list[TextDisplay] = [
        TextDisplay(content=f"Section {index}") for index in range(3)
    ]
    thumbnail_media = UnfurledMediaItem(url=STRING_URL_ICON_2)
    thumbnail: Thumbnail = Thumbnail(
        media=UnfurledMediaItem(url=STRING_URL_ICON_1),
        description=STRING_SHORT,
        spoiler=True,
        size=ThumbnailSizes.MEDIUM,
    )
    assert thumbnail.set_media(thumbnail_media) is thumbnail
    assert thumbnail.media is thumbnail_media
    assert thumbnail.remove_description() is thumbnail
    assert thumbnail.description is UNSET
    assert thumbnail.remove_spoiler() is thumbnail
    assert thumbnail.spoiler is UNSET
    assert thumbnail.size is ThumbnailSizes.MEDIUM
    assert thumbnail.set_size(ThumbnailSizes.LARGE) is thumbnail
    assert msgspec.to_builtins(thumbnail)["size"] == 1
    assert thumbnail.remove_size() is thumbnail
    assert thumbnail.size is UNSET
    assert "size" not in msgspec.to_builtins(thumbnail)

    section: Section = Section(components=section_text[:1], accessory=thumbnail)
    assert section.add_component(section_text[1:]) is section
    assert section.remove_component(0) is section
    assert section.remove_component([section_text[1]]) is section

    seperator: Seperator = Seperator(divider=True, spacing=SeperatorSpacing.LARGE)
    assert seperator.remove_divider() is seperator
    assert seperator.divider is UNSET
    assert seperator.remove_spacing() is seperator
    assert seperator.spacing is UNSET

    file_media = UnfurledMediaItem(url="attachment://component.txt")
    file: File = File(file=UnfurledMediaItem(url="attachment://old.txt"))
    assert file.set_file("attachment://intermediate.txt") is file
    assert file.set_file(file_media) is file
    assert file.file is file_media
    assert file.set_spoiler(True) is file
    assert file.remove_spoiler() is file
    assert file.spoiler is UNSET

    webhook: Webhook = Webhook(url=STRING_URL_WEBHOOK)
    webhook.add_attachment("component.txt", b"Component attachment")
    webhook.add_component(
        [action_row, container, plain_container, gallery, section, seperator, file]
    )
    res: Response = webhook.execute()

    assert isinstance(res, Response) and res.ok
