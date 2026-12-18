"""Define the Collapsible class and its associates."""

from typing import Annotated, Final, Self, TypeAlias, cast
from weakref import ReferenceType, ref

import msgspec
from msgspec import UNSET, Meta, Struct, UnsetType

from clyde.component import Component, ComponentTypes, _ComponentOwner
from clyde.components.action_row import ActionRow
from clyde.components.file import File
from clyde.components.media_gallery import MediaGallery
from clyde.components.section import Section
from clyde.components.seperator import Seperator
from clyde.components.text_display import TextDisplay
from clyde.constants import (
    COLLAPSIBLE_ITEM_DESCRIPTION_MAX_LENGTH,
    COLLAPSIBLE_ITEM_LABEL_MAX_LENGTH,
    COLLAPSIBLE_ITEM_MAX_COUNT,
)

_ITEM_COLLAPSIBLES_KEY: Final[str] = "_clyde_collapsibles"

CollapsibleItemComponent: TypeAlias = (
    ActionRow | Section | TextDisplay | MediaGallery | File | Seperator
)


class CollapsibleItem(Struct, kw_only=True, dict=True):
    """
    Represent an item within a Collapsible that users can expand or collapse.

    A Collapsible Item is not a Component and does not count toward a message's total
    Component limit. Each Component within the item does.

    https://docs.discord.com/developers/components/reference#collapsible-collapsible-item-structure

    Attributes:
        label (str): Text shown for the item; max 100 characters.

        description (str | None): Text shown below the label; max 100 characters.

        expanded (bool | None): Whether the item is expanded when the message is first
            displayed.

        components (list[CollapsibleItemComponent]): Components of the type Action Row,
            Section, Text Display, Media Gallery, File, or Separator.
    """

    label: Annotated[
        str, Meta(min_length=1, max_length=COLLAPSIBLE_ITEM_LABEL_MAX_LENGTH)
    ] = msgspec.field()
    """Text shown for the item; max 100 characters."""

    description: (
        UnsetType
        | Annotated[
            str, Meta(min_length=1, max_length=COLLAPSIBLE_ITEM_DESCRIPTION_MAX_LENGTH)
        ]
    ) = msgspec.field(default=UNSET)
    """Text shown below the label; max 100 characters."""

    expanded: UnsetType | bool = msgspec.field(default=UNSET)
    """Whether the item is expanded when the message is first displayed."""

    components: Annotated[list[CollapsibleItemComponent], Meta(min_length=1)] = (
        msgspec.field()
    )
    """Components of the type Action Row, Section, Text Display, Media Gallery, File, or Separator."""

    def set_label(self: Self, label: str) -> "CollapsibleItem":
        """
        Set the label of the Collapsible Item.

        Arguments:
            label (str): Text shown for the item; max 100 characters.

        Returns:
            self (CollapsibleItem): The modified Collapsible Item instance.
        """
        self.label = label

        return self

    def set_description(self: Self, description: str) -> "CollapsibleItem":
        """
        Set the description of the Collapsible Item.

        Arguments:
            description (str): Text shown below the label; max 100 characters.

        Returns:
            self (CollapsibleItem): The modified Collapsible Item instance.
        """
        self.description = description

        return self

    def remove_description(self: Self) -> "CollapsibleItem":
        """
        Remove the description from the Collapsible Item.

        Returns:
            self (CollapsibleItem): The modified Collapsible Item instance.
        """
        self.description = UNSET

        return self

    def set_expanded(self: Self, expanded: bool) -> "CollapsibleItem":
        """
        Set whether the Collapsible Item is expanded when the message is first displayed.

        Arguments:
            expanded (bool): True if the Collapsible Item should be initially expanded.

        Returns:
            self (CollapsibleItem): The modified Collapsible Item instance.
        """
        self.expanded = expanded

        return self

    def remove_expanded(self: Self) -> "CollapsibleItem":
        """
        Remove whether the Collapsible Item is expanded when the message is first displayed.

        Returns:
            self (CollapsibleItem): The modified Collapsible Item instance.
        """
        self.expanded = UNSET

        return self

    def add_component(
        self: Self, component: CollapsibleItemComponent | list[CollapsibleItemComponent]
    ) -> "CollapsibleItem":
        """
        Add one or more Components to the Collapsible Item.

        Arguments:
            component (CollapsibleItemComponent | list[CollapsibleItemComponent]): A
                Component or list of Components to add to the item. Components must be
                of the type Action Row, Section, Text Display, Media Gallery, File, or
                Separator.

        Returns:
            self (CollapsibleItem): The modified Collapsible Item instance.

        Raises:
            ValueError: The addition would exceed an owning message's 40 total
                Component limit.
        """
        components: list[CollapsibleItemComponent]

        if isinstance(component, CollapsibleItemComponent):
            components = [component]
        else:
            components = list(component)

        previous: list[CollapsibleItemComponent] = self.components
        self.components = [*previous, *components]

        try:
            owners: list[_ComponentOwner] = [
                owner
                for collapsible in self._active_collapsibles()
                for owner in collapsible._validate_component_addition([])
            ]
        except ValueError:
            self.components = previous

            raise

        Component._synchronize_component_owners(owners)

        return self

    def remove_component(
        self: Self,
        component: CollapsibleItemComponent | list[CollapsibleItemComponent] | int,
    ) -> "CollapsibleItem":
        """
        Remove one or more Components from the Collapsible Item.

        Arguments:
            component (CollapsibleItemComponent | list[CollapsibleItemComponent] | int): A
                Component, list of Components, or an index to remove.

        Returns:
            self (CollapsibleItem): The modified Collapsible Item instance.
        """
        owners: list[_ComponentOwner] = [
            owner
            for collapsible in self._active_collapsibles()
            for owner in collapsible._active_component_owners()
        ]
        components: list[CollapsibleItemComponent] = self.components.copy()

        if isinstance(component, CollapsibleItemComponent):
            components.remove(component)
        elif isinstance(component, int):
            components.pop(component)
        else:
            components = [entry for entry in components if entry not in component]

        self.components = components

        Component._synchronize_component_owners(owners)

        return self

    def _collapsible_references(self: Self) -> list[ReferenceType["Collapsible"]]:
        """Return the non-serialized Collapsible references for this item."""
        references: list[ReferenceType[Collapsible]] = cast(
            list[ReferenceType[Collapsible]],
            self.__dict__.setdefault(_ITEM_COLLAPSIBLES_KEY, []),
        )

        return references

    def _active_collapsibles(self: Self) -> list["Collapsible"]:
        """Return Collapsibles that still contain this item."""
        references: list[ReferenceType[Collapsible]] = self._collapsible_references()
        active_references: list[ReferenceType[Collapsible]] = []
        collapsibles: list[Collapsible] = []

        for reference in references:
            collapsible: Collapsible | None = reference()

            if collapsible is not None and any(
                item is self for item in collapsible.items
            ):
                active_references.append(reference)
                collapsibles.append(collapsible)

        references[:] = active_references

        return collapsibles


class Collapsible(Component, kw_only=True, tag="Collapsible"):
    """
    Represent a Discord Component of the Collapsible type.

    A Collapsible is a top-level layout Component that groups Components into 1 to 10
    items that users can expand to show or collapse to hide. Collapsibles can be placed
    inside a Container, but not inside another Collapsible.

    https://docs.discord.com/developers/components/reference#collapsible

    Attributes:
        type (ComponentTypes): The value of ComponentTypes.COLLAPSIBLE.

        items (list[CollapsibleItem]): 1 to 10 Collapsible Items.
    """

    type: ComponentTypes = msgspec.field(default=ComponentTypes.COLLAPSIBLE)
    """The value of ComponentTypes.COLLAPSIBLE."""

    items: Annotated[
        list[CollapsibleItem], Meta(min_length=1, max_length=COLLAPSIBLE_ITEM_MAX_COUNT)
    ] = msgspec.field()
    """1 to 10 Collapsible Items."""

    def __post_init__(self: Self) -> None:
        """Register the Collapsible with its initial items."""
        self._register_items()

    def add_item(
        self: Self, item: CollapsibleItem | list[CollapsibleItem]
    ) -> "Collapsible":
        """
        Add one or more Collapsible Items to the Collapsible.

        Arguments:
            item (CollapsibleItem | list[CollapsibleItem]): A Collapsible Item or list of
                Collapsible Items to add to the Collapsible.

        Returns:
            self (Collapsible): The modified Collapsible instance.

        Raises:
            ValueError: The addition would exceed an owning message's 40 total
                Component limit.
        """
        items: list[CollapsibleItem]

        if isinstance(item, CollapsibleItem):
            items = [item]
        else:
            items = list(item)

        components: list[CollapsibleItemComponent] = [
            component for entry in items for component in entry.components
        ]
        owners: list[_ComponentOwner] = self._validate_component_addition(components)
        self.items = [*self.items, *items]

        self._register_items()
        self._synchronize_component_owners(owners)

        return self

    def remove_item(
        self: Self, item: CollapsibleItem | list[CollapsibleItem] | int
    ) -> "Collapsible":
        """
        Remove one or more Collapsible Items from the Collapsible.

        Arguments:
            item (CollapsibleItem | list[CollapsibleItem] | int): A Collapsible Item, list
                of Collapsible Items, or an index to remove.

        Returns:
            self (Collapsible): The modified Collapsible instance.
        """
        owners: list[_ComponentOwner] = self._active_component_owners()
        items: list[CollapsibleItem] = self.items.copy()

        if isinstance(item, CollapsibleItem):
            items.remove(item)
        elif isinstance(item, int):
            items.pop(item)
        else:
            items = [entry for entry in items if entry not in item]

        self.items = items

        self._synchronize_component_owners(owners)

        return self

    def _register_items(self: Self) -> None:
        """Register the Collapsible with each of its items."""
        for item in self.items:
            references: list[ReferenceType[Collapsible]] = (
                item._collapsible_references()
            )
            references[:] = [
                reference for reference in references if reference() is not None
            ]

            if not any(reference() is self for reference in references):
                references.append(ref(self))
