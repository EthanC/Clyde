"""Define the Thumbnail class and its associates."""

from enum import IntEnum
from typing import Annotated, Self

import msgspec
from msgspec import UNSET, Meta, UnsetType

from clyde.component import Component, ComponentTypes
from clyde.components.unfurled_media_item import UnfurledMediaItem
from clyde.constants import THUMBNAIL_DESCRIPTION_MAX_LENGTH


class ThumbnailSizes(IntEnum):
    """
    An enumeration representing the display size of a Thumbnail.

    Thumbnails are square. Responsive sizes switch to a smaller size when the message has
    less room to display, such as on mobile.

    https://discord.com/developers/docs/components/reference#thumbnail-thumbnail-sizes

    Attributes:
        LARGE_RESPONSIVE (int): The large size, smaller on narrower layouts (default).

        LARGE (int): The large size.

        MEDIUM_RESPONSIVE (int): The medium size, smaller on narrower layouts.

        MEDIUM (int): The medium size.

        SMALL (int): The small size.
    """

    LARGE_RESPONSIVE = 0
    """Large, smaller on narrower layouts (default)."""

    LARGE = 1
    """Large."""

    MEDIUM_RESPONSIVE = 2
    """Medium, smaller on narrower layouts."""

    MEDIUM = 3
    """Medium."""

    SMALL = 4
    """Small."""


class Thumbnail(Component, kw_only=True, tag="Thumbnail"):
    """
    Represent a Discord Component of the Thumbnail type.

    A Thumbnail is a content Component that is a small image only usable as an Accessory
    in a Section. The preview comes from an Unfurled Media Item.

    https://discord.com/developers/docs/components/reference#thumbnail

    Attributes:
        type (ComponentTypes): The value of ComponentTypes.THUMBNAIL.

        media (UnfurledMediaItem): A URL or attachment.

        description (str | None): Alt text for the media; max 1,024 characters.

        spoiler (bool | None): Whether the Thumbnail should be a spoiler (blurred).

        size (ThumbnailSizes | None): Display size of the Thumbnail.
    """

    type: ComponentTypes = msgspec.field(default=ComponentTypes.THUMBNAIL)
    """The value of ComponentTypes.THUMBNAIL."""

    media: UnfurledMediaItem = msgspec.field()
    """A URL or attachment."""

    description: (
        UnsetType
        | Annotated[
            str, Meta(min_length=1, max_length=THUMBNAIL_DESCRIPTION_MAX_LENGTH)
        ]
    ) = msgspec.field(default=UNSET)
    """Alt text for the media; max 1,024 characters."""

    spoiler: UnsetType | bool = msgspec.field(default=UNSET)
    """Whether the Thumbnail should be a spoiler (blurred)."""

    size: UnsetType | ThumbnailSizes = msgspec.field(default=UNSET)
    """Display size of the Thumbnail."""

    def set_media(self: Self, media: UnfurledMediaItem | str) -> "Thumbnail":
        """
        Set the URL or attachment for the Thumbnail.

        Arguments:
            media (UnfurledMediaItem | str): A URL or attachment.

        Returns:
            self (Thumbnail): The modified Thumbnail instance.
        """
        if isinstance(media, str):
            media = UnfurledMediaItem(url=media)

        self.media = media

        return self

    def set_description(self: Self, description: str) -> "Thumbnail":
        """
        Set the alt text for the Thumbnail.

        Arguments:
            description (str | None): The alt text to set for the Thumbnail.

        Returns:
            self (Thumbnail): The modified Thumbnail instance.
        """
        self.description = description

        return self

    def remove_description(self: Self) -> "Thumbnail":
        """
        Remove the alt text from the Thumbnail.

        Returns:
            self (Thumbnail): The modified Thumbnail instance.
        """
        self.description = UNSET

        return self

    def set_spoiler(self: Self, spoiler: bool) -> "Thumbnail":
        """
        Set whether the Thumbnail should be a spoiler (blurred).

        Arguments:
            spoiler (bool): True if the Thumbnail should be a spoiler (blurred).

        Returns:
            self (Thumbnail): The modified Thumbnail instance.
        """
        self.spoiler = spoiler

        return self

    def remove_spoiler(self: Self) -> "Thumbnail":
        """
        Remove whether the Thumbnail should be a spoiler (blurred).

        Returns:
            self (Thumbnail): The modified Thumbnail instance.
        """
        self.spoiler = UNSET

        return self

    def set_size(self: Self, size: ThumbnailSizes) -> "Thumbnail":
        """
        Set the display size of the Thumbnail.

        Arguments:
            size (ThumbnailSizes): The display size of the Thumbnail.

        Returns:
            self (Thumbnail): The modified Thumbnail instance.
        """
        self.size = size

        return self

    def remove_size(self: Self) -> "Thumbnail":
        """
        Remove the display size from the Thumbnail.

        Discord displays the Thumbnail at the default size, ThumbnailSizes.LARGE_RESPONSIVE.

        Returns:
            self (Thumbnail): The modified Thumbnail instance.
        """
        self.size = UNSET

        return self
