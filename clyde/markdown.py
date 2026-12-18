"""Define the Markdown class and its associates."""

from collections.abc import Sequence
from enum import StrEnum

from clyde.constants import (
    MARKDOWN_ANSI_COLOR_MAX_VALUE,
    MARKDOWN_BULLETED_LIST_MAX_INDENT,
    MARKDOWN_NUMBERED_LIST_MAX_INDENT,
)
from clyde.validation import Validation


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


class AnsiColors(StrEnum):
    """
    Define the available ANSI text colors of a Discord code block.

    ANSI text colors apply to text inside a code block highlighted as ``ansi``. Each
    name describes the color that Discord renders.

    https://gist.github.com/kkrypt0nn/a02506f3712ff2d1c8ca7c9e0aed7c06

    Attributes:
        BLACK (str): Black text.

        RED (str): Red text.

        GREEN (str): Green text.

        YELLOW (str): Yellow text.

        BLUE (str): Blue text.

        PINK (str): Pink text.

        CYAN (str): Cyan text.

        WHITE (str): White text.
    """

    BLACK = "30"
    """Black text."""

    RED = "31"
    """Red text."""

    GREEN = "32"
    """Green text."""

    YELLOW = "33"
    """Yellow text."""

    BLUE = "34"
    """Blue text."""

    PINK = "35"
    """Pink text."""

    CYAN = "36"
    """Cyan text."""

    WHITE = "37"
    """White text."""


class AnsiBackgroundColors(StrEnum):
    """
    Define the available ANSI background colors of a Discord code block.

    ANSI background colors apply behind text inside a code block highlighted as
    ``ansi``. Each name describes the color that Discord renders.

    https://gist.github.com/kkrypt0nn/a02506f3712ff2d1c8ca7c9e0aed7c06

    Attributes:
        BLACK (str): Black background.

        RED (str): Red background.

        GREEN (str): Green background.

        YELLOW (str): Yellow background.

        BLUE (str): Blue background.

        PINK (str): Pink background.

        CYAN (str): Cyan background.

        WHITE (str): White background.
    """

    BLACK = "40"
    """Black background."""

    RED = "41"
    """Red background."""

    GREEN = "42"
    """Green background."""

    YELLOW = "43"
    """Yellow background."""

    BLUE = "44"
    """Blue background."""

    PINK = "45"
    """Pink background."""

    CYAN = "46"
    """Cyan background."""

    WHITE = "47"
    """White background."""


class CodeBlockLanguages(StrEnum):
    """
    Define the known syntax highlighting languages of a Discord code block.

    Discord highlights code blocks with highlight.js. This list is not exhaustive, any
    other highlight.js language name or alias can be provided as a string instead.
    Mobile clients highlight fewer languages than desktop and web clients.

    https://highlightjs.readthedocs.io/en/latest/supported-languages.html

    Attributes:
        ANSI (str): ANSI colors and styles, as formatted by ``Markdown.ansi``.

        BASH (str): Bash.

        C (str): C.

        CPP (str): C++.

        CSHARP (str): C#.

        CSS (str): CSS.

        DIFF (str): Diff.

        GO (str): Go.

        GRAPHQL (str): GraphQL.

        HTML (str): HTML.

        INI (str): INI.

        JAVA (str): Java.

        JAVASCRIPT (str): JavaScript.

        JSON (str): JSON.

        KOTLIN (str): Kotlin.

        LESS (str): Less.

        LUA (str): Lua.

        MAKEFILE (str): Makefile.

        MARKDOWN (str): Markdown.

        OBJECTIVEC (str): Objective-C.

        PERL (str): Perl.

        PHP (str): PHP.

        PHP_TEMPLATE (str): PHP template.

        PLAINTEXT (str): Plain text, without highlighting.

        PYTHON (str): Python.

        PYTHON_REPL (str): Python REPL session.

        R (str): R.

        RUBY (str): Ruby.

        RUST (str): Rust.

        SCSS (str): SCSS.

        SHELL (str): Shell session.

        SQL (str): SQL.

        SWIFT (str): Swift.

        TOML (str): TOML.

        TYPESCRIPT (str): TypeScript.

        VBNET (str): Visual Basic .NET.

        WASM (str): WebAssembly.

        XML (str): XML.

        YAML (str): YAML.
    """

    ANSI = "ansi"
    """ANSI colors and styles, as formatted by ``Markdown.ansi``."""

    BASH = "bash"
    """Bash."""

    C = "c"
    """C."""

    CPP = "cpp"
    """C++."""

    CSHARP = "csharp"
    """C#."""

    CSS = "css"
    """CSS."""

    DIFF = "diff"
    """Diff."""

    GO = "go"
    """Go."""

    GRAPHQL = "graphql"
    """GraphQL."""

    HTML = "html"
    """HTML."""

    INI = "ini"
    """INI."""

    JAVA = "java"
    """Java."""

    JAVASCRIPT = "javascript"
    """JavaScript."""

    JSON = "json"
    """JSON."""

    KOTLIN = "kotlin"
    """Kotlin."""

    LESS = "less"
    """Less."""

    LUA = "lua"
    """Lua."""

    MAKEFILE = "makefile"
    """Makefile."""

    MARKDOWN = "markdown"
    """Markdown."""

    OBJECTIVEC = "objectivec"
    """Objective-C."""

    PERL = "perl"
    """Perl."""

    PHP = "php"
    """PHP."""

    PHP_TEMPLATE = "php-template"
    """PHP template."""

    PLAINTEXT = "plaintext"
    """Plain text, without highlighting."""

    PYTHON = "python"
    """Python."""

    PYTHON_REPL = "python-repl"
    """Python REPL session."""

    R = "r"
    """R."""

    RUBY = "ruby"
    """Ruby."""

    RUST = "rust"
    """Rust."""

    SCSS = "scss"
    """SCSS."""

    SHELL = "shell"
    """Shell session."""

    SQL = "sql"
    """SQL."""

    SWIFT = "swift"
    """Swift."""

    TOML = "toml"
    """TOML."""

    TYPESCRIPT = "typescript"
    """TypeScript."""

    VBNET = "vbnet"
    """Visual Basic .NET."""

    WASM = "wasm"
    """WebAssembly."""

    XML = "xml"
    """XML."""

    YAML = "yaml"
    """YAML."""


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
    def code_block(
        content: str, highlight: CodeBlockLanguages | str | None = None
    ) -> str:
        """
        Format the provided content as a code block.

        Arguments:
            content (str): The content to format.

            highlight (CodeBlockLanguages | str | None): The language for syntax
                highlighting. Use ``CodeBlockLanguages.ANSI`` to render content
                formatted by ``Markdown.ansi``.

        Returns:
            content (str): Content formatted as a code block.
        """
        if not highlight:
            highlight = ""

        return f"```{highlight}\n{content}\n```"

    @staticmethod
    def ansi(
        content: str,
        *,
        color: AnsiColors | str | int | None = None,
        background: AnsiBackgroundColors | None = None,
        bold: bool = False,
        underline: bool = False,
    ) -> str:
        """
        Format the provided content with ANSI colors and styles.

        ANSI formatting renders only inside a code block highlighted as ``ansi``, such
        as one from ``Markdown.code_block(content, CodeBlockLanguages.ANSI)``. All
        formatting is reset after the content, so place formatted content side by side
        instead of nesting it.

        https://gist.github.com/kkrypt0nn/a02506f3712ff2d1c8ca7c9e0aed7c06

        Arguments:
            content (str): The content to format.

            color (AnsiColors | str | int | None): The color of the text, as an ANSI
                text color or an RGB color code from 0x000000 to 0xFFFFFF.

            background (AnsiBackgroundColors | None): The color behind the text.

            bold (bool): Whether to make the text bold. Default is False.

            underline (bool): Whether to underline the text. Default is False.

        Returns:
            content (str): Content formatted with ANSI colors and styles, or the
                content unchanged if no formatting was requested.

        Raises:
            ValueError: The RGB color code is not from 0x000000 to 0xFFFFFF.
        """
        codes: list[str] = []

        if bold:
            codes.append("1")

        if underline:
            codes.append("4")

        if background is not None:
            codes.append(background)

        if isinstance(color, AnsiColors):
            codes.append(color)
        elif color is not None:
            rgb: int = Validation.convert_color(color)

            if not 0 <= rgb <= MARKDOWN_ANSI_COLOR_MAX_VALUE:
                raise ValueError("ANSI color must be between 0x000000 and 0xFFFFFF")

            codes.append(f"38;2;{rgb >> 16};{rgb >> 8 & 0xFF};{rgb & 0xFF}")

        if not codes:
            return content

        return f"\u001b[{';'.join(codes)}m{content}\u001b[0m"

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
