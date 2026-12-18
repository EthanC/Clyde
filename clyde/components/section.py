"""Define the Section class and its associates."""

from typing import Annotated, Self

import msgspec
from msgspec import Meta

from clyde.component import Component, ComponentTypes, _ComponentOwner
from clyde.components.button import LinkButton
from clyde.components.overflow_menu import OverflowMenu
from clyde.components.text_display import TextDisplay
from clyde.components.thumbnail import Thumbnail
from clyde.constants import SECTION_COMPONENT_MAX_COUNT


class Section(Component, kw_only=True, tag="Section"):
    """
    Represent a Discord Component of the Section type.

    A Section is a top-level layout Component that allows you to join text contextually
    with an Accessory.

    https://discord.com/developers/docs/components/reference#section

    Attributes:
        type (ComponentTypes): The value of ComponentTypes.SECTION.

        components (list[TextDisplay]): 1-3 Text Display Components.

        accessory (Thumbnail | LinkButton | OverflowMenu): A Thumbnail, Link Button, or
            Overflow Menu Component.
    """

    type: ComponentTypes = msgspec.field(default=ComponentTypes.SECTION)
    """The value of ComponentTypes.SECTION."""

    components: Annotated[
        list[TextDisplay], Meta(min_length=1, max_length=SECTION_COMPONENT_MAX_COUNT)
    ] = msgspec.field()
    """1-3 Text Display Components."""

    accessory: Thumbnail | LinkButton | OverflowMenu = msgspec.field()
    """A Thumbnail, Link Button, or Overflow Menu Component."""

    def add_component(
        self: Self, component: TextDisplay | list[TextDisplay]
    ) -> "Section":
        """
        Add one or more Text Display Components to the Section instance.

        Arguments:
            component (TextDisplay | list[TextDisplay]): A Text Display or list of
                Text Displays to add to the Section.

        Returns:
            self (Section): The modified Section instance.

        Raises:
            ValueError: The addition would exceed an owning message's 40 total
                Component limit.
        """
        components: list[TextDisplay]

        if isinstance(component, TextDisplay):
            components = [component]
        else:
            components = list(component)

        owners: list[_ComponentOwner] = self._validate_component_addition(components)
        self.components = [*self.components, *components]

        self._synchronize_component_owners(owners)

        return self

    def remove_component(
        self: Self, component: TextDisplay | list[TextDisplay] | int
    ) -> "Section":
        """
        Remove a Component from the Section instance.

        Arguments:
            component (TextDisplay | list[TextDisplay] | int): A Component, list of
                Components, or an index to remove.

        Returns:
            self (Section): The modified Section instance.
        """
        owners: list[_ComponentOwner] = self._active_component_owners()
        components: list[TextDisplay] = self.components.copy()

        if isinstance(component, TextDisplay):
            components.remove(component)
        elif isinstance(component, int):
            components.pop(component)
        else:
            components = [entry for entry in components if entry not in component]

        self.components = components

        self._synchronize_component_owners(owners)

        return self

    def set_accessory(
        self: Self, accessory: Thumbnail | LinkButton | OverflowMenu
    ) -> "Section":
        """
        Set the Accessory Component on the Section instance.

        Arguments:
            accessory (Thumbnail | LinkButton | OverflowMenu): A Thumbnail, Link Button,
                or Overflow Menu Component to set on the Section.

        Returns:
            self (Section): The modified Section instance.

        Raises:
            ValueError: The replacement would exceed an owning message's 40 total
                Component limit.
        """
        owners: list[_ComponentOwner] = self._validate_component_addition(
            [accessory], removed=[self.accessory]
        )
        self.accessory = accessory

        self._synchronize_component_owners(owners)

        return self
