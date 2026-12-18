"""Define the Markdown class and its associates."""

from collections.abc import Sequence
from enum import StrEnum

from clyde.constants import (
    MARKDOWN_BULLETED_LIST_MAX_INDENT,
    MARKDOWN_NUMBERED_LIST_MAX_INDENT,
)


class GuildNavigationTypes(StrEnum):
    """
    Define the available types of Discord Guild Navigation links.

    Guild Navigation types link to the corresponding resource in the current server.

    https://docs.discord.com/developers/reference#message-formatting-guild-navigation-types

    Attributes:
        CUSTOMIZE (str): Channels & Roles tab with Onboarding prompts.

        BROWSE (str): Browse Channels tab.

        GUIDE (str): Server Guide tab.

        LINKED_ROLES (str): Linked Roles tab, or a specific linked role.
    """

    CUSTOMIZE = "customize"
    """Channels & Roles tab with Onboarding prompts."""

    BROWSE = "browse"
    """Browse Channels tab."""

    GUIDE = "guide"
    """Server Guide tab."""

    LINKED_ROLES = "linked-roles"
    """Linked Roles tab, or a specific linked role."""


class Markdown:
    """
    Define static methods for applying Discord-flavored Markdown formatting.

    Want to inject some flavor into your everyday text chat? You're in luck! Discord uses
    Markdown, a simple plain text formatting system that'll help you make your sentences
    stand out.

    https://support.discord.com/hc/en-us/articles/210298617-Markdown-Text-101-Chat-Formatting-Bold-Italic-Underline
    """

    @staticmethod
    def bold(content: str) -> str:
        """
        Format the provided content as bold.

        Arguments:
            content (str): The content to format.

        Returns:
            content (str): Content formatted as bold.
        """
        return f"**{content}**"

    @staticmethod
    def italics(content: str) -> str:
        """
        Format the provided content as italics.

        Arguments:
            content (str): The content to format.

        Returns:
            content (str): Content formatted as italics.
        """
        return f"*{content}*"

    @staticmethod
    def strikethrough(content: str) -> str:
        """
        Format the provided content as strikethrough.

        Arguments:
            content (str): The content to format.

        Returns:
            content (str): Content formatted as strikethrough.
        """
        return f"~~{content}~~"

    @staticmethod
    def block_quote(content: str, multi_line: bool = True) -> str:
        """
        Format the provided content as a block quote.

        Arguments:
            content (str): The content to format.

            multi_line (bool): Whether to use a multi-line block quote. Default is True.

        Returns:
            content (str): Content formatted as a block quote.
        """
        if multi_line:
            return f">>> {content}"
        else:
            return f"> {content}"

    @staticmethod
    def inline_code(content: str) -> str:
        """
        Format the provided content as inline code.

        Arguments:
            content (str): The content to format.

        Returns:
            content (str): Content formatted as inline code.
        """
        return f"`{content}`"

    @staticmethod
    def code_block(content: str, highlight: str | None = None) -> str:
        """
        Format the provided content as a code block.

        Arguments:
            content (str): The content to format.
            highlight (str | None): The language for syntax highlighting.

        Returns:
            content (str): Content formatted as a code block.
        """
        if not highlight:
            highlight = ""

        return f"```{highlight}\n{content}\n```"

    @staticmethod
    def spoiler(content: str) -> str:
        """
        Format the provided content as a spoiler.

        Arguments:
            content (str): The content to format.

        Returns:
            content (str): Content formatted as a spoiler.
        """
        return f"||{content}||"

    @staticmethod
    def underline(content: str) -> str:
        """
        Format the provided content as underline.

        Arguments:
            content (str): The content to format.

        Returns:
            content (str): Content formatted as underline.
        """
        return f"__{content}__"

    @staticmethod
    def header_1(content: str) -> str:
        """
        Format the provided content as header 1.

        Arguments:
            content (str): The content to format.

        Returns:
            content (str): Content formatted as a header 1.
        """
        return f"# {content}"

    @staticmethod
    def header_2(content: str) -> str:
        """
        Format the provided content as header 2.

        Arguments:
            content (str): The content to format.

        Returns:
            content (str): Content formatted as a header 2.
        """
        return f"## {content}"

    @staticmethod
    def header_3(content: str) -> str:
        """
        Format the provided content as header 3.

        Arguments:
            content (str): The content to format.

        Returns:
            content (str): Content formatted as a header 3.
        """
        return f"### {content}"

    @staticmethod
    def subtext(content: str) -> str:
        """
        Format the provided content as subtext.

        Arguments:
            content (str): The content to format.

        Returns:
            content (str): Content formatted as subtext.
        """
        result: str = ""

        for line in content.splitlines():
            line = line.strip()

            if line == "":
                result += "\n"

                continue

            result += f"-# {line}\n"

        return result.strip()

    @staticmethod
    def masked_link(content: str, url: str) -> str:
        """
        Format the provided content as a masked link.

        Arguments:
            content (str): The content to format.

            url (str): The URL to link to.

        Returns:
            content (str): Content formatted as a masked link.
        """
        return f"[{content}]({url})"

    @staticmethod
    def custom_emoji(name: str, id: str | int, animated: bool = False) -> str:
        """
        Format a custom emoji for use in message text.

        Standard emoji need no formatting; use the Unicode character directly.

        https://docs.discord.com/developers/reference#message-formatting

        Arguments:
            name (str): The name of the custom emoji.

            id (str | int): The ID of the custom emoji.

            animated (bool): True if the custom emoji is animated.

        Returns:
            content (str): Content formatted as a custom emoji.
        """
        prefix: str = "a" if animated else ""

        return f"<{prefix}:{name}:{id}>"

    @staticmethod
    def user_mention(id: str | int) -> str:
        """
        Format a user mention for use in message text.

        Whether the user is notified depends on the Allowed Mentions of the message.

        https://docs.discord.com/developers/reference#message-formatting

        Arguments:
            id (str | int): The ID of the user.

        Returns:
            content (str): Content formatted as a user mention.
        """
        return f"<@{id}>"

    @staticmethod
    def role_mention(id: str | int) -> str:
        """
        Format a role mention for use in message text.

        Whether the role is notified depends on the Allowed Mentions of the message.

        https://docs.discord.com/developers/reference#message-formatting

        Arguments:
            id (str | int): The ID of the role.

        Returns:
            content (str): Content formatted as a role mention.
        """
        return f"<@&{id}>"

    @staticmethod
    def channel_mention(id: str | int) -> str:
        """
        Format a channel mention for use in message text.

        https://docs.discord.com/developers/reference#message-formatting

        Arguments:
            id (str | int): The ID of the channel.

        Returns:
            content (str): Content formatted as a channel mention.
        """
        return f"<#{id}>"

    @staticmethod
    def slash_command(
        name: str,
        id: str | int,
        *,
        subcommand_group: str | None = None,
        subcommand: str | None = None,
    ) -> str:
        """
        Format a slash command mention for use in message text.

        https://docs.discord.com/developers/reference#message-formatting

        Arguments:
            name (str): The name of the slash command.

            id (str | int): The ID of the slash command.

            subcommand_group (str | None): The name of a subcommand group, which
                requires a subcommand.

            subcommand (str | None): The name of a subcommand.

        Returns:
            content (str): Content formatted as a slash command mention.

        Raises:
            ValueError: A subcommand group was given without a subcommand.
        """
        if subcommand_group and not subcommand:
            raise ValueError("A slash command subcommand group requires a subcommand")

        command: str = " ".join(
            part for part in (name, subcommand_group, subcommand) if part
        )

        return f"</{command}:{id}>"

    @staticmethod
    def guild_navigation(
        type: GuildNavigationTypes, role_id: str | int | None = None
    ) -> str:
        """
        Format a Guild Navigation link for use in message text.

        https://docs.discord.com/developers/reference#message-formatting-guild-navigation-types

        Arguments:
            type (GuildNavigationTypes): A Guild Navigation Type.

            role_id (str | int | None): The ID of a specific linked role, which opens
                its connection modal on click. Requires GuildNavigationTypes.LINKED_ROLES.

        Returns:
            content (str): Content formatted as a Guild Navigation link.

        Raises:
            ValueError: A role ID was given for a type other than
                GuildNavigationTypes.LINKED_ROLES.
        """
        if role_id is None:
            return f"<id:{type}>"

        if type != GuildNavigationTypes.LINKED_ROLES:
            raise ValueError(
                "A Guild Navigation role ID requires GuildNavigationTypes.LINKED_ROLES"
            )

        return f"<id:{type}:{role_id}>"

    @staticmethod
    def game_profile(id: str | int) -> str:
        """
        Format a game profile mention for use in message text.

        https://docs.discord.com/developers/reference#message-formatting

        Arguments:
            id (str | int): The ID of the game.

        Returns:
            content (str): Content formatted as a game profile mention.
        """
        return f"<@${id}>"

    @staticmethod
    def bulleted_list(items: Sequence[str | dict[str, str | int]]) -> str:
        """
        Format the provided items as a bulleted list.

        Arguments:
            items (list[str | dict[str, str | int]]): A list of items to format. A
                dictionary item must contain a string ``value`` and an integer
                ``indent`` from 0 through 10.

        Returns:
            content (str): Items formatted as a bulleted list.
        """
        result: list[str] = []

        for entry in items:
            if isinstance(entry, str):
                value: str = entry
                indent: int = 0
            elif isinstance(entry, dict):
                if set(entry) != {"value", "indent"}:
                    raise ValueError(
                        'Bulleted list dictionaries must contain only "value" and '
                        '"indent"'
                    )

                value = entry["value"]
                indent = entry["indent"]

                if not isinstance(value, str):
                    raise TypeError('Bulleted list dictionary "value" must be a string')

                if type(indent) is not int:
                    raise TypeError(
                        'Bulleted list dictionary "indent" must be an integer'
                    )

                if not 0 <= indent <= MARKDOWN_BULLETED_LIST_MAX_INDENT:
                    raise ValueError(
                        f'Bulleted list dictionary "indent" must be between 0 and {MARKDOWN_BULLETED_LIST_MAX_INDENT}'
                    )
            else:
                raise TypeError("Bulleted list items must be strings or dictionaries")

            result.append(f"{'  ' * indent}- {value}")

        return "\n".join(result)

    @staticmethod
    def numbered_list(items: Sequence[str | dict[str, str | int]]) -> str:
        """
        Format the provided items as a numbered list.

        Arguments:
            items (list[str | dict[str, str | int]]): A list of items to format. A
                dictionary item must contain a string ``value`` and an integer
                ``indent`` from 0 through 11.

        Returns:
            content (str): Items formatted as a numbered list.
        """
        result: list[str] = []

        for number, entry in enumerate(items, start=1):
            if isinstance(entry, str):
                value: str = entry
                indent: int = 0
            elif isinstance(entry, dict):
                if set(entry) != {"value", "indent"}:
                    raise ValueError(
                        'Numbered list dictionaries must contain only "value" and '
                        '"indent"'
                    )

                value = entry["value"]
                indent = entry["indent"]

                if not isinstance(value, str):
                    raise TypeError('Numbered list dictionary "value" must be a string')

                if type(indent) is not int:
                    raise TypeError(
                        'Numbered list dictionary "indent" must be an integer'
                    )

                if not 0 <= indent <= MARKDOWN_NUMBERED_LIST_MAX_INDENT:
                    raise ValueError(
                        f'Numbered list dictionary "indent" must be between 0 and {MARKDOWN_NUMBERED_LIST_MAX_INDENT}'
                    )
            else:
                raise TypeError("Numbered list items must be strings or dictionaries")

            result.append(f"{'   ' * indent}{number}. {value}")

        return "\n".join(result)
