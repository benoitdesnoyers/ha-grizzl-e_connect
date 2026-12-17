"""Current limit number for Grizzl-E Connect."""

from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.const import EntityCategory, UnitOfElectricCurrent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DEFAULT_MAX_CURRENT, DEFAULT_MIN_CURRENT
from .coordinator import GrizzlEConfigEntry, GrizzlECoordinator
from .entity import GrizzlEEntity

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrizzlEConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        GrizzlECurrentLimitNumber(coordinator, station_id) for station_id in coordinator.data
    )


class GrizzlECurrentLimitNumber(GrizzlEEntity, NumberEntity):
    """Maximum charging current, capped by the charger's DIP switch setting."""

    _attr_translation_key = "current_limit"
    _attr_device_class = NumberDeviceClass.CURRENT
    _attr_native_unit_of_measurement = UnitOfElectricCurrent.AMPERE
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: GrizzlECoordinator, station_id: str) -> None:
        super().__init__(coordinator, station_id, "current_limit")

    @property
    def native_value(self) -> float | None:
        return self.station.current_limit

    @property
    def native_min_value(self) -> float:
        return self.station.min_current or DEFAULT_MIN_CURRENT

    @property
    def native_max_value(self) -> float:
        station = self.station
        limits = [v for v in (station.max_current, station.dip_switch_limit) if v]
        return max(min(limits) if limits else DEFAULT_MAX_CURRENT, self.native_min_value)

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.async_command(
            self.coordinator.client.set_current_limit(self.station_id, int(value))
        )
