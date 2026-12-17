"""Base entity for Grizzl-E Connect."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import GrizzlECharge, GrizzlEConnector, GrizzlEStation
from .const import DOMAIN
from .coordinator import GrizzlECoordinator


class GrizzlEEntity(CoordinatorEntity[GrizzlECoordinator]):
    """An entity of one station, or of one cable when connector_index is set.

    On a Duo (several cables) per-cable entities get a " 2"-style suffix in
    their name (the {port} translation placeholder) and unique id.
    """

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: GrizzlECoordinator,
        station_id: str,
        key: str,
        connector_index: int | None = None,
    ) -> None:
        super().__init__(coordinator)
        self.station_id = station_id
        self.connector_index = connector_index
        station = self.station
        port = ""
        if connector_index is not None and len(station.connectors) > 1:
            port = f" {connector_index + 1}"
            key = f"{key}_p{connector_index + 1}"
        self._attr_translation_placeholders = {"port": port}
        self._attr_unique_id = f"{station_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, station_id)},
            manufacturer="United Chargers",
            model=station.model or "Grizzl-E",
            model_id=station.model_id,
            hw_version=station.hw_version,
            name=f"Grizzl-E {station.serial_number or station_id}",
            serial_number=station.serial_number,
            sw_version=station.firmware,
        )

    @property
    def station(self) -> GrizzlEStation:
        """Latest data for this station."""
        return self.coordinator.data[self.station_id]

    @property
    def connector(self) -> GrizzlEConnector | None:
        if self.connector_index is None:
            return None
        return self.station.connector(self.connector_index)

    @property
    def charge(self) -> GrizzlECharge | None:
        connector = self.connector
        return connector.charge if connector else None

    @property
    def available(self) -> bool:
        if not super().available or self.station_id not in self.coordinator.data:
            return False
        return self.connector_index is None or self.connector is not None
