"""Define the Attachment class and its associates."""

from base64 import b64decode, b64encode
from pathlib import Path
from typing import Annotated, Final, Self

import msgspec
from msgspec import UNSET, Meta, Struct, UnsetType

from clyde.constants import (
    ATTACHMENT_DESCRIPTION_MAX_LENGTH,
    ATTACHMENT_TITLE_MAX_LENGTH,
    ATTACHMENT_WAVEFORM_MAX_LENGTH,
)

SPOILER_PREFIX: Final[str] = "SPOILER_"


class Attachment(Struct, kw_only=True):
    """
    Represent a Discord Attachment.

    https://discord.com/developers/docs/resources/message#attachment-object

    Attributes:
        filename (str): Name of the file attached.

        content (bytes): Binary content of the file attached.

        title (str): Title of the file, displayed in place of its filename.

        description (str): Description (alt text) for the file.

        spoiler (bool | None): Whether the file should be a spoiler (blurred).

        waveform (str): Base64 encoded preview of the audio in a voice message.
    """

    filename: UnsetType | str = msgspec.field(default=UNSET)
    """Name of file attached."""

    content: UnsetType | bytes = msgspec.field(default=UNSET)
    """Binary content of the file attached."""

    title: UnsetType | Annotated[str, Meta(max_length=ATTACHMENT_TITLE_MAX_LENGTH)] = (
        msgspec.field(default=UNSET)
    )
    """Title of the file, displayed in place of its filename."""

    description: (
        UnsetType | Annotated[str, Meta(max_length=ATTACHMENT_DESCRIPTION_MAX_LENGTH)]
    ) = msgspec.field(default=UNSET)
    """Description (alt text) for the file."""

    spoiler: UnsetType | bool = msgspec.field(default=UNSET)
    """Whether the file should be a spoiler (blurred)."""

    waveform: (
        UnsetType | Annotated[str, Meta(max_length=ATTACHMENT_WAVEFORM_MAX_LENGTH)]
    ) = msgspec.field(default=UNSET)
    """Base64 encoded preview of the audio in a voice message."""

    def set_filename(self: Self, filename: str) -> "Attachment":
        """
        Set the filename of the file Attachment.

        Arguments:
            filename (str): Name of the file.

        Returns:
            self (Attachment): The modified Attachment instance.
        """
        self.filename = filename

        return self

    def set_content(self: Self, content: bytes | Path) -> "Attachment":
        """
        Set the content of the file Attachment.

        Arguments:
            content (bytes | Path): Binary content of the file. If a Path is passed,
                the referenced file will be read.

        Returns:
            self (Attachment): The modified Attachment instance.
        """
        if isinstance(content, Path):
            with open(content, "rb") as handle:
                content = handle.read()

        self.content = content

        return self

    def set_title(self: Self, title: str) -> "Attachment":
        """
        Set the title of the file Attachment.

        Discord only applies a title to a newly uploaded file.

        Arguments:
            title (str): Title of the file, displayed in place of its filename.

        Returns:
            self (Attachment): The modified Attachment instance.
        """
        # Discord trims surrounding whitespace before measuring a title
        if len(title.strip()) > ATTACHMENT_TITLE_MAX_LENGTH:
            raise ValueError(
                f"Attachment title must be {ATTACHMENT_TITLE_MAX_LENGTH:,} or fewer characters"
            )

        self.title = title

        return self

    def set_description(self: Self, description: str) -> "Attachment":
        """
        Set the description (alt text) of the file Attachment.

        Arguments:
            description (str): Description (alt text) for the file.

        Returns:
            self (Attachment): The modified Attachment instance.
        """
        if len(description) > ATTACHMENT_DESCRIPTION_MAX_LENGTH:
            raise ValueError(
                f"Attachment description must be {ATTACHMENT_DESCRIPTION_MAX_LENGTH:,} or fewer characters"
            )

        self.description = description

        return self

    def set_waveform(self: Self, waveform: bytes | str) -> "Attachment":
        """
        Set the waveform of an audio Attachment, which a voice message displays.

        Arguments:
            waveform (bytes | str): Amplitudes of the audio with one byte for each data
                point, or those bytes encoded as base64.

        Returns:
            self (Attachment): The modified Attachment instance.

        Raises:
            ValueError: The waveform is not base64 encoded, or it is too long.
        """
        if isinstance(waveform, bytes):
            waveform = b64encode(waveform).decode("ascii")
        else:
            try:
                b64decode(waveform, validate=True)
            except ValueError as error:
                raise ValueError(
                    "Attachment waveform must be base64 encoded"
                ) from error

        if len(waveform) > ATTACHMENT_WAVEFORM_MAX_LENGTH:
            raise ValueError(
                f"Attachment waveform must be {ATTACHMENT_WAVEFORM_MAX_LENGTH:,} or fewer base64 characters"
            )

        self.waveform = waveform

        return self

    def remove_waveform(self: Self) -> "Attachment":
        """
        Remove the waveform of the Attachment.

        Returns:
            self (Attachment): The modified Attachment instance.
        """
        self.waveform = UNSET

        return self

    def set_spoiler(self: Self, spoiler: bool) -> "Attachment":
        """
        Toggle whether the file Attachment is a spoiler.

        Arguments:
            spoiler (bool): True if the file should be a spoiler (blurred).

        Returns:
            self (Attachment): The modified Attachment instance.
        """
        self.spoiler = spoiler

        if isinstance(self.filename, str):
            if spoiler and not self.filename.startswith(SPOILER_PREFIX):
                self.set_filename(SPOILER_PREFIX + self.filename)
            elif not spoiler and self.filename.startswith(SPOILER_PREFIX):
                self.set_filename(self.filename.removeprefix(SPOILER_PREFIX))

        return self
