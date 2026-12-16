"""Binary sensors for Grizzl-E Connect."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CAR_CONNECTED_STATUSES, STATUS_CHARGING, STATUS_FAULTED
from .coordinator import GrizzlEConfigEntry, GrizzlECoordinator
from .entity import GrizzlEEntity


@dataclass(frozen=True, kw_only=True)
class GrizzlEBinarySensorDescription(BinarySensorEntityDescription):
    """Describes a Grizzl-E binary sensor."""

    is_on_fn: Callable[[GrizzlEEntity], bool | None]


def _has_fault(entity: GrizzlEEntity) -> bool:
    station = entity.station
    codes = [station.error_code] + [c.error_code for c in station.connectors]
    return entity.connector_status == STATUS_FAULTED or any(
        code and code != "NoError" for code in codes
    )


DESCRIPTIONS: tuple[GrizzlEBinarySensorDescription, ...] = (
    GrizzlEBinarySensorDescription(
        key="charging",
        translation_key="charging",
        device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
        is_on_fn=lambda e: e.connector_status == STATUS_CHARGING,
    ),
    GrizzlEBinarySensorDescription(
        key="car_connected",
        translation_key="car_connected",
        device_class=BinarySensorDeviceClass.PLUG,
        is_on_fn=lambda e: e.connector_status in CAR_CONNECTED_STATUSES,
    ),
    GrizzlEBinarySensorDescription(
        key="online",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
        is_on_fn=lambda e: e.station.online,
    ),
    GrizzlEBinarySensorDescription(
        key="problem",
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_category=EntityCategory.DIAGNOSTIC,
        is_on_fn=_has_fault,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrizzlEConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        GrizzlEBinarySensor(coordinator, station_id, description)
        for station_id in coordinator.data
        for description in DESCRIPTIONS
    )


class GrizzlEBinarySensor(GrizzlEEntity, BinarySensorEntity):
    """A binary sensor of a Grizzl-E station."""

    entity_description: GrizzlEBinarySensorDescription

    def __init__(
        self,
        coordinator: GrizzlECoordinator,
        station_id: str,
        description: GrizzlEBinarySensorDescription,
    ) -> None:
        super().__init__(coordinator, station_id, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        return self.entity_description.is_on_fn(self)
