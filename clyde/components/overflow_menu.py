"""Define the Overflow Menu class and its associates."""

from enum import IntEnum
from typing import Annotated, Final, Iterable, Self, cast
from weakref import ReferenceType, ref

import msgspec
from msgspec import UNSET, Meta, Struct, UnsetType

from clyde.component import Component, ComponentTypes, _ComponentOwner
from clyde.constants import (
    MENU_ACTION_ITEM_DESCRIPTION_MAX_LENGTH,
    MENU_ACTION_ITEM_LABEL_MAX_LENGTH,
    MENU_ACTION_ITEM_URL_MAX_LENGTH,
    OVERFLOW_MENU_ACTION_ITEM_MAX_COUNT,
    OVERFLOW_MENU_GROUP_LABEL_MAX_LENGTH,
    OVERFLOW_MENU_GROUP_MAX_COUNT,
)
from clyde.emoji import Emoji

_GROUP_MENUS_KEY: Final[str] = "_clyde_overflow_menus"


class MenuActionItemStyles(IntEnum):
    """
    Define the available styles of a Menu Action Item Component.

    https://docs.discord.com/developers/components/reference#menu-action-item-menu-action-item-styles

    Attributes:
        LINK (int): Navigates to a URL.
    """

    LINK = 3
    """Navigates to a URL."""


class MenuActionItem(Component, kw_only=True):
    """
    Represent a Menu Action Item, a single action within an Overflow Menu.

    Menu Action Items must be placed inside an Overflow Menu Group.

    https://docs.discord.com/developers/components/reference#menu-action-item

    Attributes:
        type (ComponentTypes): The value of ComponentTypes.MENU_ACTION_ITEM.

        style (MenuActionItemStyles): A Menu Action Item Style.
    """

    type: ComponentTypes
    """The value of ComponentTypes.MENU_ACTION_ITEM."""

    style: MenuActionItemStyles
    """A Menu Action Item Style."""

    def set_style(self: Self, style: MenuActionItemStyles) -> "MenuActionItem":
        """
        Set the style of the Menu Action Item.

        Arguments:
            style (MenuActionItemStyles): A style for the Menu Action Item.

        Returns:
            self (MenuActionItem): The modified Menu Action Item instance.
        """
        self.style = style

        return self


class LinkMenuActionItem(MenuActionItem, kw_only=True):
    """
    Represent a Menu Action Item Component that navigates to a URL.

    https://docs.discord.com/developers/components/reference#menu-action-item

    Attributes:
        type (ComponentTypes): The value of ComponentTypes.MENU_ACTION_ITEM.

        style (MenuActionItemStyles): The value of MenuActionItemStyles.LINK.

        label (str): Text that appears on the Menu Action Item; max 80 characters.

        url (str): URL for the link-style Menu Action Item; max 512 characters.

        description (str | None): Text that appears below the label; max 100 characters.

        emoji (Emoji | None): Emoji that appears on the Menu Action Item.

        disabled (bool | None): Whether the Menu Action Item is disabled.
    """

    type: ComponentTypes = msgspec.field(default=ComponentTypes.MENU_ACTION_ITEM)
    """The value of ComponentTypes.MENU_ACTION_ITEM."""

    style: MenuActionItemStyles = msgspec.field(default=MenuActionItemStyles.LINK)
    """The value of MenuActionItemStyles.LINK."""

    label: Annotated[
        str, Meta(min_length=1, max_length=MENU_ACTION_ITEM_LABEL_MAX_LENGTH)
    ] = msgspec.field()
    """Text that appears on the Menu Action Item; max 80 characters."""

    url: Annotated[str, Meta(max_length=MENU_ACTION_ITEM_URL_MAX_LENGTH)] = (
        msgspec.field()
    )
    """URL for the link-style Menu Action Item; max 512 characters."""

    description: (
        UnsetType
        | Annotated[
            str, Meta(min_length=1, max_length=MENU_ACTION_ITEM_DESCRIPTION_MAX_LENGTH)
        ]
    ) = msgspec.field(default=UNSET)
    """Text that appears below the label; max 100 characters."""

    emoji: UnsetType | Emoji = msgspec.field(default=UNSET)
    """Emoji that appears on the Menu Action Item."""

    disabled: UnsetType | bool = msgspec.field(default=UNSET)
    """Whether the Menu Action Item is disabled."""

    def set_label(self: Self, label: str) -> "LinkMenuActionItem":
        """
        Set the label of the Link Menu Action Item.

        Arguments:
            label (str): Text that appears on the Menu Action Item; max 80 characters.

        Returns:
            self (LinkMenuActionItem): The modified Link Menu Action Item instance.
        """
        self.label = label

        return self

    def set_url(self: Self, url: str) -> "LinkMenuActionItem":
        """
        Set the URL of the Link Menu Action Item.

        Arguments:
            url (str): URL for the link-style Menu Action Item; max 512 characters.

        Returns:
            self (LinkMenuActionItem): The modified Link Menu Action Item instance.
        """
        self.url = url

        return self

    def set_description(self: Self, description: str) -> "LinkMenuActionItem":
        """
        Set the description of the Link Menu Action Item.

        Arguments:
            description (str): Text that appears below the label; max 100 characters.

        Returns:
            self (LinkMenuActionItem): The modified Link Menu Action Item instance.
        """
        self.description = description

        return self

    def remove_description(self: Self) -> "LinkMenuActionItem":
        """
        Remove the description from the Link Menu Action Item.

        Returns:
            self (LinkMenuActionItem): The modified Link Menu Action Item instance.
        """
        self.description = UNSET

        return self

    def set_emoji(self: Self, emoji: Emoji | str) -> "LinkMenuActionItem":
        """
        Set the emoji of the Link Menu Action Item.

        Arguments:
            emoji (Emoji | str): An Emoji, or the Unicode character of a standard emoji.

        Returns:
            self (LinkMenuActionItem): The modified Link Menu Action Item instance.
        """
        if isinstance(emoji, str):
            emoji = Emoji(name=emoji)

        self.emoji = emoji

        return self

    def remove_emoji(self: Self) -> "LinkMenuActionItem":
        """
        Remove the emoji from the Link Menu Action Item.

        Returns:
            self (LinkMenuActionItem): The modified Link Menu Action Item instance.
        """
        self.emoji = UNSET

        return self

    def set_disabled(self: Self, disabled: bool) -> "LinkMenuActionItem":
        """
        Set whether the Link Menu Action Item is disabled.

        Arguments:
            disabled (bool): True if the Menu Action Item should be disabled.

        Returns:
            self (LinkMenuActionItem): The modified Link Menu Action Item instance.
        """
        self.disabled = disabled

        return self

    def remove_disabled(self: Self) -> "LinkMenuActionItem":
        """
        Remove whether the Link Menu Action Item is disabled.

        Returns:
            self (LinkMenuActionItem): The modified Link Menu Action Item instance.
        """
        self.disabled = UNSET

        return self


class OverflowMenuGroup(Struct, kw_only=True, dict=True):
    """
    Represent a group of Menu Action Items within an Overflow Menu.

    An Overflow Menu Group is not a Component and does not count toward a message's total
    Component limit. Each Menu Action Item within the group does.

    https://docs.discord.com/developers/components/reference#overflow-menu-overflow-menu-group-structure

    Attributes:
        label (str | None): Header text shown above the group; max 80 characters.

        components (list[LinkMenuActionItem]): 1 to 8 Link Menu Action Items.
    """

    label: (
        UnsetType
        | Annotated[
            str, Meta(min_length=1, max_length=OVERFLOW_MENU_GROUP_LABEL_MAX_LENGTH)
        ]
    ) = msgspec.field(default=UNSET)
    """Header text shown above the group; max 80 characters."""

    components: Annotated[
        list[LinkMenuActionItem],
        Meta(min_length=1, max_length=OVERFLOW_MENU_ACTION_ITEM_MAX_COUNT),
    ] = msgspec.field()
    """1 to 8 Link Menu Action Items."""

    def set_label(self: Self, label: str) -> "OverflowMenuGroup":
        """
        Set the label of the Overflow Menu Group.

        Arguments:
            label (str): Header text shown above the group; max 80 characters.

        Returns:
            self (OverflowMenuGroup): The modified Overflow Menu Group instance.
        """
        self.label = label

        return self

    def remove_label(self: Self) -> "OverflowMenuGroup":
        """
        Remove the label from the Overflow Menu Group.

        Returns:
            self (OverflowMenuGroup): The modified Overflow Menu Group instance.
        """
        self.label = UNSET

        return self

    def add_component(
        self: Self, component: LinkMenuActionItem | list[LinkMenuActionItem]
    ) -> "OverflowMenuGroup":
        """
        Add one or more Link Menu Action Items to the Overflow Menu Group.

        Arguments:
            component (LinkMenuActionItem | list[LinkMenuActionItem]): A Link Menu Action
                Item or list of Link Menu Action Items to add to the group.

        Returns:
            self (OverflowMenuGroup): The modified Overflow Menu Group instance.

        Raises:
            ValueError: The addition would exceed the 8 total Menu Action Item limit of
                the group or of an Overflow Menu containing it, or an owning message's
                40 total Component limit.
        """
        components: list[LinkMenuActionItem]

        if isinstance(component, LinkMenuActionItem):
            components = [component]
        else:
            components = list(component)

        previous: list[LinkMenuActionItem] = self.components
        self.components = [*previous, *components]

        try:
            OverflowMenu._validate_item_count([self])

            owners: list[_ComponentOwner] = [
                owner
                for menu in self._active_menus()
                for owner in menu._validate_groups()
            ]
        except ValueError:
            self.components = previous

            raise

        Component._synchronize_component_owners(owners)

        return self

    def remove_component(
        self: Self, component: LinkMenuActionItem | list[LinkMenuActionItem] | int
    ) -> "OverflowMenuGroup":
        """
        Remove one or more Link Menu Action Items from the Overflow Menu Group.

        Arguments:
            component (LinkMenuActionItem | list[LinkMenuActionItem] | int): A Link Menu
                Action Item, list of Link Menu Action Items, or an index to remove.

        Returns:
            self (OverflowMenuGroup): The modified Overflow Menu Group instance.
        """
        components: list[LinkMenuActionItem] = self.components.copy()

        if isinstance(component, LinkMenuActionItem):
            components.remove(component)
        elif isinstance(component, int):
            components.pop(component)
        else:
            components = [entry for entry in components if entry not in component]

        self.components = components

        return self

    def _menu_references(self: Self) -> list[ReferenceType["OverflowMenu"]]:
        """Return the non-serialized Overflow Menu references for this group."""
        references: list[ReferenceType[OverflowMenu]] = cast(
            list[ReferenceType[OverflowMenu]],
            self.__dict__.setdefault(_GROUP_MENUS_KEY, []),
        )

        return references

    def _active_menus(self: Self) -> list["OverflowMenu"]:
        """Return Overflow Menus that still contain this group."""
        references: list[ReferenceType[OverflowMenu]] = self._menu_references()
        active_references: list[ReferenceType[OverflowMenu]] = []
        menus: list[OverflowMenu] = []

        for reference in references:
            menu: OverflowMenu | None = reference()

            if menu is not None and any(group is self for group in menu.groups):
                active_references.append(reference)
                menus.append(menu)

        references[:] = active_references

        return menus


class OverflowMenu(Component, kw_only=True, tag="OverflowMenu"):
    """
    Represent a Discord Component of the Overflow Menu type.

    An Overflow Menu is displayed as a button that opens a menu of up to 8 grouped Menu
    Action Items. Overflow Menus must be placed inside an Action Row or a Section's
    Accessory field.

    https://docs.discord.com/developers/components/reference#overflow-menu

    Attributes:
        type (ComponentTypes): The value of ComponentTypes.OVERFLOW_MENU.

        groups (list[OverflowMenuGroup]): 1 to 8 Overflow Menu Groups; max 8 Menu Action
            Items across all groups.
    """

    type: ComponentTypes = msgspec.field(default=ComponentTypes.OVERFLOW_MENU)
    """The value of ComponentTypes.OVERFLOW_MENU."""

    groups: Annotated[
        list[OverflowMenuGroup],
        Meta(min_length=1, max_length=OVERFLOW_MENU_GROUP_MAX_COUNT),
    ] = msgspec.field()
    """1 to 8 Overflow Menu Groups; max 8 Menu Action Items across all groups."""

    def __post_init__(self: Self) -> None:
        """Register the Overflow Menu with its initial groups."""
        self._register_groups()

    def add_group(
        self: Self, group: OverflowMenuGroup | list[OverflowMenuGroup]
    ) -> "OverflowMenu":
        """
        Add one or more Overflow Menu Groups to the Overflow Menu.

        Arguments:
            group (OverflowMenuGroup | list[OverflowMenuGroup]): An Overflow Menu Group or
                list of Overflow Menu Groups to add to the Overflow Menu.

        Returns:
            self (OverflowMenu): The modified Overflow Menu instance.

        Raises:
            ValueError: The addition would exceed the Overflow Menu's 8 total Menu Action
                Item limit or an owning message's 40 total Component limit.
        """
        groups: list[OverflowMenuGroup]

        if isinstance(group, OverflowMenuGroup):
            groups = [group]
        else:
            groups = list(group)

        self._validate_item_count([*self.groups, *groups])

        components: list[LinkMenuActionItem] = [
            component for entry in groups for component in entry.components
        ]
        owners: list[_ComponentOwner] = self._validate_component_addition(components)
        self.groups = [*self.groups, *groups]

        self._register_groups()
        self._synchronize_component_owners(owners)

        return self

    def remove_group(
        self: Self, group: OverflowMenuGroup | list[OverflowMenuGroup] | int
    ) -> "OverflowMenu":
        """
        Remove one or more Overflow Menu Groups from the Overflow Menu.

        Arguments:
            group (OverflowMenuGroup | list[OverflowMenuGroup] | int): An Overflow Menu
                Group, list of Overflow Menu Groups, or an index to remove.

        Returns:
            self (OverflowMenu): The modified Overflow Menu instance.
        """
        owners: list[_ComponentOwner] = self._active_component_owners()
        groups: list[OverflowMenuGroup] = self.groups.copy()

        if isinstance(group, OverflowMenuGroup):
            groups.remove(group)
        elif isinstance(group, int):
            groups.pop(group)
        else:
            groups = [entry for entry in groups if entry not in group]

        self.groups = groups

        self._synchronize_component_owners(owners)

        return self

    def _register_groups(self: Self) -> None:
        """Register the Overflow Menu with each of its groups."""
        for group in self.groups:
            references: list[ReferenceType[OverflowMenu]] = group._menu_references()
            references[:] = [
                reference for reference in references if reference() is not None
            ]

            if not any(reference() is self for reference in references):
                references.append(ref(self))

    def _validate_groups(self: Self) -> list[_ComponentOwner]:
        """Validate current groups against this menu's and every owning message's limits."""
        self._validate_item_count(self.groups)

        return self._validate_component_addition([])

    @staticmethod
    def _validate_item_count(groups: Iterable[OverflowMenuGroup]) -> None:
        """Validate the total Menu Action Item count across Overflow Menu Groups."""
        item_count: int = sum(len(group.components) for group in groups)

        if item_count > OVERFLOW_MENU_ACTION_ITEM_MAX_COUNT:
            raise ValueError(
                "Overflow Menus cannot contain more than "
                f"{OVERFLOW_MENU_ACTION_ITEM_MAX_COUNT} total Menu Action Items"
            )
