"""Define the Action Row class and its associates."""

from typing import Annotated, Self, TypeAlias

import msgspec
from msgspec import Meta

from clyde.component import Component, ComponentTypes, _ComponentOwner
from clyde.components.button import LinkButton
from clyde.components.overflow_menu import OverflowMenu
from clyde.constants import ACTION_ROW_COMPONENT_MAX_COUNT

ActionRowComponent: TypeAlias = LinkButton | OverflowMenu


class ActionRow(Component, kw_only=True):
    """
    Represent a Discord Component of the Action Row type.

    An Action Row is a top-level layout component used in messages and modals.
    Action Rows can contain up to 5 contextually grouped Link Buttons or Overflow Menus.

    https://discord.com/developers/docs/components/reference#action-row

    Attributes:
        type (ComponentTypes): The value of ComponentTypes.ACTION_ROW.

        components (list[ActionRowComponent]): Up to 5 interactive Link Button and
            Overflow Menu Components combined.
    """

    type: ComponentTypes = msgspec.field(default=ComponentTypes.ACTION_ROW)
    """The value of ComponentTypes.ACTION_ROW."""

    components: Annotated[
        list[ActionRowComponent],
        Meta(min_length=1, max_length=ACTION_ROW_COMPONENT_MAX_COUNT),
    ] = msgspec.field()
    """Up to 5 interactive Link Button and Overflow Menu Components combined."""

    def add_component(
        self: Self, component: ActionRowComponent | list[ActionRowComponent]
    ) -> "ActionRow":
        """
        Add one or more Link Button or Overflow Menu Components to the Action Row.

        Arguments:
            component (ActionRowComponent | list[ActionRowComponent]): A Component or list
                of Components to add to the Action Row. Components must be of type
                Link Button or Overflow Menu.

        Returns:
            self (ActionRow): The modified Action Row instance.

        Raises:
            ValueError: The addition would exceed an owning message's 40 total
                Component limit.
        """
        components: list[ActionRowComponent]

        if isinstance(component, ActionRowComponent):
            components = [component]
        else:
            components = list(component)

        owners: list[_ComponentOwner] = self._validate_component_addition(components)
        self.components = [*self.components, *components]

        self._synchronize_component_owners(owners)

        return self

    def remove_component(
        self: Self, component: ActionRowComponent | list[ActionRowComponent] | int
    ) -> "ActionRow":
        """
        Remove one or more Link Button or Overflow Menu Components from the Action Row.

        Arguments:
            component (ActionRowComponent | list[ActionRowComponent] | int): A Component,
                list of Components, or an index to remove from the Action Row.

        Returns:
            self (ActionRow): The modified Action Row instance.
        """
        owners: list[_ComponentOwner] = self._active_component_owners()
        components: list[ActionRowComponent] = self.components.copy()

        if isinstance(component, ActionRowComponent):
            components.remove(component)
        elif isinstance(component, int):
            components.pop(component)
        else:
            components = [entry for entry in components if entry not in component]

        self.components = components

        self._synchronize_component_owners(owners)

        return self
