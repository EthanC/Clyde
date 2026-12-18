"""Define the Button class and its associates."""

from enum import IntEnum
from typing import Annotated, Self

import msgspec
from msgspec import UNSET, Meta, UnsetType

from clyde.component import Component, ComponentTypes
from clyde.constants import BUTTON_LABEL_MAX_LENGTH, BUTTON_URL_MAX_LENGTH
from clyde.emoji import Emoji


class ButtonStyles(IntEnum):
    """
    Define the available styles of a Button Component.

    https://discord.com/developers/docs/components/reference#button-button-styles

    Attributes:
        LINK (int): Navigates to a URL.
    """

    LINK = 5
    """Navigates to a URL."""


class Button(Component, kw_only=True):
    """
    Represent a Button, an interactive Component that can only be used in messages.

    A Button creates clickable elements that users can interact with. Buttons must be placed
    inside an Action Row or a Section's Accessory field.

    https://discord.com/developers/docs/components/reference#button

    Attributes:
        type (ComponentTypes): The value of ComponentTypes.BUTTON.

        style (ButtonStyles): A Button Style.
    """

    type: ComponentTypes
    """The value of ComponentTypes.BUTTON."""

    style: ButtonStyles
    """A Button Style."""

    def set_style(self: Self, style: ButtonStyles) -> "Button":
        """
        Set the style of the Button.

        Arguments:
            style (ButtonStyles): A style for the Button.

        Returns:
            self (Button): The modified Button instance.
        """
        self.style = style

        return self


class LinkButton(Button, kw_only=True):
    """
    Represent a Button Component navigates to a URL.

    A Link Button must have a label, an emoji, or both.

    https://discord.com/developers/docs/components/reference#button

    Attributes:
        style (ButtonStyles): The value of ButtonStyles.LINK.

        label (str | None): Text that appears on the Button; max 80 characters.

        url (str): URL for link-style Buttons; max 512 characters.

        emoji (Emoji | None): Emoji that appears on the Button.

        disabled (bool | None): Whether the Button is disabled.
    """

    type: ComponentTypes = msgspec.field(default=ComponentTypes.BUTTON)
    """The value of ComponentTypes.BUTTON."""

    style: ButtonStyles = msgspec.field(default=ButtonStyles.LINK)
    """The value of ButtonStyles.LINK."""

    label: UnsetType | Annotated[str, Meta(max_length=BUTTON_LABEL_MAX_LENGTH)] = (
        msgspec.field(default=UNSET)
    )
    """Text that appears on the Button; max 80 characters."""

    url: Annotated[str, Meta(max_length=BUTTON_URL_MAX_LENGTH)] = msgspec.field()
    """URL for link-style Buttons; max 512 characters."""

    emoji: UnsetType | Emoji = msgspec.field(default=UNSET)
    """Emoji that appears on the Button."""

    disabled: UnsetType | bool = msgspec.field(default=UNSET)
    """Whether the Button is disabled."""

    def set_label(self: Self, label: str) -> "LinkButton":
        """
        Set the label of the Link Button.

        Arguments:
            label (str): Text that appears on the Button; max 80 characters.

        Returns:
            self (LinkButton): The modified Link Button instance.
        """
        self.label = label

        return self

    def remove_label(self: Self) -> "LinkButton":
        """
        Remove the label from the Link Button.

        A Link Button without a label must have an emoji.

        Returns:
            self (LinkButton): The modified Link Button instance.
        """
        self.label = UNSET

        return self

    def set_url(self: Self, url: str) -> "LinkButton":
        """
        Set the URL of the Link Button.

        Arguments:
            url (str): URL for the link-style Button.

        Returns:
            self (LinkButton): The modified Link Button instance.
        """
        self.url = url

        return self

    def set_emoji(self: Self, emoji: Emoji | str) -> "LinkButton":
        """
        Set the emoji of the Link Button.

        Arguments:
            emoji (Emoji | str): An Emoji, or the Unicode character of a standard emoji.

        Returns:
            self (LinkButton): The modified Link Button instance.
        """
        if isinstance(emoji, str):
            emoji = Emoji(name=emoji)

        self.emoji = emoji

        return self

    def remove_emoji(self: Self) -> "LinkButton":
        """
        Remove the emoji from the Link Button.

        Returns:
            self (LinkButton): The modified Link Button instance.
        """
        self.emoji = UNSET

        return self

    def set_disabled(self: Self, disabled: bool) -> "LinkButton":
        """
        Set whether the Link Button is disabled.

        Arguments:
            disabled (bool): True if the Button should be disabled.

        Returns:
            self (LinkButton): The modified Link Button instance.
        """
        self.disabled = disabled

        return self

    def remove_disabled(self: Self) -> "LinkButton":
        """
        Remove whether the Link Button is disabled.

        Returns:
            self (LinkButton): The modified Link Button instance.
        """
        self.disabled = UNSET

        return self
