"""Define the Emoji class and its associates."""

from typing import Self

import msgspec
from msgspec import UNSET, Struct, UnsetType


class Emoji(Struct, kw_only=True):
    """
    Represent a partial Discord Emoji object.

    A standard emoji is identified by its name, a single Unicode emoji character. Discord
    does not accept shortcodes such as `:wave:` as a name.

    A custom emoji is identified by its ID, which is all Discord requires; it resolves the
    name and ignores one that is provided. The Webhook must have access to the custom emoji.

    https://docs.discord.com/developers/resources/emoji#emoji-object

    Attributes:
        name (UnsetType | str): The Unicode character of a standard emoji, or the name of
            a custom emoji.

        id (UnsetType | str): The ID of a custom emoji.

        animated (UnsetType | bool): Whether the custom emoji is animated.
    """

    name: UnsetType | str = msgspec.field(default=UNSET)
    """The Unicode character of a standard emoji, or the name of a custom emoji."""

    id: UnsetType | str = msgspec.field(default=UNSET)
    """The ID of a custom emoji."""

    animated: UnsetType | bool = msgspec.field(default=UNSET)
    """Whether the custom emoji is animated."""

    def _validate(self: Self) -> None:
        """Validate that the Emoji identifies a custom or a standard emoji."""
        if not isinstance(self.id, UnsetType) and self.id:
            return

        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Emoji require a name or an ID")

        # No Unicode emoji consists of ASCII characters alone
        if self.name.strip().isascii():
            raise ValueError(
                f'Emoji name "{self.name}" must be a Unicode emoji, not a shortcode, unless the Emoji has an ID'
            )

    def set_name(self: Self, name: str) -> "Emoji":
        """
        Set the name of the Emoji.

        Arguments:
            name (str): The Unicode character of a standard emoji, or the name of a
                custom emoji.

        Returns:
            self (Emoji): The modified Emoji instance.
        """
        self.name = name

        return self

    def remove_name(self: Self) -> "Emoji":
        """
        Remove the name from the Emoji.

        Returns:
            self (Emoji): The modified Emoji instance.
        """
        self.name = UNSET

        return self

    def set_id(self: Self, id: str) -> "Emoji":
        """
        Set the ID of the Emoji.

        Arguments:
            id (str): The ID of a custom emoji.

        Returns:
            self (Emoji): The modified Emoji instance.
        """
        self.id = id

        return self

    def remove_id(self: Self) -> "Emoji":
        """
        Remove the ID from the Emoji.

        Returns:
            self (Emoji): The modified Emoji instance.
        """
        self.id = UNSET

        return self

    def set_animated(self: Self, animated: bool) -> "Emoji":
        """
        Set whether the Emoji is animated.

        Arguments:
            animated (bool): True if the custom emoji is animated.

        Returns:
            self (Emoji): The modified Emoji instance.
        """
        self.animated = animated

        return self

    def remove_animated(self: Self) -> "Emoji":
        """
        Remove whether the Emoji is animated.

        Returns:
            self (Emoji): The modified Emoji instance.
        """
        self.animated = UNSET

        return self
