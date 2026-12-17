"""Charging mode select for Grizzl-E Connect (one per cable)."""

from __future__ import annotations

import logging

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import slugify

from .api import MODE_ACTIVE
from .const import KNOWN_MODES
from .coordinator import GrizzlEConfigEntry, GrizzlECoordinator
from .entity import GrizzlEEntity

_LOGGER = logging.getLogger(__name__)

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrizzlEConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        GrizzlEModeSelect(coordinator, station_id, connector.index)
        for station_id, station in coordinator.data.items()
        for connector in station.connectors
    )


class GrizzlEModeSelect(GrizzlEEntity, SelectEntity):
    """Charging (Active) / Scheduled (Schedule) / Off (Inactive)."""

    _attr_translation_key = "mode"

    def __init__(
        self, coordinator: GrizzlECoordinator, station_id: str, connector_index: int
    ) -> None:
        super().__init__(coordinator, station_id, "mode", connector_index)
        # option -> API value. Unknown modes reported by the API are learned
        # so they can be selected again (shown untranslated).
        self._modes: dict[str, str] = dict(KNOWN_MODES)
        self._learn(self._api_mode)

    @property
    def _api_mode(self) -> str | None:
        connector = self.connector
        mode = connector.mode if connector else None
        # Single-cable chargers may only report the mode on the station
        if mode is None and len(self.station.connectors) <= 1:
            mode = self.station.mode
        return mode

    def _learn(self, mode: str | None) -> None:
        if mode and mode not in self._modes.values():
            _LOGGER.info("Grizzl-E reported a new mode value: %s", mode)
            self._modes[slugify(mode)] = mode

    @callback
    def _handle_coordinator_update(self) -> None:
        if self.available:
            self._learn(self._api_mode)
        super()._handle_coordinator_update()

    @property
    def options(self) -> list[str]:
        return list(self._modes)

    @property
    def current_option(self) -> str | None:
        mode = self._api_mode
        return next((opt for opt, value in self._modes.items() if value == mode), None)

    async def async_select_option(self, option: str) -> None:
        assert self.connector_index is not None
        client = self.coordinator.client
        mode = self._modes[option]
        if mode == MODE_ACTIVE:
            # "Charging" in the app is a manual start (cable number, 1-based);
            # mode Active alone is overridden by schedules.
            command = client.manual_start(self.station_id, self.connector_index + 1)
        else:
            command = client.set_mode(
                self.station_id, mode, self.station.mode_connector_id(self.connector_index)
            )
        await self.coordinator.async_command(command)
