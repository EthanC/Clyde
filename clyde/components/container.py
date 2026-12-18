"""Define the Container class and its associates."""

from typing import Annotated, Self, TypeAlias

import msgspec
from msgspec import UNSET, Meta, UnsetType

from clyde.component import Component, ComponentTypes, _ComponentOwner
from clyde.components.action_row import ActionRow
from clyde.components.collapsible import Collapsible
from clyde.components.file import File
from clyde.components.media_gallery import MediaGallery
from clyde.components.section import Section
from clyde.components.seperator import Seperator
from clyde.components.text_display import TextDisplay
from clyde.constants import CONTAINER_ACCENT_COLOR_MAX_VALUE

ContainerComponent: TypeAlias = (
    ActionRow | TextDisplay | Section | MediaGallery | Seperator | File | Collapsible
)


class Container(Component, kw_only=True, tag="Container"):
    """
    Represent a Discord Component of the Container type.

    A Container is a top-level layout Component. Containers are visually distinct from
    surrounding Components and have an optional customizable color bar.

    https://discord.com/developers/docs/components/reference#container

    Attributes:
        type (ComponentTypes): The value of ComponentTypes.CONTAINER.

        components (list[ContainerComponent]): Components of the type Action Row,
            Text Display, Section, Media Gallery, Separator, File, or Collapsible.

        accent_color (str | int | None): Color for the accent on the Container, from
            0x000000 to 0xFFFFFF.

        spoiler (bool | None): Whether the Container should be a spoiler (blurred).
    """

    type: ComponentTypes = msgspec.field(default=ComponentTypes.CONTAINER)
    """The value of ComponentTypes.CONTAINER."""

    components: Annotated[list[ContainerComponent], Meta(min_length=1)] = (
        msgspec.field()
    )
    """Components of the type Action Row, Text Display, Section, Media Gallery, Separator, File, or Collapsible."""

    accent_color: (
        UnsetType
        | str
        | Annotated[int, Meta(ge=0, le=CONTAINER_ACCENT_COLOR_MAX_VALUE)]
    ) = msgspec.field(default=UNSET)
    """Color for the accent on the Container, from 0x000000 to 0xFFFFFF."""

    spoiler: UnsetType | bool = msgspec.field(default=UNSET)
    """Whether the Container should be a spoiler (blurred)."""

    def add_component(
        self: Self, component: ContainerComponent | list[ContainerComponent]
    ) -> "Container":
        """
        Add one or more Components to the Container.

        Arguments:
            component (ContainerComponent | list[ContainerComponent]): A Component or list
                of Components to add to the Container. Components must be of the type
                Action Row, Text Display, Section, Media Gallery, Separator, File, or
                Collapsible.

        Returns:
            self (Container): The modified Container instance.

        Raises:
            ValueError: The addition would exceed an owning message's 40 total
                Component limit.
        """
        components: list[ContainerComponent]

        if isinstance(component, ContainerComponent):
            components = [component]
        else:
            components = list(component)

        owners: list[_ComponentOwner] = self._validate_component_addition(components)
        self.components = [*self.components, *components]

        self._synchronize_component_owners(owners)

        return self

    def remove_component(
        self: Self, component: ContainerComponent | list[ContainerComponent] | int
    ) -> "Container":
        """
        Remove a Component from the Section instance.

        Arguments:
            component (ContainerComponent | list[ContainerComponent] | int | None): A Component,
                list of Components, or an index to remove.

        Returns:
            self (Container): The modified Container instance.
        """
        owners: list[_ComponentOwner] = self._active_component_owners()
        components: list[ContainerComponent] = self.components.copy()

        if isinstance(component, ContainerComponent):
            components.remove(component)
        elif isinstance(component, int):
            components.pop(component)
        else:
            components = [entry for entry in components if entry not in component]

        self.components = components

        self._synchronize_component_owners(owners)

        return self

    def set_accent_color(self: Self, accent_color: str | int) -> "Container":
        """
        Set the color for the accent on the Container.

        Arguments:
            accent_color (str | int): A color, represented as a hexadecimal string
                or an integer, for the accent on the Container.

        Returns:
            self (Container): The modified Container instance.
        """
        self.accent_color = accent_color

        return self

    def remove_accent_color(self: Self) -> "Container":
        """
        Remove the color for the accent from the Container.\

        Returns:
            self (Container): The modified Container instance.
        """
        self.accent_color = UNSET

        return self

    def set_spoiler(self: Self, spoiler: bool) -> "Container":
        """
        Set whether the Container should be a spoiler (blurred).

        Arguments:
            spoiler (bool): True if the Container should be a spoiler (blurred).

        Returns:
            self (Container): The modified Container instance.
        """
        self.spoiler = spoiler

        return self

    def remove_spoiler(self: Self) -> "Container":
        """
        Remove whether the Container should be a spoiler (blurred).

        Returns:
            self (Container): The modified Container instance.
        """
        self.spoiler = UNSET

        return self
