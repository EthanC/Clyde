"""
Build rich Discord Webhook API interactions with a typed Python API.

https://github.com/EthanC/Clyde
"""

import logging

from msgspec import UNSET, UnsetType

logging.getLogger(__name__).addHandler(logging.NullHandler())

from clyde import constants
from clyde.attachment import Attachment
from clyde.component import Component
from clyde.embed import (
    Embed,
    EmbedAuthor,
    EmbedField,
    EmbedFooter,
    EmbedImage,
    EmbedThumbnail,
)
from clyde.emoji import Emoji
from clyde.markdown import (
    AnsiBackgroundColors,
    AnsiColors,
    CodeBlockLanguages,
    GuildNavigationTypes,
    Markdown,
)
from clyde.message import Message
from clyde.poll import Poll, PollAnswer, PollMediaAnswer, PollMediaQuestion
from clyde.timestamp import Timestamp, TimestampStyles
from clyde.transport import RateLimitExceeded, RequestDeadlineExceeded, RequestPolicy
from clyde.webhook import (
    AllowedMentions,
    AllowedMentionTypes,
    TopLevelComponent,
    Webhook,
)

__all__: list[str] = [
    "UNSET",
    "UnsetType",
    "Attachment",
    "Component",
    "Embed",
    "EmbedAuthor",
    "EmbedField",
    "EmbedFooter",
    "EmbedImage",
    "EmbedThumbnail",
    "Emoji",
    "AnsiBackgroundColors",
    "AnsiColors",
    "CodeBlockLanguages",
    "GuildNavigationTypes",
    "Markdown",
    "Message",
    "Poll",
    "PollAnswer",
    "PollMediaAnswer",
    "PollMediaQuestion",
    "Timestamp",
    "TimestampStyles",
    "RateLimitExceeded",
    "RequestDeadlineExceeded",
    "RequestPolicy",
    "TopLevelComponent",
    "AllowedMentions",
    "AllowedMentionTypes",
    "Webhook",
    "constants",
]
