from typing import cast

import pytest

from clyde import GuildNavigationTypes, Markdown


def test_bulleted_list_indentation() -> None:
    """Format mixed bulleted-list items at every supported indentation level."""
    items: list[str | dict[str, str | int]] = ["Zero"]
    items.extend({"value": str(indent), "indent": indent} for indent in range(1, 11))

    expected: str = "\n".join(
        f"{'  ' * indent}- {value}"
        for indent, value in enumerate(
            ["Zero", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"]
        )
    )

    assert Markdown.bulleted_list(items) == expected
    assert Markdown.bulleted_list([{"value": "Zero", "indent": 0}]) == "- Zero"
    assert Markdown.bulleted_list([]) == ""


def test_bulleted_list_dictionary_keys() -> None:
    """Reject dictionary items that do not have exactly the supported keys."""
    error: str = 'must contain only "value" and "indent"'

    with pytest.raises(ValueError, match=error):
        Markdown.bulleted_list([{"value": "Missing indent"}])

    with pytest.raises(ValueError, match=error):
        Markdown.bulleted_list(
            [{"value": "Extra key", "indent": 0, "other": "unsupported"}]
        )


def test_bulleted_list_dictionary_values() -> None:
    """Reject invalid bulleted-list dictionary values."""
    with pytest.raises(TypeError, match='"value" must be a string'):
        Markdown.bulleted_list([{"value": 1, "indent": 0}])

    with pytest.raises(TypeError, match='"indent" must be an integer'):
        Markdown.bulleted_list([{"value": "Item", "indent": "1"}])

    with pytest.raises(TypeError, match='"indent" must be an integer'):
        Markdown.bulleted_list([{"value": "Item", "indent": True}])

    with pytest.raises(ValueError, match='"indent" must be between 0 and 10'):
        Markdown.bulleted_list([{"value": "Item", "indent": -1}])

    with pytest.raises(ValueError, match='"indent" must be between 0 and 10'):
        Markdown.bulleted_list([{"value": "Item", "indent": 11}])

    with pytest.raises(TypeError, match="must be strings or dictionaries"):
        Markdown.bulleted_list([cast(str, 1)])


def test_numbered_list_indentation() -> None:
    """Format mixed numbered-list items at every supported indentation level."""
    items: list[str | dict[str, str | int]] = ["Zero"]
    items.extend({"value": str(indent), "indent": indent} for indent in range(1, 12))

    expected: str = "\n".join(
        f"{'   ' * indent}{indent + 1}. {value}"
        for indent, value in enumerate(
            ["Zero", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"]
        )
    )

    assert Markdown.numbered_list(items) == expected
    assert Markdown.numbered_list([{"value": "Zero", "indent": 0}]) == "1. Zero"
    assert Markdown.numbered_list([]) == ""


def test_numbered_list_dictionary_keys() -> None:
    """Reject numbered-list dictionaries without exactly the supported keys."""
    error: str = 'must contain only "value" and "indent"'

    with pytest.raises(ValueError, match=error):
        Markdown.numbered_list([{"value": "Missing indent"}])

    with pytest.raises(ValueError, match=error):
        Markdown.numbered_list(
            [{"value": "Extra key", "indent": 0, "other": "unsupported"}]
        )


def test_numbered_list_dictionary_values() -> None:
    """Reject invalid numbered-list dictionary values."""
    with pytest.raises(TypeError, match='"value" must be a string'):
        Markdown.numbered_list([{"value": 1, "indent": 0}])

    with pytest.raises(TypeError, match='"indent" must be an integer'):
        Markdown.numbered_list([{"value": "Item", "indent": "1"}])

    with pytest.raises(TypeError, match='"indent" must be an integer'):
        Markdown.numbered_list([{"value": "Item", "indent": True}])

    with pytest.raises(ValueError, match='"indent" must be between 0 and 11'):
        Markdown.numbered_list([{"value": "Item", "indent": -1}])

    with pytest.raises(ValueError, match='"indent" must be between 0 and 11'):
        Markdown.numbered_list([{"value": "Item", "indent": 12}])

    with pytest.raises(TypeError, match="must be strings or dictionaries"):
        Markdown.numbered_list([cast(str, 1)])


def test_custom_emoji() -> None:
    """Format static and animated custom emoji."""
    assert Markdown.custom_emoji("clyde", "1234567890") == "<:clyde:1234567890>"
    assert Markdown.custom_emoji("clyde", 1234567890) == "<:clyde:1234567890>"
    assert (
        Markdown.custom_emoji("clyde", "1234567890", animated=True)
        == "<a:clyde:1234567890>"
    )


def test_mentions() -> None:
    """Format user, role, channel, and game profile mentions."""
    assert Markdown.user_mention("1234567890") == "<@1234567890>"
    assert Markdown.user_mention(1234567890) == "<@1234567890>"
    assert Markdown.role_mention("1234567890") == "<@&1234567890>"
    assert Markdown.channel_mention("1234567890") == "<#1234567890>"
    assert Markdown.game_profile("1234567890") == "<@$1234567890>"


def test_slash_command() -> None:
    """Format slash command mentions with and without subcommands."""
    assert Markdown.slash_command("airhorn", "1234567890") == "</airhorn:1234567890>"
    assert (
        Markdown.slash_command("foo", 1234567890, subcommand="bar")
        == "</foo bar:1234567890>"
    )
    assert (
        Markdown.slash_command(
            "foo", "1234567890", subcommand_group="group", subcommand="bar"
        )
        == "</foo group bar:1234567890>"
    )

    with pytest.raises(ValueError, match="requires a subcommand"):
        Markdown.slash_command("foo", "1234567890", subcommand_group="group")


def test_guild_navigation() -> None:
    """Format Guild Navigation links for every type."""
    assert Markdown.guild_navigation(GuildNavigationTypes.CUSTOMIZE) == "<id:customize>"
    assert Markdown.guild_navigation(GuildNavigationTypes.BROWSE) == "<id:browse>"
    assert Markdown.guild_navigation(GuildNavigationTypes.GUIDE) == "<id:guide>"
    assert (
        Markdown.guild_navigation(GuildNavigationTypes.LINKED_ROLES)
        == "<id:linked-roles>"
    )
    assert (
        Markdown.guild_navigation(GuildNavigationTypes.LINKED_ROLES, "1234567890")
        == "<id:linked-roles:1234567890>"
    )

    with pytest.raises(ValueError, match="requires GuildNavigationTypes.LINKED_ROLES"):
        Markdown.guild_navigation(GuildNavigationTypes.GUIDE, 1234567890)
