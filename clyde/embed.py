"""Define the Embed class and its associates."""

from copy import deepcopy
from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated, Any, Final, Self, cast

import msgspec
from msgspec import UNSET, Meta, Struct, UnsetType

from clyde.constants import (
    EMBED_AUTHOR_NAME_MAX_LENGTH,
    EMBED_COLOR_MAX_VALUE,
    EMBED_DESCRIPTION_MAX_LENGTH,
    EMBED_FIELD_MAX_COUNT,
    EMBED_FIELD_NAME_MAX_LENGTH,
    EMBED_FIELD_VALUE_MAX_LENGTH,
    EMBED_FOOTER_TEXT_MAX_LENGTH,
    EMBED_IMAGE_DESCRIPTION_MAX_LENGTH,
    EMBED_IMAGE_MAX_COUNT,
    EMBED_THUMBNAIL_DESCRIPTION_MAX_LENGTH,
    EMBED_TITLE_MAX_LENGTH,
    EMBED_URL_MAX_LENGTH,
)

_ADDITIONAL_IMAGES_KEY: Final[str] = "_clyde_additional_images"


class EmbedTypes(StrEnum):
    """
    Define the available types of Discord Embeds.

    https://discord.com/developers/docs/resources/message#embed-object-embed-types

    Attributes:
        RICH (str): Generic Embed rendered from Embed attributes.
    """

    RICH = "rich"
    """Generic Embed rendered from Embed attributes."""


class EmbedFooter(Struct, kw_only=True):
    """
    Represent the Footer information of an Embed.

    https://discord.com/developers/docs/resources/message#embed-object-embed-footer-structure

    Attributes:
        text (str): Footer text.

        icon_url (UnsetType | str): URL of Footer icon (only supports HTTP(S) and Attachments).
    """

    text: Annotated[str, Meta(max_length=EMBED_FOOTER_TEXT_MAX_LENGTH)] = (
        msgspec.field()
    )
    """Footer text."""

    icon_url: UnsetType | Annotated[str, Meta(max_length=EMBED_URL_MAX_LENGTH)] = (
        msgspec.field(default=UNSET)
    )
    """URL of Footer icon (only supports HTTP(S) and Attachments)."""

    def set_text(self: Self, text: str) -> "EmbedFooter":
        """
        Set the text that will be displayed in the Embed Footer.

        Arguments:
            text (str): The text that will be displayed.

        Returns:
            self (EmbedFooter): The modified Embed Footer instance.
        """
        self.text = text

        return self

    def set_icon_url(self: Self, icon_url: str) -> "EmbedFooter":
        """
        Set the icon URL of the Embed Footer instance.

        Arguments:
            icon_url (str): An HTTP(S) or Attachment URL.

        Returns:
            self (EmbedFooter): The modified Embed Footer instance.
        """
        self.icon_url = icon_url

        return self


class EmbedImage(Struct, kw_only=True):
    """
    Represent the Image information of an Embed.

    https://discord.com/developers/docs/resources/message#embed-object-embed-image-structure

    Attributes:
        url (str): Source URL of image (only supports HTTP(S) and Attachments).

        description (str | None): Description (alt text) for the image; max 4096
            characters.
    """

    url: Annotated[str, Meta(max_length=EMBED_URL_MAX_LENGTH)] = msgspec.field()
    """Source URL of image (only supports HTTP(S) and Attachments)."""

    description: (
        UnsetType | Annotated[str, Meta(max_length=EMBED_IMAGE_DESCRIPTION_MAX_LENGTH)]
    ) = msgspec.field(default=UNSET)
    """Description (alt text) for the image; max 4096 characters."""

    def set_url(self: Self, url: str) -> "EmbedImage":
        """
        Set the URL of the Embed Image instance.

        Arguments:
            url (str): An HTTP(S) or Attachment source URL.

        Returns:
            self (EmbedImage): The modified Embed Image instance.
        """
        self.url = url

        return self

    def set_description(self: Self, description: str) -> "EmbedImage":
        """
        Set the description (alt text) of the Embed Image instance.

        Arguments:
            description (str): Description (alt text) for the image; max 4096
                characters.

        Returns:
            self (EmbedImage): The modified Embed Image instance.
        """
        self.description = description

        return self

    def remove_description(self: Self) -> "EmbedImage":
        """
        Remove the description (alt text) from the Embed Image instance.

        Returns:
            self (EmbedImage): The modified Embed Image instance.
        """
        self.description = UNSET

        return self


class EmbedThumbnail(Struct, kw_only=True):
    """
    Represent the Thumbnail information of an Embed.

    https://discord.com/developers/docs/resources/message#embed-object-embed-thumbnail-structure

    Attributes:
        url (str): Source URL of Thumbnail (only supports HTTP(S) and Attachments).

        description (str | None): Description (alt text) for the Thumbnail; max 4096
            characters.
    """

    url: Annotated[str, Meta(max_length=EMBED_URL_MAX_LENGTH)] = msgspec.field()
    """Source URL of Thumbnail (only supports HTTP(S) and Attachments)."""

    description: (
        UnsetType
        | Annotated[str, Meta(max_length=EMBED_THUMBNAIL_DESCRIPTION_MAX_LENGTH)]
    ) = msgspec.field(default=UNSET)
    """Description (alt text) for the Thumbnail; max 4096 characters."""

    def set_url(self: Self, url: str) -> "EmbedThumbnail":
        """
        Set the URL of the Embed Thumbnail instance.

        Arguments:
            url (str): An HTTP(S) or Attachment source URL.

        Returns:
            self (EmbedThumbnail): The modified Embed Thumbnail instance.
        """
        self.url = url

        return self

    def set_description(self: Self, description: str) -> "EmbedThumbnail":
        """
        Set the description (alt text) of the Embed Thumbnail instance.

        Arguments:
            description (str): Description (alt text) for the Thumbnail; max 4096
                characters.

        Returns:
            self (EmbedThumbnail): The modified Embed Thumbnail instance.
        """
        self.description = description

        return self

    def remove_description(self: Self) -> "EmbedThumbnail":
        """
        Remove the description (alt text) from the Embed Thumbnail instance.

        Returns:
            self (EmbedThumbnail): The modified Embed Thumbnail instance.
        """
        self.description = UNSET

        return self


class EmbedAuthor(Struct, kw_only=True):
    """
    Represent the Author information of an Embed.

    https://discord.com/developers/docs/resources/message#embed-object-embed-author-structure

    Attributes:
        name (str): Name of author.

        url (UnsetType | str): URL of author (only supports HTTP(S)).

        icon_url (UnsetType | str): URL of author icon (only supports HTTP(S) and Attachments).
    """

    name: Annotated[str, Meta(max_length=EMBED_AUTHOR_NAME_MAX_LENGTH)] = (
        msgspec.field()
    )
    """Name of author."""

    url: UnsetType | Annotated[str, Meta(max_length=EMBED_URL_MAX_LENGTH)] = (
        msgspec.field(default=UNSET)
    )
    """URL of author (only supports HTTP(S))."""

    icon_url: UnsetType | Annotated[str, Meta(max_length=EMBED_URL_MAX_LENGTH)] = (
        msgspec.field(default=UNSET)
    )
    """URL of author icon (only supports HTTP(S) and Attachments)."""

    def set_name(self: Self, name: str) -> "EmbedAuthor":
        """
        Set the name that will be displayed in the Embed Author.

        Arguments:
            name (str): The name that will be displayed.

        Returns:
            self (EmbedAuthor): The modified Embed Author instance.
        """
        self.name = name

        return self

    def set_url(self: Self, url: str) -> "EmbedAuthor":
        """
        Set the URL of the Embed Author instance.

        Arguments:
            url (str): An HTTP(S) URL.

        Returns:
            self (EmbedAuthor): The modified Embed Author instance.
        """
        self.url = url

        return self

    def remove_url(self: Self) -> "EmbedAuthor":
        """
        Remove the URL from the Embed Author instance.

        Returns:
            self (EmbedAuthor): The modified Embed Author instance.
        """
        self.url = UNSET

        return self

    def set_icon_url(self: Self, icon_url: str) -> "EmbedAuthor":
        """
        Set the icon URL of the Embed Author instance.

        Arguments:
            icon_url (str): An HTTP(S) or Attachment URL.

        Returns:
            self (EmbedAuthor): The modified Embed Author instance.
        """
        self.icon_url = icon_url

        return self

    def remove_icon_url(self: Self) -> "EmbedAuthor":
        """
        Remove the icon URL from the Embed Author instance.

        Returns:
            self (EmbedAuthor): The modified Embed Author instance.
        """
        self.icon_url = UNSET

        return self


class EmbedField(Struct, kw_only=True):
    """
    Represent field information in an Embed.

    https://discord.com/developers/docs/resources/message#embed-object-embed-field-structure

    Attributes:
        name (str): Name of the field.

        value (str): Value of the field.

        inline (UnsetType | bool): Whether or not this field should display inline.
    """

    name: Annotated[str, Meta(max_length=EMBED_FIELD_NAME_MAX_LENGTH)] = msgspec.field()
    """Name of the field."""

    value: Annotated[str, Meta(max_length=EMBED_FIELD_VALUE_MAX_LENGTH)] = (
        msgspec.field()
    )
    """Value of the field."""

    inline: UnsetType | bool = msgspec.field(default=UNSET)
    """Whether or not this field should display inline."""


class Embed(Struct, kw_only=True, dict=True):
    """
    Represent a Discord Embed of the Rich type.

    https://discord.com/developers/docs/resources/message#embed-object

    Attributes:
        title (UnsetType | str): Title of Embed.

        type (Final[str]): The value of EmbedTypes.RICH.

        description (UnsetType | str): Description of Embed.

        url (UnsetType | str): URL of Embed.

        timestamp (UnsetType | str): ISO8601 timestamp of Embed content.

        color (UnsetType | str | int): Color code of the Embed, from 0x000000 to
            0xFFFFFF.

        footer (UnsetType | EmbedFooter): Footer information.

        image (UnsetType | EmbedImage): Primary image information. Up to four images
            can be added with ``add_image``.

        thumbnail (UnsetType | EmbedThumbnail): Thumbnail information.

        author (UnsetType | EmbedAuthor): Author information.

        fields (UnsetType | list[EmbedField]): Fields information, max of 25.
    """

    title: UnsetType | Annotated[str, Meta(max_length=EMBED_TITLE_MAX_LENGTH)] = (
        msgspec.field(default=UNSET)
    )
    """Title of Embed."""

    type: Final[str] = msgspec.field(default=EmbedTypes.RICH)
    """The value of EmbedTypes.RICH."""

    description: (
        UnsetType | Annotated[str, Meta(max_length=EMBED_DESCRIPTION_MAX_LENGTH)]
    ) = msgspec.field(default=UNSET)
    """Description of Embed."""

    url: UnsetType | Annotated[str, Meta(max_length=EMBED_URL_MAX_LENGTH)] = (
        msgspec.field(default=UNSET)
    )
    """URL of Embed."""

    timestamp: UnsetType | str = msgspec.field(default=UNSET)
    """Timestamp of Embed content."""

    color: UnsetType | str | Annotated[int, Meta(ge=0, le=EMBED_COLOR_MAX_VALUE)] = (
        msgspec.field(default=UNSET)
    )
    """Color code of the Embed, from 0x000000 to 0xFFFFFF."""

    footer: UnsetType | EmbedFooter = msgspec.field(default=UNSET)
    """Footer information."""

    image: UnsetType | EmbedImage = msgspec.field(default=UNSET)
    """Primary image information."""

    thumbnail: UnsetType | EmbedThumbnail = msgspec.field(default=UNSET)
    """Thumbnail information."""

    author: UnsetType | EmbedAuthor = msgspec.field(default=UNSET)
    """Author information."""

    fields: (
        UnsetType | Annotated[list[EmbedField], Meta(max_length=EMBED_FIELD_MAX_COUNT)]
    ) = msgspec.field(default=UNSET)
    """Fields information, max of 25."""

    def __copy__(self: Self) -> Self:
        """Create a shallow copy that retains additional gallery images."""
        copied: Self = msgspec.structs.replace(self)
        copied.__dict__[_ADDITIONAL_IMAGES_KEY] = self.__dict__.get(
            _ADDITIONAL_IMAGES_KEY, []
        ).copy()

        return copied

    def __deepcopy__(self: Self, memo: dict[int, Any]) -> Self:
        """Create a deep copy that retains additional gallery images."""
        copied: Self = msgspec.structs.replace(self)
        memo[id(self)] = copied

        for field in msgspec.structs.fields(type(self)):
            setattr(copied, field.name, deepcopy(getattr(self, field.name), memo))

        copied.__dict__[_ADDITIONAL_IMAGES_KEY] = deepcopy(
            self.__dict__.get(_ADDITIONAL_IMAGES_KEY, []), memo
        )

        return copied

    def _texts(self: Self) -> list[str]:
        """Return the text that counts toward Discord's Embed total, as Discord measures it."""
        texts: list[UnsetType | str] = [self.title, self.description]

        if isinstance(self.footer, EmbedFooter):
            texts.append(self.footer.text)

        if isinstance(self.author, EmbedAuthor):
            texts.append(self.author.name)

        if isinstance(self.fields, list):
            for field in self.fields:
                texts.extend((field.name, field.value))

        # Discord trims surrounding whitespace before measuring text
        return [text.strip() for text in texts if isinstance(text, str)]

    def _text_length(self: Self) -> int:
        """Return the number of characters that count toward Discord's Embed total."""
        return sum(len(text) for text in self._texts())

    def _text_size(self: Self) -> int:
        """Return the UTF-8 size of the text Discord stores for the Embed."""
        texts: list[str] = self._texts()

        # Alt text does not count toward the Embed total, but Discord still stores it
        for image in (*self._images(), self.thumbnail):
            if not isinstance(image, UnsetType) and isinstance(image.description, str):
                texts.append(image.description.strip())

        return sum(len(text.encode()) for text in texts)

    def _images(self: Self) -> list[EmbedImage]:
        """Return every image associated with the Embed in display order."""
        additional_images: list[EmbedImage] = cast(
            list[EmbedImage], self.__dict__.get(_ADDITIONAL_IMAGES_KEY, [])
        )
        images: list[EmbedImage] = additional_images.copy()

        if isinstance(self.image, EmbedImage):
            images.insert(0, self.image)

        return images

    def _payload_embeds(self: Self) -> list["Embed"]:
        """Expand an image gallery into the Embeds expected by Discord."""
        images: list[EmbedImage] = self._images()

        if len(images) < 2:
            return [self]

        gallery_url: str = self.url if isinstance(self.url, str) else images[0].url
        primary: Embed = msgspec.structs.replace(self, url=gallery_url, image=images[0])

        return [
            primary,
            *[
                Embed(url=gallery_url, image=gallery_image)
                for gallery_image in images[1:]
            ],
        ]

    def set_title(self: Self, title: str) -> "Embed":
        """
        Set the title of the Embed.

        Arguments:
            title (str): Title of Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.title = title

        return self

    def remove_title(self: Self) -> "Embed":
        """
        Remove the title of the Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.title = UNSET

        return self

    def set_description(self: Self, description: str) -> "Embed":
        """
        Set the description of the Embed.

        Arguments:
            description (str): Description of Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.description = description

        return self

    def remove_description(self: Self) -> "Embed":
        """
        Remove the description of the Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.description = UNSET

        return self

    def set_url(self: Self, url: str) -> "Embed":
        """
        Set the URL of the Embed.

        Arguments:
            url (str): URL of Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.url = url

        return self

    def remove_url(self: Self) -> "Embed":
        """
        Remove the URL of the Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.url = UNSET

        return self

    def set_timestamp(self: Self, timestamp: str | int | float | datetime) -> "Embed":
        """
        Set the timestamp of the Embed.

        Arguments:
            timestamp (str | int | float | datetime): Timestamp of Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        if isinstance(timestamp, (int, float)):
            timestamp = datetime.fromtimestamp(timestamp, tz=UTC).isoformat()
        elif isinstance(timestamp, datetime):
            timestamp = timestamp.isoformat()

        self.timestamp = timestamp

        return self

    def remove_timestamp(self: Self) -> "Embed":
        """
        Remove the timestamp from the Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.timestamp = UNSET

        return self

    def set_color(self: Self, color: str | int) -> "Embed":
        """
        Set the color code of the Embed.

        Arguments:
            color (str | int): Color code of the Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.color = color

        return self

    def remove_color(self: Self) -> "Embed":
        """
        Remove the color of the Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.color = UNSET

        return self

    def set_footer(self: Self, footer: EmbedFooter) -> "Embed":
        """
        Set the footer of the Embed.

        Arguments:
            footer (EmbedFooter): An Embed Footer.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.footer = footer

        return self

    def remove_footer(self: Self) -> "Embed":
        """
        Remove the footer from the Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.footer = UNSET

        return self

    def add_image(self: Self, image: EmbedImage | list[EmbedImage]) -> "Embed":
        """
        Add one or more images to the Embed, up to a maximum of four.

        Clyde transparently expands multiple images into matching Embeds so Discord
        clients render them as one image gallery.

        Arguments:
            image (EmbedImage | list[EmbedImage]): An Embed Image or list of Embed
                Images.

        Returns:
            self (Embed): The modified Embed instance.

        Raises:
            ValueError: The addition would exceed the four image limit.
        """
        images: list[EmbedImage] = [image] if isinstance(image, EmbedImage) else image

        if len(self._images()) + len(images) > EMBED_IMAGE_MAX_COUNT:
            raise ValueError(
                f"Embeds cannot contain more than {EMBED_IMAGE_MAX_COUNT} images"
            )

        if not images:
            return self

        if not isinstance(self.image, EmbedImage):
            self.image = images[0]
            images = images[1:]

        if images:
            additional_images: list[EmbedImage] = cast(
                list[EmbedImage], self.__dict__.setdefault(_ADDITIONAL_IMAGES_KEY, [])
            )
            additional_images.extend(images)

        return self

    def remove_image(self: Self) -> "Embed":
        """
        Remove all images from the Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.image = UNSET
        self.__dict__.pop(_ADDITIONAL_IMAGES_KEY, None)

        return self

    def set_thumbnail(self: Self, thumbnail: EmbedThumbnail) -> "Embed":
        """
        Set the thumbnail of the Embed.

        Arguments:
            thumbnail (EmbedThumbnail): An Embed Thumbnail.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.thumbnail = thumbnail

        return self

    def remove_thumbnail(self: Self) -> "Embed":
        """
        Remove the thumbnail from the Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.thumbnail = UNSET

        return self

    def set_author(self: Self, author: EmbedAuthor) -> "Embed":
        """
        Set the author information of the Embed.

        Arguments:
            author (EmbedAuthor): Author information.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.author = author

        return self

    def remove_author(self: Self) -> "Embed":
        """
        Remove the author information from the Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        self.author = UNSET

        return self

    def add_field(self: Self, field: EmbedField | list[EmbedField]) -> "Embed":
        """
        Add one or more fields to the Embed.

        Arguments:
            field (EmbedField | list[EmbedField]): A field or list of fields to add to
                the Embed.

        Returns:
            self (Embed): The modified Embed instance.
        """
        if isinstance(self.fields, UnsetType):
            self.fields = []

        if isinstance(field, EmbedField):
            self.fields.append(field)
        else:
            self.fields.extend(field)

        return self

    def remove_field(self: Self, field: EmbedField | list[EmbedField] | int) -> "Embed":
        """
        Remove one or more fields from the Embed.

        Arguments:
            field (EmbedField | list[EmbedField] | int): An Embed Field, list of
                Embed Fields, or an index to remove.

        Returns:
            self (Embed): The modified Embed instance.
        """
        if isinstance(self.fields, list):
            if isinstance(field, EmbedField):
                self.fields.remove(field)
            elif isinstance(field, int):
                self.fields.pop(field)
            else:
                self.fields = [entry for entry in self.fields if entry not in field]

            # Do not retain an empty list
            if len(self.fields) == 0:
                self.fields = UNSET

        return self
