"""Sensors for Grizzl-E Connect."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import slugify

from .const import OCPP_STATUSES
from .coordinator import GrizzlEConfigEntry, GrizzlECoordinator
from .entity import GrizzlEEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrizzlEConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    entities: list[SensorEntity] = []
    for station_id in coordinator.data:
        entities.append(GrizzlEStatusSensor(coordinator, station_id))
        entities.append(GrizzlEErrorCodeSensor(coordinator, station_id))
    async_add_entities(entities)


class GrizzlEStatusSensor(GrizzlEEntity, SensorEntity):
    """OCPP status of the charger (Available, Charging, SuspendedEVSE...)."""

    _attr_translation_key = "status"
    _attr_device_class = SensorDeviceClass.ENUM

    def __init__(self, coordinator: GrizzlECoordinator, station_id: str) -> None:
        super().__init__(coordinator, station_id, "status")

    @property
    def options(self) -> list[str]:
        options = list(OCPP_STATUSES.values())
        # Keep unexpected values valid instead of failing the state write
        value = self.native_value
        if value and value not in options:
            options.append(value)
        return options

    @property
    def native_value(self) -> str | None:
        status = self.connector_status
        if status is None:
            return None
        return OCPP_STATUSES.get(status, slugify(status))


class GrizzlEErrorCodeSensor(GrizzlEEntity, SensorEntity):
    """OCPP error code (NoError when everything is fine)."""

    _attr_translation_key = "error_code"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: GrizzlECoordinator, station_id: str) -> None:
        super().__init__(coordinator, station_id, "error_code")

    @property
    def native_value(self) -> str | None:
        station = self.station
        for connector in station.connectors:
            if connector.error_code and connector.error_code != "NoError":
                return connector.error_code
        return station.error_code or (
            station.connectors[0].error_code if station.connectors else None
        )
