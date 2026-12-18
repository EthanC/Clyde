"""Define constants shared across the Clyde package."""

from typing import Final

EMBED_IMAGE_MAX_COUNT: Final[int] = 4
"""Maximum number of images allowed in an Embed image gallery."""

EMBED_IMAGE_DESCRIPTION_MAX_LENGTH: Final[int] = 4096
"""
Maximum number of characters allowed in an Embed Image description.

https://docs.discord.com/developers/resources/message#embed-object-embed-image-structure
"""

EMBED_THUMBNAIL_DESCRIPTION_MAX_LENGTH: Final[int] = 4096
"""
Maximum number of characters allowed in an Embed Thumbnail description.

https://docs.discord.com/developers/resources/message#embed-object-embed-image-structure
"""

ATTACHMENT_DESCRIPTION_MAX_LENGTH: Final[int] = 1024
"""
Maximum number of characters allowed in an Attachment description.

https://docs.discord.com/developers/resources/message#attachment-object
"""

ATTACHMENT_TITLE_MAX_LENGTH: Final[int] = 1024
"""
Maximum number of characters allowed in an Attachment title.

https://docs.discord.com/developers/resources/message#attachment-object
"""

WEBHOOK_FILE_UPLOAD_MAX_SIZE: Final[int] = 20 * 1024 * 1024
"""
Maximum combined size in bytes of files uploaded by a Webhook request.

https://docs.discord.com/developers/reference#uploading-files
"""

WEBHOOK_APPLIED_TAG_MAX_COUNT: Final[int] = 5
"""
Maximum number of tags a Webhook can apply to the thread it creates.

https://docs.discord.com/developers/resources/webhook#execute-webhook
"""

MESSAGE_EMBED_MAX_COUNT: Final[int] = 10
"""
Maximum total number of Embeds allowed in a message.

https://docs.discord.com/developers/resources/message#embed-object-embed-limits
"""

MESSAGE_COMPONENT_MAX_COUNT: Final[int] = 40
"""
Maximum total number of Components allowed in a Components V2 message.

https://docs.discord.com/developers/change-log#raised-component-limits
"""

COMPONENT_ID_MAX_VALUE: Final[int] = 2**31 - 1
"""
Maximum value allowed for the identifier of a Component.

https://docs.discord.com/developers/components/reference#anatomy-of-a-component
"""

OVERFLOW_MENU_ACTION_ITEM_MAX_COUNT: Final[int] = 8
"""
Maximum total number of Menu Action Items allowed across the groups of an Overflow Menu.

https://docs.discord.com/developers/components/reference#overflow-menu
"""
