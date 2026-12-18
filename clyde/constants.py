"""
Define the limits Discord places on Webhook requests.

Clyde validates against these values before sending a request. They are public so that
applications can truncate, paginate, or validate their own content against the same
limits.
"""

from typing import Final

WEBHOOK_FILE_UPLOAD_MAX_SIZE: Final[int] = 20 * 1024 * 1024
"""
Maximum size in bytes of each file uploaded by a Webhook request. Discord accepts more
than one file of this size in a request.

https://docs.discord.com/developers/reference#uploading-files
"""

WEBHOOK_USERNAME_MAX_LENGTH: Final[int] = 80
"""
Maximum number of characters allowed in the username of a Webhook.

https://docs.discord.com/developers/resources/webhook#create-webhook
"""

WEBHOOK_USERNAME_FORBIDDEN_SUBSTRINGS: Final[tuple[str, ...]] = (
    "```",
    "clyde",
    "discord",
    "system message",
    "wumpus",
)
"""
Text that the username of a Webhook cannot contain, regardless of case. Discord does not
document every restriction, so it can reject other names.

https://docs.discord.com/developers/resources/user#usernames-and-nicknames
"""

WEBHOOK_USERNAME_FORBIDDEN_NAMES: Final[tuple[str, ...]] = ("everyone", "here")
"""
Names that a Webhook cannot use as its username, regardless of case.

https://docs.discord.com/developers/resources/user#usernames-and-nicknames
"""

WEBHOOK_AVATAR_URL_MAX_LENGTH: Final[int] = 2048
"""
Maximum number of characters allowed in the URL of a Webhook avatar.

https://docs.discord.com/developers/resources/webhook#execute-webhook
"""

WEBHOOK_THREAD_NAME_MAX_LENGTH: Final[int] = 100
"""
Maximum number of characters allowed in the name of a thread that a Webhook creates.

https://docs.discord.com/developers/resources/webhook#execute-webhook
"""

WEBHOOK_APPLIED_TAG_MAX_COUNT: Final[int] = 5
"""
Maximum number of tags a Webhook can apply to the thread it creates.

https://docs.discord.com/developers/resources/webhook#execute-webhook
"""

AUDIT_LOG_REASON_MAX_LENGTH: Final[int] = 512
"""
Maximum number of characters allowed in an audit log reason.

https://docs.discord.com/developers/resources/audit-log
"""

MESSAGE_CONTENT_MAX_LENGTH: Final[int] = 2000
"""
Maximum number of characters allowed in the content of a message.

https://docs.discord.com/developers/resources/webhook#execute-webhook
"""

MESSAGE_EMBED_MAX_COUNT: Final[int] = 10
"""
Maximum total number of Embeds allowed in a message.

https://docs.discord.com/developers/resources/message#embed-object-embed-limits
"""

MESSAGE_EMBED_TEXT_MAX_LENGTH: Final[int] = 6000
"""
Maximum number of characters allowed across the title, description, field names, field
values, footer text, and author name of every Embed in a message.

https://docs.discord.com/developers/resources/message#embed-object-embed-limits
"""

MESSAGE_COMPONENT_MAX_COUNT: Final[int] = 40
"""
Maximum total number of Components allowed in a Components V2 message.

https://docs.discord.com/developers/change-log#raised-component-limits
"""

MESSAGE_ATTACHMENT_MAX_COUNT: Final[int] = 10
"""
Maximum number of Attachments allowed in a message, counting both uploaded files and the
Attachments retained by an edit. Discord enforces this limit without documenting it.

https://docs.discord.com/developers/reference#uploading-files
"""

MESSAGE_ACTION_ROW_MAX_COUNT: Final[int] = 5
"""
Maximum number of top-level Action Rows allowed in a message that does not use
Components V2.

https://docs.discord.com/developers/components/reference#legacy-message-component-behavior
"""

MESSAGE_TEXT_DISPLAY_CONTENT_MAX_LENGTH: Final[int] = 4000
"""
Maximum number of characters allowed across every Text Display in a message.

https://docs.discord.com/developers/components/reference#text-display
"""

MESSAGE_TEXT_MAX_SIZE: Final[int] = 10 * 1024
"""
Maximum combined size in bytes, encoded as UTF-8, of the text in a message.

Discord rejects a message that is too large to store, which text made of multi-byte
characters reaches well before the character limits. Discord enforces this limit without
documenting it, and its exact threshold falls as the name and avatar of the Webhook
grow. Discord accepted at most 10,167 bytes of text when measured, so text above this
value is always rejected, while text slightly below it can still be.

https://docs.discord.com/developers/resources/webhook#execute-webhook
"""

ALLOWED_MENTIONS_ROLE_MAX_COUNT: Final[int] = 100
"""
Maximum number of role IDs allowed in an Allowed Mentions object.

https://docs.discord.com/developers/resources/message#allowed-mentions-object
"""

ALLOWED_MENTIONS_USER_MAX_COUNT: Final[int] = 100
"""
Maximum number of user IDs allowed in an Allowed Mentions object.

https://docs.discord.com/developers/resources/message#allowed-mentions-object
"""

ATTACHMENT_URL_SCHEME: Final[str] = "attachment://"
"""
URL scheme that references a file uploaded with the message by its filename. A File
Component only supports URLs with this scheme.

https://docs.discord.com/developers/reference#uploading-files
"""

ATTACHMENT_WAVEFORM_MAX_LENGTH: Final[int] = 400
"""
Maximum number of characters allowed in the base64 encoded waveform of a voice message,
which is 300 data points. Discord's documentation describes waveforms of up to 256 data
points.

https://docs.discord.com/developers/resources/message#voice-messages
"""

ATTACHMENT_TITLE_MAX_LENGTH: Final[int] = 1024
"""
Maximum number of characters allowed in an Attachment title.

https://docs.discord.com/developers/resources/message#attachment-object
"""

ATTACHMENT_DESCRIPTION_MAX_LENGTH: Final[int] = 1024
"""
Maximum number of characters allowed in an Attachment description.

https://docs.discord.com/developers/resources/message#attachment-object
"""

EMBED_TITLE_MAX_LENGTH: Final[int] = 256
"""
Maximum number of characters allowed in an Embed title.

https://docs.discord.com/developers/resources/message#embed-object-embed-limits
"""

EMBED_DESCRIPTION_MAX_LENGTH: Final[int] = 4096
"""
Maximum number of characters allowed in an Embed description.

https://docs.discord.com/developers/resources/message#embed-object-embed-limits
"""

EMBED_URL_MAX_LENGTH: Final[int] = 2048
"""
Maximum number of characters allowed in each URL of an Embed, including those of its
images, author, and footer. Discord enforces this limit without documenting it.

https://docs.discord.com/developers/resources/message#embed-object
"""

EMBED_COLOR_MAX_VALUE: Final[int] = 0xFFFFFF
"""
Maximum value allowed for the color code of an Embed.

https://docs.discord.com/developers/resources/message#embed-object
"""

EMBED_FIELD_MAX_COUNT: Final[int] = 25
"""
Maximum number of fields allowed in an Embed.

https://docs.discord.com/developers/resources/message#embed-object-embed-limits
"""

EMBED_FIELD_NAME_MAX_LENGTH: Final[int] = 256
"""
Maximum number of characters allowed in the name of an Embed Field.

https://docs.discord.com/developers/resources/message#embed-object-embed-limits
"""

EMBED_FIELD_VALUE_MAX_LENGTH: Final[int] = 1024
"""
Maximum number of characters allowed in the value of an Embed Field.

https://docs.discord.com/developers/resources/message#embed-object-embed-limits
"""

EMBED_FOOTER_TEXT_MAX_LENGTH: Final[int] = 2048
"""
Maximum number of characters allowed in the text of an Embed Footer.

https://docs.discord.com/developers/resources/message#embed-object-embed-limits
"""

EMBED_AUTHOR_NAME_MAX_LENGTH: Final[int] = 256
"""
Maximum number of characters allowed in the name of an Embed Author.

https://docs.discord.com/developers/resources/message#embed-object-embed-limits
"""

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

POLL_QUESTION_TEXT_MAX_LENGTH: Final[int] = 300
"""
Maximum number of characters allowed in the text of a Poll question.

https://docs.discord.com/developers/resources/poll#poll-media-object
"""

POLL_ANSWER_TEXT_MAX_LENGTH: Final[int] = 55
"""
Maximum number of characters allowed in the text of a Poll answer.

https://docs.discord.com/developers/resources/poll#poll-media-object
"""

POLL_ANSWER_MAX_COUNT: Final[int] = 10
"""
Maximum number of answers allowed in a Poll.

https://docs.discord.com/developers/resources/poll#poll-create-request-object
"""

POLL_DURATION_MAX_VALUE: Final[int] = 768
"""
Maximum number of hours a Poll can be open for, which is 32 days.

https://docs.discord.com/developers/resources/poll#poll-create-request-object
"""

COMPONENT_ID_MAX_VALUE: Final[int] = 2**31 - 1
"""
Maximum value allowed for the identifier of a Component.

https://docs.discord.com/developers/components/reference#anatomy-of-a-component
"""

ACTION_ROW_COMPONENT_MAX_COUNT: Final[int] = 5
"""
Maximum number of Buttons and Overflow Menus allowed in an Action Row.

https://docs.discord.com/developers/components/reference#action-row
"""

BUTTON_LABEL_MAX_LENGTH: Final[int] = 80
"""
Maximum number of characters allowed in the label of a Button.

https://docs.discord.com/developers/components/reference#button
"""

BUTTON_URL_MAX_LENGTH: Final[int] = 512
"""
Maximum number of characters allowed in the URL of a Link Button.

https://docs.discord.com/developers/components/reference#button
"""

TEXT_DISPLAY_CONTENT_MAX_LENGTH: Final[int] = 4000
"""
Maximum number of characters allowed in the content of a Text Display.

https://docs.discord.com/developers/components/reference#text-display
"""

SECTION_COMPONENT_MAX_COUNT: Final[int] = 3
"""
Maximum number of Text Displays allowed in a Section.

https://docs.discord.com/developers/components/reference#section
"""

CONTAINER_ACCENT_COLOR_MAX_VALUE: Final[int] = 0xFFFFFF
"""
Maximum value allowed for the accent color of a Container.

https://docs.discord.com/developers/components/reference#container
"""

UNFURLED_MEDIA_ITEM_URL_MAX_LENGTH: Final[int] = 2048
"""
Maximum number of characters allowed in the URL of an Unfurled Media Item, which a
Thumbnail, Media Gallery Item, or File uses. Discord enforces this limit without
documenting it.

https://docs.discord.com/developers/components/reference#unfurled-media-item
"""

THUMBNAIL_DESCRIPTION_MAX_LENGTH: Final[int] = 1024
"""
Maximum number of characters allowed in the alt text of a Thumbnail.

https://docs.discord.com/developers/components/reference#thumbnail
"""

MEDIA_GALLERY_ITEM_DESCRIPTION_MAX_LENGTH: Final[int] = 1024
"""
Maximum number of characters allowed in the alt text of a Media Gallery Item.

https://docs.discord.com/developers/components/reference#media-gallery-media-gallery-item-structure
"""

MEDIA_GALLERY_ITEM_MAX_COUNT: Final[int] = 10
"""
Maximum number of items allowed in a Media Gallery.

https://docs.discord.com/developers/components/reference#media-gallery
"""

COLLAPSIBLE_ITEM_MAX_COUNT: Final[int] = 10
"""
Maximum number of items allowed in a Collapsible.

https://docs.discord.com/developers/components/reference#collapsible
"""

COLLAPSIBLE_ITEM_LABEL_MAX_LENGTH: Final[int] = 100
"""
Maximum number of characters allowed in the label of a Collapsible Item.

https://docs.discord.com/developers/components/reference#collapsible-collapsible-item-structure
"""

COLLAPSIBLE_ITEM_DESCRIPTION_MAX_LENGTH: Final[int] = 100
"""
Maximum number of characters allowed in the description of a Collapsible Item.

https://docs.discord.com/developers/components/reference#collapsible-collapsible-item-structure
"""

OVERFLOW_MENU_GROUP_MAX_COUNT: Final[int] = 8
"""
Maximum number of groups allowed in an Overflow Menu.

https://docs.discord.com/developers/components/reference#overflow-menu
"""

OVERFLOW_MENU_GROUP_LABEL_MAX_LENGTH: Final[int] = 80
"""
Maximum number of characters allowed in the label of an Overflow Menu Group.

https://docs.discord.com/developers/components/reference#overflow-menu-overflow-menu-group-structure
"""

OVERFLOW_MENU_ACTION_ITEM_MAX_COUNT: Final[int] = 8
"""
Maximum total number of Menu Action Items allowed across the groups of an Overflow Menu.

https://docs.discord.com/developers/components/reference#overflow-menu
"""

MENU_ACTION_ITEM_LABEL_MAX_LENGTH: Final[int] = 80
"""
Maximum number of characters allowed in the label of a Menu Action Item.

https://docs.discord.com/developers/components/reference#menu-action-item
"""

MENU_ACTION_ITEM_DESCRIPTION_MAX_LENGTH: Final[int] = 100
"""
Maximum number of characters allowed in the description of a Menu Action Item.

https://docs.discord.com/developers/components/reference#menu-action-item
"""

MENU_ACTION_ITEM_URL_MAX_LENGTH: Final[int] = 512
"""
Maximum number of characters allowed in the URL of a Menu Action Item.

https://docs.discord.com/developers/components/reference#menu-action-item
"""

MARKDOWN_BULLETED_LIST_MAX_INDENT: Final[int] = 10
"""Maximum indentation level Discord renders in a bulleted list."""

MARKDOWN_NUMBERED_LIST_MAX_INDENT: Final[int] = 11
"""Maximum indentation level Discord renders in a numbered list."""

MARKDOWN_ANSI_COLOR_MAX_VALUE: Final[int] = 0xFFFFFF
"""
Maximum value allowed for the RGB color code of ANSI text.

https://gist.github.com/kkrypt0nn/a02506f3712ff2d1c8ca7c9e0aed7c06
"""
