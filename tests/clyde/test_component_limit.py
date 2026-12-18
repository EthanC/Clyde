"""Validate message-wide Component limits without making network requests."""

from copy import copy
from gc import collect
from typing import Final, Iterator, cast
from weakref import ReferenceType, ref

import msgspec
import pytest
from msgspec import UNSET, UnsetType

from clyde import TopLevelComponent, Webhook
from clyde.components import (
    ActionRow,
    Collapsible,
    CollapsibleItem,
    Container,
    LinkButton,
    LinkMenuActionItem,
    MediaGallery,
    MediaGalleryItem,
    OverflowMenu,
    OverflowMenuGroup,
    Section,
    TextDisplay,
    UnfurledMediaItem,
)
from clyde.components.collapsible import CollapsibleItemComponent
from clyde.components.container import ContainerComponent
from clyde.webhook import MessageFlags

WEBHOOK_URL: Final[str] = "https://discord.com/api/webhooks/1/token"


def text_components(count: int, prefix: str = "Component") -> list[TextDisplay]:
    """Create distinct Text Display Components for limit tests."""
    return [TextDisplay(content=f"{prefix} {index}") for index in range(count)]


def link_button(label: str = "Link") -> LinkButton:
    """Create a Link Button Component for limit tests."""
    return LinkButton(label=label, url="https://discord.com")


def menu_group(count: int, prefix: str = "Item") -> OverflowMenuGroup:
    """Create an Overflow Menu Group of distinct Link Menu Action Items for limit tests."""
    return OverflowMenuGroup(
        components=[
            LinkMenuActionItem(label=f"{prefix} {index}", url="https://discord.com")
            for index in range(count)
        ]
    )


def collapsible_item(count: int, prefix: str = "Collapsed") -> CollapsibleItem:
    """Create a Collapsible Item of distinct Text Display Components for limit tests."""
    return CollapsibleItem(
        label=prefix,
        components=cast(list[CollapsibleItemComponent], text_components(count, prefix)),
    )


def test_top_level_addition_validates_recursive_limit_atomically() -> None:
    """Accept 40 total Components and reject an atomic addition of Component 41."""
    container: Container = Container(
        components=cast(list[ContainerComponent], text_components(39))
    )
    webhook: Webhook = Webhook(url=WEBHOOK_URL)

    assert webhook.add_component(container) is webhook
    assert webhook.get_flag(MessageFlags.IS_COMPONENTS_V2)
    flags: UnsetType | None | int = webhook.flags

    with pytest.raises(ValueError, match="40 total Components"):
        webhook.add_component(TextDisplay(content="Too many"))

    assert webhook.components == [container]
    assert webhook.flags == flags

    rejected: Webhook = Webhook(url=WEBHOOK_URL)
    additions: Iterator[TextDisplay] = (
        TextDisplay(content=f"Generated {index}") for index in range(41)
    )

    with pytest.raises(ValueError, match="40 total Components"):
        rejected.add_component(additions)

    assert rejected.components is UNSET
    assert rejected.flags is UNSET


def test_component_count_includes_accessories_but_not_gallery_items() -> None:
    """Count Section accessories while treating a Media Gallery as one Component."""
    section: Section = Section(
        components=[TextDisplay(content="Section")], accessory=link_button()
    )
    section_webhook: Webhook = Webhook(url=WEBHOOK_URL)
    section_webhook.add_component([*text_components(37), section])
    section.set_accessory(link_button("Replacement"))

    with pytest.raises(ValueError, match="40 total Components"):
        section_webhook.add_component(TextDisplay(content="Too many"))

    gallery: MediaGallery = MediaGallery(
        items=[
            MediaGalleryItem(
                media=UnfurledMediaItem(url=f"https://example.com/{index}")
            )
            for index in range(10)
        ]
    )
    gallery_webhook: Webhook = Webhook(url=WEBHOOK_URL)

    assert (
        gallery_webhook.add_component([*text_components(39), gallery])
        is gallery_webhook
    )

    with pytest.raises(ValueError, match="40 total Components"):
        gallery_webhook.add_component(TextDisplay(content="Too many"))


def test_component_count_includes_menu_action_items_but_not_groups() -> None:
    """Count an Overflow Menu and each Menu Action Item while ignoring its groups."""
    overflow_menu: OverflowMenu = OverflowMenu(
        groups=[menu_group(3, "First"), menu_group(2, "Second")]
    )
    action_row: ActionRow = ActionRow(components=[link_button(), overflow_menu])
    webhook: Webhook = Webhook(url=WEBHOOK_URL)

    assert webhook.add_component([action_row, *text_components(32)]) is webhook

    with pytest.raises(ValueError, match="40 total Components"):
        webhook.add_component(TextDisplay(content="Too many"))

    with pytest.raises(ValueError, match="40 total Components"):
        overflow_menu.add_group(menu_group(1, "Rejected"))

    assert len(overflow_menu.groups) == 2
    assert overflow_menu.remove_group(1) is overflow_menu
    assert (
        overflow_menu.add_group([menu_group(1, "Third"), menu_group(1, "Fourth")])
        is overflow_menu
    )

    with pytest.raises(ValueError, match="40 total Components"):
        overflow_menu.add_group(menu_group(1, "Rejected"))

    assert len(overflow_menu.groups) == 3


def test_component_count_includes_collapsible_children_but_not_items() -> None:
    """Count a Collapsible and every nested Component while ignoring its items."""
    section_item: CollapsibleItem = CollapsibleItem(
        label="First",
        components=[
            Section(
                components=[TextDisplay(content="Section")], accessory=link_button()
            )
        ],
    )
    collapsible: Collapsible = Collapsible(
        items=[section_item, collapsible_item(2, "Second")]
    )
    container: Container = Container(components=[collapsible])
    webhook: Webhook = Webhook(url=WEBHOOK_URL)

    assert webhook.add_component([container, *text_components(33)]) is webhook

    with pytest.raises(ValueError, match="40 total Components"):
        webhook.add_component(TextDisplay(content="Too many"))

    with pytest.raises(ValueError, match="40 total Components"):
        collapsible.add_item(collapsible_item(1, "Rejected"))

    assert len(collapsible.items) == 2
    assert collapsible.remove_item(1) is collapsible
    assert (
        collapsible.add_item(
            [collapsible_item(1, "Third"), collapsible_item(1, "Fourth")]
        )
        is collapsible
    )

    with pytest.raises(ValueError, match="40 total Components"):
        collapsible.add_item(collapsible_item(1, "Rejected"))

    assert len(collapsible.items) == 3
    assert collapsible.remove_item(section_item) is collapsible
    assert webhook.add_component(text_components(3, "Reclaimed")) is webhook

    with pytest.raises(ValueError, match="40 total Components"):
        webhook.add_component(TextDisplay(content="Too many"))


def test_collapsible_item_addition_validates_limits_atomically() -> None:
    """Reject item additions against every message containing the item's Collapsibles."""
    standalone: CollapsibleItem = collapsible_item(1, "Standalone")

    assert standalone.add_component(TextDisplay(content="Detached")) is standalone
    assert standalone.__dict__["_clyde_collapsibles"] == []

    item: CollapsibleItem = collapsible_item(1)
    webhook: Webhook = Webhook(url=WEBHOOK_URL)
    webhook.add_component([Collapsible(items=[item]), *text_components(37)])
    addition: TextDisplay = TextDisplay(content="Fortieth")

    assert item.add_component(addition) is item
    assert len(addition.__dict__["_clyde_webhook_owners"]) == 1

    with pytest.raises(ValueError, match="40 total Components"):
        item.add_component(TextDisplay(content="Rejected"))

    assert len(item.components) == 2
    assert "_clyde_collapsibles" not in msgspec.to_builtins(item)
    assert item.remove_component(addition) is item
    assert addition.__dict__["_clyde_webhook_owners"] == []
    assert webhook.add_component(TextDisplay(content="Reclaimed")) is webhook

    with pytest.raises(ValueError, match="40 total Components"):
        item.add_component(TextDisplay(content="Rejected"))

    shared: CollapsibleItem = collapsible_item(1, "Shared")
    roomy: Collapsible = Collapsible(items=[shared])
    full: Collapsible = Collapsible(items=[shared])
    roomy_webhook: Webhook = Webhook(url=WEBHOOK_URL).add_component(roomy)
    full_webhook: Webhook = Webhook(url=WEBHOOK_URL).add_component(
        [full, *text_components(38, "Full")]
    )

    with pytest.raises(ValueError, match="40 total Components"):
        shared.add_component(TextDisplay(content="Rejected"))

    assert roomy.items[0] is full.items[0]
    assert len(shared.components) == 1
    assert full.remove_item(shared) is full
    assert shared.add_component(TextDisplay(content="Allowed")) is shared
    assert len(shared.__dict__["_clyde_collapsibles"]) == 1
    assert roomy_webhook.components == [roomy]
    assert full_webhook.add_component(TextDisplay(content="Reclaimed")) is full_webhook

    repeated_item: CollapsibleItem = collapsible_item(1, "Repeated")
    repeated: Collapsible = Collapsible(items=[repeated_item])
    repeated_webhook: Webhook = Webhook(url=WEBHOOK_URL).add_component(
        [repeated, repeated, *text_components(35)]
    )

    with pytest.raises(ValueError, match="40 total Components"):
        repeated_item.add_component(TextDisplay(content="Adds two occurrences"))

    assert len(repeated_item.components) == 1
    assert repeated_webhook.remove_component(repeated) is repeated_webhook
    assert repeated_item.add_component(TextDisplay(content="Adds one occurrence"))

    orphan: CollapsibleItem = collapsible_item(1, "Orphan")
    expired: Collapsible = Collapsible(items=[orphan])
    expired_reference: ReferenceType[Collapsible] = ref(expired)
    del expired
    collect()

    assert expired_reference() is None
    assert orphan.add_component(TextDisplay(content="Allowed")) is orphan
    assert orphan.__dict__["_clyde_collapsibles"] == []


def test_overflow_menu_limits_total_menu_action_items() -> None:
    """Reject more than 8 Menu Action Items across the groups of an Overflow Menu."""
    overflow_menu: OverflowMenu = OverflowMenu(
        groups=[menu_group(5, "First"), menu_group(3, "Second")]
    )

    with pytest.raises(ValueError, match="8 total Menu Action Items"):
        overflow_menu.add_group(menu_group(1, "Rejected"))

    assert len(overflow_menu.groups) == 2
    assert overflow_menu.remove_group(1) is overflow_menu
    assert overflow_menu.add_group(menu_group(3, "Replacement")) is overflow_menu

    oversized: OverflowMenu = OverflowMenu(
        groups=[menu_group(5, "First"), menu_group(4, "Second")]
    )
    webhook: Webhook = Webhook(url=WEBHOOK_URL)
    webhook.add_component(ActionRow(components=[link_button(), oversized]))

    with pytest.raises(ValueError, match="8 total Menu Action Items"):
        webhook._validate()

    group: OverflowMenuGroup = menu_group(8)
    accessory: Webhook = Webhook(url=WEBHOOK_URL)
    accessory.add_component(
        Section(
            components=[TextDisplay(content="Section")],
            accessory=OverflowMenu(groups=[group]),
        )
    )
    accessory._validate()
    group.components = [*group.components, *menu_group(1, "Direct").components]

    with pytest.raises(ValueError, match="8 total Menu Action Items"):
        accessory._validate()

    legacy: Webhook = Webhook(
        url=WEBHOOK_URL, components=[ActionRow(components=[oversized])]
    )

    with pytest.raises(ValueError, match="8 total Menu Action Items"):
        legacy._validate()


def test_overflow_menu_group_addition_validates_limits_atomically() -> None:
    """Reject group additions against the group, its Overflow Menus, and their messages."""
    standalone: OverflowMenuGroup = menu_group(8)

    with pytest.raises(ValueError, match="8 total Menu Action Items"):
        standalone.add_component(menu_group(1, "Rejected").components)

    assert len(standalone.components) == 8

    first: OverflowMenuGroup = menu_group(5, "First")
    second: OverflowMenuGroup = menu_group(2, "Second")
    overflow_menu: OverflowMenu = OverflowMenu(groups=[first])
    overflow_menu.add_group(second)

    assert second.add_component(menu_group(1, "Eighth").components[0]) is second

    with pytest.raises(ValueError, match="8 total Menu Action Items"):
        second.add_component(menu_group(1, "Ninth").components)

    assert len(second.components) == 3
    assert overflow_menu.remove_group(second) is overflow_menu
    assert second.add_component(menu_group(5, "Detached").components) is second
    assert second.__dict__["_clyde_overflow_menus"] == []

    shared: OverflowMenuGroup = menu_group(1, "Shared")
    roomy: OverflowMenu = OverflowMenu(groups=[shared])
    full: OverflowMenu = OverflowMenu(groups=[shared, menu_group(7, "Full")])

    with pytest.raises(ValueError, match="8 total Menu Action Items"):
        shared.add_component(menu_group(1, "Rejected").components)

    assert roomy.groups[0] is full.groups[0]
    assert len(shared.components) == 1

    orphan: OverflowMenuGroup = menu_group(1, "Orphan")
    expired: OverflowMenu = OverflowMenu(groups=[orphan, menu_group(7, "Sibling")])
    expired_reference: ReferenceType[OverflowMenu] = ref(expired)
    del expired
    collect()

    assert expired_reference() is None
    assert orphan.add_component(menu_group(1, "Allowed").components) is orphan
    assert orphan.__dict__["_clyde_overflow_menus"] == []

    group: OverflowMenuGroup = menu_group(1)
    webhook: Webhook = Webhook(url=WEBHOOK_URL)
    webhook.add_component(
        [ActionRow(components=[OverflowMenu(groups=[group])]), *text_components(36)]
    )
    addition: LinkMenuActionItem = menu_group(1, "Fortieth").components[0]

    assert group.add_component(addition) is group
    assert len(addition.__dict__["_clyde_webhook_owners"]) == 1

    with pytest.raises(ValueError, match="40 total Components"):
        group.add_component(menu_group(1, "Rejected").components)

    assert len(group.components) == 2
    assert "_clyde_overflow_menus" not in msgspec.to_builtins(group)


def test_accessory_replacement_validates_net_component_change() -> None:
    """Validate a Section accessory swap by its net effect on the message total."""
    section: Section = Section(
        components=[TextDisplay(content="Section")], accessory=link_button()
    )
    webhook: Webhook = Webhook(url=WEBHOOK_URL)
    webhook.add_component([section, *text_components(35)])
    small_menu: OverflowMenu = OverflowMenu(groups=[menu_group(2)])

    assert section.set_accessory(small_menu) is section

    with pytest.raises(ValueError, match="40 total Components"):
        section.set_accessory(OverflowMenu(groups=[menu_group(3)]))

    assert section.accessory is small_menu
    assert section.set_accessory(OverflowMenu(groups=[menu_group(2, "Swap")]))
    assert section.set_accessory(link_button("Replacement")) is section
    assert webhook.add_component(text_components(2, "Reclaimed")) is webhook

    with pytest.raises(ValueError, match="40 total Components"):
        webhook.add_component(TextDisplay(content="Too many"))


@pytest.mark.parametrize(
    ("parent", "addition", "filler_count"),
    [
        (ActionRow(components=[link_button()]), link_button("Second"), 38),
        (
            Container(components=[TextDisplay(content="Container")]),
            TextDisplay(content="Second"),
            38,
        ),
        (
            Section(
                components=[TextDisplay(content="Section")], accessory=link_button()
            ),
            TextDisplay(content="Second"),
            37,
        ),
    ],
    ids=("action-row", "container", "section"),
)
def test_attached_nested_addition_is_atomic(
    parent: ActionRow | Container | Section,
    addition: LinkButton | TextDisplay,
    filler_count: int,
) -> None:
    """Reject nested additions against the owning message's complete tree."""
    webhook: Webhook = Webhook(url=WEBHOOK_URL)
    webhook.add_component([parent, *text_components(filler_count)])
    component_count: int = len(parent.components)

    with pytest.raises(ValueError, match="40 total Components"):
        if isinstance(parent, ActionRow):
            assert isinstance(addition, LinkButton)
            parent.add_component(addition)
        elif isinstance(parent, Container):
            assert isinstance(addition, TextDisplay)
            parent.add_component(addition)
        else:
            assert isinstance(addition, TextDisplay)
            parent.add_component(addition)

    assert len(parent.components) == component_count


def test_removals_reclaim_component_capacity() -> None:
    """Recompute available capacity after nested, bulk, and complete removals."""
    container: Container = Container(
        components=cast(list[ContainerComponent], text_components(38, "Nested"))
    )
    sibling: TextDisplay = TextDisplay(content="Sibling")
    webhook: Webhook = Webhook(url=WEBHOOK_URL)
    webhook.add_component([container, sibling])

    removed_children: list[ContainerComponent] = container.components[:2]
    container.remove_component(removed_children)
    container.add_component(
        cast(list[ContainerComponent], text_components(2, "Replacement"))
    )

    with pytest.raises(ValueError, match="40 total Components"):
        container.add_component(TextDisplay(content="Too many"))

    container.remove_component(0)
    assert (
        container.add_component(TextDisplay(content="Index replacement")) is container
    )

    webhook.remove_component(sibling)
    replacement_sibling: TextDisplay = TextDisplay(content="Replacement sibling")
    assert webhook.add_component(replacement_sibling) is webhook

    with pytest.raises(ValueError, match="40 total Components"):
        webhook.add_component(TextDisplay(content="Too many"))

    assert webhook.remove_component(None) is webhook
    assert webhook.components == []
    webhook.add_component(text_components(40, "Reset"))
    assert isinstance(webhook.components, list)

    removed_components: list[TopLevelComponent] = webhook.components[:2]
    webhook.remove_component(removed_components)
    webhook.add_component(text_components(2, "Bulk replacement"))

    with pytest.raises(ValueError, match="40 total Components"):
        webhook.add_component(TextDisplay(content="Too many"))


def test_shared_component_removal_updates_each_owner() -> None:
    """Release one message owner without detaching a shared Component from another."""
    container: Container = Container(components=[TextDisplay(content="Shared")])
    full: Webhook = Webhook(url=WEBHOOK_URL)
    roomy: Webhook = Webhook(url=WEBHOOK_URL)
    full.add_component([container, *text_components(38, "Full")])
    roomy.add_component(container)

    with pytest.raises(ValueError, match="40 total Components"):
        container.add_component(TextDisplay(content="Blocked"))

    assert full.remove_component(container) is full
    assert container.add_component(TextDisplay(content="Allowed")) is container
    assert full.add_component(text_components(2, "Reclaimed")) is full
    assert "_clyde_webhook_owners" not in msgspec.to_builtins(container)
    assert "_clyde_owned_components" not in msgspec.to_builtins(roomy)


def test_shared_child_lists_use_copy_on_write_mutations() -> None:
    """Avoid changing another parent when their initial child lists are shared."""
    shared_components: list[ContainerComponent] = [TextDisplay(content="Shared child")]
    full_container: Container = Container(components=shared_components)
    roomy_container: Container = Container(components=shared_components)
    full: Webhook = Webhook(url=WEBHOOK_URL)
    roomy: Webhook = Webhook(url=WEBHOOK_URL)
    full.add_component([full_container, *text_components(38, "Full")])
    roomy.add_component(roomy_container)

    assert roomy_container.add_component(TextDisplay(content="Roomy addition"))
    assert len(roomy_container.components) == 2
    assert full_container.components == shared_components

    removable_components: list[ContainerComponent] = [
        TextDisplay(content="Removable child")
    ]
    retained_container: Container = Container(components=removable_components)
    changed_container: Container = Container(components=removable_components)
    retained: Webhook = Webhook(url=WEBHOOK_URL).add_component(retained_container)
    changed: Webhook = Webhook(url=WEBHOOK_URL).add_component(changed_container)

    changed_container.remove_component(0)
    assert len(changed_container.components) == 0
    assert retained_container.components == removable_components
    assert retained is not changed


def test_shallow_webhook_copy_rebuilds_ownership_and_detaches_root_list() -> None:
    """Keep copied Webhooks in nested validation without sharing root mutations."""
    container: Container = Container(components=[TextDisplay(content="Copied")])
    original: Webhook = Webhook(url=WEBHOOK_URL)
    original.add_component([container, *text_components(38, "Original")])
    copied: Webhook = copy(original)
    assert isinstance(copied.components, list)
    copied.remove_component(-1)
    copied.add_component(TextDisplay(content="Copy replacement"))

    assert isinstance(original.components, list)
    assert copied.components is not original.components
    assert original.components[-1] != copied.components[-1]

    original_reference: ReferenceType[Webhook] = ref(original)
    del original
    collect()
    assert original_reference() is None

    with pytest.raises(ValueError, match="40 total Components"):
        container.add_component(TextDisplay(content="Too many"))


def test_repeated_component_occurrences_apply_each_count_change() -> None:
    """Multiply a nested addition by every occurrence of the shared parent."""
    container: Container = Container(components=[TextDisplay(content="Repeated")])
    webhook: Webhook = Webhook(url=WEBHOOK_URL)
    webhook.add_component([container, container, *text_components(35)])

    with pytest.raises(ValueError, match="40 total Components"):
        container.add_component(TextDisplay(content="Adds two occurrences"))

    webhook.remove_component(container)
    assert (
        container.add_component(TextDisplay(content="Adds one occurrence")) is container
    )
    assert webhook.add_component(text_components(2, "Final")) is webhook


def test_pre_send_validation_catches_direct_component_mutation() -> None:
    """Retain a pre-request fallback for mutations that bypass helper methods."""
    webhook: Webhook = Webhook(url=WEBHOOK_URL)
    webhook.add_component(text_components(40))
    assert isinstance(webhook.components, list)
    webhook.components.append(TextDisplay(content="Direct mutation"))

    with pytest.raises(ValueError, match="40 total Components"):
        webhook._validate()


def test_pre_send_validation_catches_overflow_menu_group_mutation() -> None:
    """Retain a pre-request fallback for direct Overflow Menu Group mutations."""
    group: OverflowMenuGroup = menu_group(1)
    webhook: Webhook = Webhook(url=WEBHOOK_URL)
    webhook.add_component(
        [ActionRow(components=[OverflowMenu(groups=[group])]), *text_components(37)]
    )
    group.components.extend(menu_group(1, "Direct").components)

    with pytest.raises(ValueError, match="40 total Components"):
        webhook._validate()

    assert group.remove_component(-1) is group
    webhook._validate()


def test_pre_send_validation_catches_collapsible_item_mutation() -> None:
    """Retain a pre-request fallback for direct Collapsible Item mutations."""
    item: CollapsibleItem = collapsible_item(1)
    webhook: Webhook = Webhook(url=WEBHOOK_URL)
    webhook.add_component([Collapsible(items=[item]), *text_components(38)])
    item.components.append(TextDisplay(content="Direct mutation"))

    with pytest.raises(ValueError, match="40 total Components"):
        webhook._validate()

    assert item.remove_component(-1) is item
    webhook._validate()


def test_stale_and_expired_component_owners_do_not_restrict_additions() -> None:
    """Ignore owners that no longer contain the Component or no longer exist."""
    detached: Container = Container(components=[TextDisplay(content="Detached")])
    webhook: Webhook = Webhook(url=WEBHOOK_URL)
    webhook.add_component(detached)
    webhook.components = UNSET

    assert detached.add_component(TextDisplay(content="Allowed")) is detached
    assert webhook.__dict__["_clyde_owned_components"] == []

    orphan: Container = Container(components=[TextDisplay(content="Orphan")])
    owner: Webhook = Webhook(url=WEBHOOK_URL)
    owner.add_component(orphan)
    owner_reference: ReferenceType[Webhook] = ref(owner)
    del owner
    collect()

    assert owner_reference() is None
    assert orphan.add_component(TextDisplay(content="Allowed")) is orphan

    leaf: TextDisplay = TextDisplay(content="Reusable leaf")
    expired: Webhook = Webhook(url=WEBHOOK_URL).add_component(leaf)
    del expired
    collect()
    assert leaf.__dict__["_clyde_webhook_owners"] == []

    current: Webhook = Webhook(url=WEBHOOK_URL).add_component(leaf)

    assert len(leaf.__dict__["_clyde_webhook_owners"]) == 1
    assert current.components == [leaf]


def test_direct_detachment_does_not_retain_component_tree() -> None:
    """Keep ownership snapshots from retaining directly detached Components."""
    component: Container = Container(components=[TextDisplay(content="Detached tree")])
    webhook: Webhook = Webhook(url=WEBHOOK_URL).add_component(component)
    component_reference: ReferenceType[Container] = ref(component)
    webhook.components = UNSET
    del component
    collect()

    assert component_reference() is None
    webhook._sync_component_owners()
    assert webhook.__dict__["_clyde_owned_components"] == []


def test_legacy_owner_does_not_apply_components_v2_limit() -> None:
    """Keep legacy Action Row ownership separate from Components V2 validation."""
    action_row: ActionRow = ActionRow(components=[link_button()])
    webhook: Webhook = Webhook(url=WEBHOOK_URL, components=[action_row])

    assert action_row.add_component(link_button("Second")) is action_row
    assert not webhook.get_flag(MessageFlags.IS_COMPONENTS_V2)
