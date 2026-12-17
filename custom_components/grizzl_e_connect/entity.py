"""Base entity for Grizzl-E Connect."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import GrizzlEStation
from .const import DOMAIN, STATUS_PRIORITY
from .coordinator import GrizzlECoordinator


class GrizzlEEntity(CoordinatorEntity[GrizzlECoordinator]):
    """An entity tied to one charging station."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: GrizzlECoordinator, station_id: str, key: str
    ) -> None:
        super().__init__(coordinator)
        self.station_id = station_id
        self._attr_unique_id = f"{station_id}_{key}"
        station = self.station
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, station_id)},
            manufacturer="United Chargers",
            model=station.model or "Grizzl-E",
            name=f"Grizzl-E {station.serial_number or station.identity or station_id}",
            serial_number=station.serial_number,
            sw_version=station.firmware,
        )

    @property
    def station(self) -> GrizzlEStation:
        """Latest data for this station."""
        return self.coordinator.data[self.station_id]

    @property
    def available(self) -> bool:
        return super().available and self.station_id in self.coordinator.data

    @property
    def connector_status(self) -> str | None:
        """Most relevant OCPP status across the station's connectors."""
        station = self.station
        statuses = [c.status for c in station.connectors if c.status]
        for preferred in STATUS_PRIORITY:
            if preferred in statuses:
                return preferred
        return statuses[0] if statuses else station.status
