"""Reboot button for Grizzl-E Connect."""

from __future__ import annotations

from homeassistant.components.button import ButtonDeviceClass, ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import GrizzlEConfigEntry, GrizzlECoordinator
from .entity import GrizzlEEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrizzlEConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        GrizzlERebootButton(coordinator, station_id) for station_id in coordinator.data
    )


class GrizzlERebootButton(GrizzlEEntity, ButtonEntity):
    """Reboot the charger."""

    _attr_device_class = ButtonDeviceClass.RESTART
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: GrizzlECoordinator, station_id: str) -> None:
        super().__init__(coordinator, station_id, "reboot")

    async def async_press(self) -> None:
        await self.coordinator.async_command(self.coordinator.client.reboot(self.station_id))
