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
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util, slugify

from .const import OCPP_STATUSES
from .coordinator import GrizzlEConfigEntry, GrizzlECoordinator
from .entity import GrizzlEEntity


def _timestamp(value: str | None) -> datetime | None:
    return dt_util.parse_datetime(value) if value else None


def _status(value: str | None) -> str | None:
    return OCPP_STATUSES.get(value, slugify(value)) if value else None


def _charge(attr: str, idle: float | None = None) -> Callable[[GrizzlEEntity], Any]:
    """Value of the running session; `idle` when nothing is charging."""

    def get(entity: GrizzlEEntity) -> Any:
        charge = entity.charge
        return getattr(charge, attr) if charge else idle

    return get


def _next_schedule(entity: GrizzlEEntity) -> datetime | None:
    station = entity.station
    value = station.next_schedule_time or next(
        (c.next_schedule_time for c in station.connectors if c.next_schedule_time), None
    )
    return _timestamp(value)


@dataclass(frozen=True, kw_only=True)
class GrizzlESensorDescription(SensorEntityDescription):
    """Describes a Grizzl-E sensor."""

    value_fn: Callable[[GrizzlEEntity], Any]
    per_connector: bool = True


DESCRIPTIONS: tuple[GrizzlESensorDescription, ...] = (
    # --- station ---
    GrizzlESensorDescription(
        key="station_status",
        translation_key="station_status",
        device_class=SensorDeviceClass.ENUM,
        options=list(OCPP_STATUSES.values()),
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda e: _status(e.station.status),
        per_connector=False,
    ),
    GrizzlESensorDescription(
        key="station_error_code",
        translation_key="station_error_code",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda e: e.station.error_code,
        per_connector=False,
    ),
    GrizzlESensorDescription(
        key="next_schedule",
        translation_key="next_schedule",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=_next_schedule,
        per_connector=False,
    ),
    # --- per cable ---
    GrizzlESensorDescription(
        key="status",
        translation_key="status",
        device_class=SensorDeviceClass.ENUM,
        options=list(OCPP_STATUSES.values()),
        value_fn=lambda e: _status(e.connector.status if e.connector else None),
    ),
    GrizzlESensorDescription(
        key="error_code",
        translation_key="error_code",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda e: e.connector.error_code if e.connector else None,
    ),
    GrizzlESensorDescription(
        key="power",
        translation_key="power",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        suggested_display_precision=2,
        value_fn=_charge("power", idle=0),
    ),
    GrizzlESensorDescription(
        key="current",
        translation_key="current",
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        suggested_display_precision=1,
        value_fn=_charge("current", idle=0),
    ),
    GrizzlESensorDescription(
        key="voltage",
        translation_key="voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        entity_registry_enabled_default=False,
        value_fn=_charge("voltage"),
    ),
    GrizzlESensorDescription(
        key="temperature",
        translation_key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_charge("temperature"),
    ),
    GrizzlESensorDescription(
        key="session_energy",
        translation_key="session_energy",
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfEnergy.WATT_HOUR,
        suggested_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        suggested_display_precision=2,
        value_fn=_charge("energy"),
    ),
    GrizzlESensorDescription(
        key="session_time",
        translation_key="session_time",
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        suggested_unit_of_measurement=UnitOfTime.HOURS,
        suggested_display_precision=2,
        value_fn=_charge("duration"),
    ),
    GrizzlESensorDescription(
        key="session_cost",
        translation_key="session_cost",
        device_class=SensorDeviceClass.MONETARY,
        state_class=SensorStateClass.TOTAL,
        suggested_display_precision=2,
        value_fn=_charge("price_total"),
    ),
    GrizzlESensorDescription(
        key="session_start",
        translation_key="session_start",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda e: _timestamp(e.charge.start_at) if e.charge else None,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrizzlEConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    entities: list[GrizzlESensor] = []
    for station_id, station in coordinator.data.items():
        for description in DESCRIPTIONS:
            if description.per_connector:
                entities.extend(
                    GrizzlESensor(coordinator, station_id, description, c.index)
                    for c in station.connectors
                )
            else:
                entities.append(GrizzlESensor(coordinator, station_id, description))
    async_add_entities(entities)


class GrizzlESensor(GrizzlEEntity, SensorEntity):
    """A sensor of a Grizzl-E station or cable."""

    entity_description: GrizzlESensorDescription

    def __init__(
        self,
        coordinator: GrizzlECoordinator,
        station_id: str,
        description: GrizzlESensorDescription,
        connector_index: int | None = None,
    ) -> None:
        super().__init__(coordinator, station_id, description.key, connector_index)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self)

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
    def native_unit_of_measurement(self) -> str | None:
        key = self.entity_description.key
        charge = self.charge
        if key == "temperature" and charge and charge.temperature_unit == "Fahrenheit":
            return UnitOfTemperature.FAHRENHEIT
        if key == "session_cost":
            return (
                (charge.currency if charge else None)
                or self.station.currency
                or self.hass.config.currency
            )
        return super().native_unit_of_measurement

    @property
    def last_reset(self) -> datetime | None:
        # The session cost restarts with every session
        if self.entity_description.key == "session_cost" and self.charge:
            return _timestamp(self.charge.start_at)
        return None
