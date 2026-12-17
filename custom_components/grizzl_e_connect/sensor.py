"""Sensors for Grizzl-E Connect."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfPower,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util, slugify

from .const import OCPP_STATUSES
from .coordinator import GrizzlEConfigEntry, GrizzlECoordinator
from .entity import GrizzlEEntity


def _status(entity: GrizzlEEntity) -> str | None:
    status = entity.connector_status
    if status is None:
        return None
    return OCPP_STATUSES.get(status, slugify(status))


def _error_code(entity: GrizzlEEntity) -> str | None:
    station = entity.station
    for connector in station.connectors:
        if connector.error_code and connector.error_code != "NoError":
            return connector.error_code
    return station.error_code or (
        station.connectors[0].error_code if station.connectors else None
    )


def _charge_value(attr: str, idle: float | None = None) -> Callable[[GrizzlEEntity], Any]:
    """Value from the running session; `idle` when nothing is charging."""

    def get(entity: GrizzlEEntity) -> Any:
        charge = entity.station.charge
        return getattr(charge, attr) if charge else idle

    return get


def _next_schedule(entity: GrizzlEEntity) -> datetime | None:
    station = entity.station
    value = station.next_schedule_time or next(
        (c.next_schedule_time for c in station.connectors if c.next_schedule_time),
        None,
    )
    return dt_util.parse_datetime(value) if value else None


@dataclass(frozen=True, kw_only=True)
class GrizzlESensorDescription(SensorEntityDescription):
    """Describes a Grizzl-E sensor."""

    value_fn: Callable[[GrizzlEEntity], Any]


DESCRIPTIONS: tuple[GrizzlESensorDescription, ...] = (
    GrizzlESensorDescription(
        key="status",
        translation_key="status",
        device_class=SensorDeviceClass.ENUM,
        options=list(OCPP_STATUSES.values()),
        value_fn=_status,
    ),
    GrizzlESensorDescription(
        key="power",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        suggested_display_precision=2,
        value_fn=_charge_value("power", idle=0),
    ),
    GrizzlESensorDescription(
        key="session_energy",
        translation_key="session_energy",
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfEnergy.WATT_HOUR,
        suggested_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        suggested_display_precision=2,
        value_fn=_charge_value("energy"),
    ),
    GrizzlESensorDescription(
        key="current",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        suggested_display_precision=1,
        value_fn=_charge_value("current", idle=0),
    ),
    GrizzlESensorDescription(
        key="voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        entity_registry_enabled_default=False,
        value_fn=_charge_value("voltage"),
    ),
    GrizzlESensorDescription(
        key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_charge_value("temperature"),
    ),
    GrizzlESensorDescription(
        key="current_limit",
        translation_key="current_limit",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda e: e.station.current_limit,
    ),
    GrizzlESensorDescription(
        key="next_schedule",
        translation_key="next_schedule",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=_next_schedule,
    ),
    GrizzlESensorDescription(
        key="error_code",
        translation_key="error_code",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_error_code,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrizzlEConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        GrizzlESensor(coordinator, station_id, description)
        for station_id in coordinator.data
        for description in DESCRIPTIONS
    )


class GrizzlESensor(GrizzlEEntity, SensorEntity):
    """A sensor of a Grizzl-E station."""

    entity_description: GrizzlESensorDescription

    def __init__(
        self,
        coordinator: GrizzlECoordinator,
        station_id: str,
        description: GrizzlESensorDescription,
    ) -> None:
        super().__init__(coordinator, station_id, description.key)
        self.entity_description = description

    @property
    def options(self) -> list[str] | None:
        options = self.entity_description.options
        if options is None:
            return None
        # Keep unexpected status values valid instead of failing the state write
        value = self.native_value
        if isinstance(value, str) and value not in options:
            return [*options, value]
        return options

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self)
