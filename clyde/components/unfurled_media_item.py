"""Define the Unfurled Media Item class and its associates."""

from typing import Annotated, Self

import msgspec
from msgspec import UNSET, Meta, Struct, UnsetType

from clyde.constants import UNFURLED_MEDIA_ITEM_URL_MAX_LENGTH


class UnfurledMediaItem(Struct, kw_only=True):
    """
    Represent an Unfurled Media Item structure.

    https://discord.com/developers/docs/components/reference#unfurled-media-item-structure

    Attributes:
        url (str): Supports arbitrary URLs and attachment://<filename> references.
    """

    url: (
        UnsetType | Annotated[str, Meta(max_length=UNFURLED_MEDIA_ITEM_URL_MAX_LENGTH)]
    ) = msgspec.field(default=UNSET)
    """Supports arbitrary URLs and attachment://<filename> references."""

    def set_url(self: Self, url: str) -> "UnfurledMediaItem":
        """
        Set the URL of the Unfurled Media Item.

        Arguments:
            url (str): Supports arbitrary URLs and attachment://<filename> references.

        Returns:
            self (UnfurledMediaItem): The modified Unfurled Media Item instance.
        """
        self.url = url

        return self
