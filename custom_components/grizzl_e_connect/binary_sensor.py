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
    per_connector: bool = True


def _connector_status(entity: GrizzlEEntity) -> str | None:
    return entity.connector.status if entity.connector else None


def _has_fault(entity: GrizzlEEntity) -> bool:
    station = entity.station
    codes = [station.error_code] + [c.error_code for c in station.connectors]
    return any(c.status == STATUS_FAULTED for c in station.connectors) or any(
        code and code != "NoError" for code in codes
    )


def _is(status: str | None, expected: set[str]) -> bool | None:
    return None if status is None else status in expected


DESCRIPTIONS: tuple[GrizzlEBinarySensorDescription, ...] = (
    # --- station ---
    GrizzlEBinarySensorDescription(
        key="online",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
        is_on_fn=lambda e: e.station.online,
        per_connector=False,
    ),
    GrizzlEBinarySensorDescription(
        key="problem",
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_category=EntityCategory.DIAGNOSTIC,
        is_on_fn=_has_fault,
        per_connector=False,
    ),
    # --- per cable ---
    GrizzlEBinarySensorDescription(
        key="charging",
        translation_key="charging",
        device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
        is_on_fn=lambda e: _is(_connector_status(e), {STATUS_CHARGING}),
    ),
    GrizzlEBinarySensorDescription(
        key="car_connected",
        translation_key="car_connected",
        device_class=BinarySensorDeviceClass.PLUG,
        is_on_fn=lambda e: _is(_connector_status(e), CAR_CONNECTED_STATUSES),
    ),
    GrizzlEBinarySensorDescription(
        key="active_by_schedule",
        translation_key="active_by_schedule",
        is_on_fn=lambda e: e.connector.is_active_by_schedule if e.connector else None,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrizzlEConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    entities: list[GrizzlEBinarySensor] = []
    for station_id, station in coordinator.data.items():
        for description in DESCRIPTIONS:
            if description.per_connector:
                entities.extend(
                    GrizzlEBinarySensor(coordinator, station_id, description, c.index)
                    for c in station.connectors
                )
            else:
                entities.append(GrizzlEBinarySensor(coordinator, station_id, description))
    async_add_entities(entities)


class GrizzlEBinarySensor(GrizzlEEntity, BinarySensorEntity):
    """A binary sensor of a Grizzl-E station or cable."""

    entity_description: GrizzlEBinarySensorDescription

    def __init__(
        self,
        coordinator: GrizzlECoordinator,
        station_id: str,
        description: GrizzlEBinarySensorDescription,
        connector_index: int | None = None,
    ) -> None:
        super().__init__(coordinator, station_id, description.key, connector_index)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        value = self.entity_description.is_on_fn(self)
        return None if value is None else bool(value)
