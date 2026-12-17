"""Charging mode select for Grizzl-E Connect."""

from __future__ import annotations

import logging

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import slugify

from .api import GrizzlEError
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
        GrizzlEModeSelect(coordinator, station_id) for station_id in coordinator.data
    )


class GrizzlEModeSelect(GrizzlEEntity, SelectEntity):
    """The mode picked in the Grizzl-E Connect app (Charging / Off / ...)."""

    _attr_translation_key = "mode"

    def __init__(self, coordinator: GrizzlECoordinator, station_id: str) -> None:
        super().__init__(coordinator, station_id, "mode")
        # option -> API value. Modes seen from the API but not known yet
        # (e.g. the one behind "Scheduled") are learned so they can be
        # selected again. They show untranslated until added to KNOWN_MODES.
        self._modes: dict[str, str] = dict(KNOWN_MODES)
        self._learn(self.station.effective_mode)

    def _learn(self, mode: str | None) -> None:
        if mode and mode not in self._modes.values():
            _LOGGER.info("Grizzl-E reported a new mode value: %s", mode)
            self._modes[slugify(mode)] = mode

    @callback
    def _handle_coordinator_update(self) -> None:
        if self.station_id in self.coordinator.data:
            self._learn(self.station.effective_mode)
        super()._handle_coordinator_update()

    @property
    def options(self) -> list[str]:
        return list(self._modes)

    @property
    def current_option(self) -> str | None:
        mode = self.station.effective_mode
        for option, value in self._modes.items():
            if value == mode:
                return option
        return None

    async def async_select_option(self, option: str) -> None:
        mode = self._modes[option]
        try:
            # 0 on single-cable chargers; first cable (1) on a Duo
            connector_id = 0 if len(self.station.connectors) <= 1 else 1
            await self.coordinator.client.set_mode(self.station_id, mode, connector_id)
        except GrizzlEError as err:
            raise HomeAssistantError(f"Could not change the mode: {err}") from err
        # Show the new mode right away, then read the real state back
        self.station.mode = mode
        for connector in self.station.connectors:
            connector.mode = mode
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()
