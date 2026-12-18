from typing import cast

import pytest

from clyde import (
    AnsiBackgroundColors,
    AnsiColors,
    CodeBlockLanguages,
    GuildNavigationTypes,
    Markdown,
)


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


def test_ansi_colors() -> None:
    """Map every ANSI text and background color to its code."""
    names: list[str] = [
        "BLACK",
        "RED",
        "GREEN",
        "YELLOW",
        "BLUE",
        "PINK",
        "CYAN",
        "WHITE",
    ]

    assert [color.name for color in AnsiColors] == names
    assert [color.value for color in AnsiColors] == [
        str(code) for code in range(30, 38)
    ]
    assert [color.name for color in AnsiBackgroundColors] == names
    assert [color.value for color in AnsiBackgroundColors] == [
        str(code) for code in range(40, 48)
    ]


def test_ansi() -> None:
    """Format content with each ANSI option alone and with all of them combined."""
    assert Markdown.ansi("Clyde") == "Clyde"
    assert Markdown.ansi("Clyde", bold=True) == "\u001b[1mClyde\u001b[0m"
    assert Markdown.ansi("Clyde", underline=True) == "\u001b[4mClyde\u001b[0m"
    assert Markdown.ansi("Clyde", color=AnsiColors.RED) == "\u001b[31mClyde\u001b[0m"
    assert (
        Markdown.ansi("Clyde", background=AnsiBackgroundColors.BLUE)
        == "\u001b[44mClyde\u001b[0m"
    )
    assert (
        Markdown.ansi(
            "Clyde",
            color=AnsiColors.GREEN,
            background=AnsiBackgroundColors.BLACK,
            bold=True,
            underline=True,
        )
        == "\u001b[1;4;40;32mClyde\u001b[0m"
    )

    for color in AnsiColors:
        assert (
            Markdown.ansi("Clyde", color=color)
            == f"\u001b[{color.value}mClyde\u001b[0m"
        )

    for background in AnsiBackgroundColors:
        assert (
            Markdown.ansi("Clyde", background=background)
            == f"\u001b[{background.value}mClyde\u001b[0m"
        )


def test_ansi_rgb() -> None:
    """Format content with an RGB text color given as a hex string or integer."""
    expected: str = "\u001b[38;2;124;134;255mClyde\u001b[0m"

    assert Markdown.ansi("Clyde", color="#7C86FF") == expected
    assert Markdown.ansi("Clyde", color="7c86ff") == expected
    assert Markdown.ansi("Clyde", color=0x7C86FF) == expected
    assert Markdown.ansi("Clyde", color=0x000000) == "\u001b[38;2;0;0;0mClyde\u001b[0m"
    assert (
        Markdown.ansi("Clyde", color=0xFFFFFF)
        == "\u001b[38;2;255;255;255mClyde\u001b[0m"
    )
    assert (
        Markdown.ansi(
            "Clyde",
            color="#7C86FF",
            background=AnsiBackgroundColors.BLACK,
            bold=True,
            underline=True,
        )
        == "\u001b[1;4;40;38;2;124;134;255mClyde\u001b[0m"
    )

    with pytest.raises(ValueError, match="between 0x000000 and 0xFFFFFF"):
        Markdown.ansi("Clyde", color=-1)

    with pytest.raises(ValueError, match="between 0x000000 and 0xFFFFFF"):
        Markdown.ansi("Clyde", color=0x1000000)

    with pytest.raises(ValueError, match="between 0x000000 and 0xFFFFFF"):
        Markdown.ansi("Clyde", color="#1000000")

    with pytest.raises(ValueError):
        Markdown.ansi("Clyde", color="red")


def test_code_block() -> None:
    """Format content as a code block with and without syntax highlighting."""
    content: str = Markdown.ansi("Clyde", color=AnsiColors.CYAN)

    assert Markdown.code_block("Clyde") == "```\nClyde\n```"
    assert Markdown.code_block("Clyde", "python") == "```python\nClyde\n```"
    assert (
        Markdown.code_block("Clyde", CodeBlockLanguages.PYTHON)
        == "```python\nClyde\n```"
    )
    assert (
        Markdown.code_block(content, CodeBlockLanguages.ANSI)
        == "```ansi\n\u001b[36mClyde\u001b[0m\n```"
    )


def test_code_block_languages() -> None:
    """Format a code block with every known syntax highlighting language."""
    for language in CodeBlockLanguages:
        assert (
            Markdown.code_block("Clyde", language) == f"```{language.value}\nClyde\n```"
        )
