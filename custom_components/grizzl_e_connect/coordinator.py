"""Data update coordinator for Grizzl-E Connect."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import GrizzlEAuthError, GrizzlEClient, GrizzlEError, GrizzlEStation
from .const import DOMAIN, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)

type GrizzlEConfigEntry = ConfigEntry[GrizzlECoordinator]


class GrizzlECoordinator(DataUpdateCoordinator[dict[str, GrizzlEStation]]):
    """Polls every station of the account."""

    config_entry: GrizzlEConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: GrizzlEConfigEntry, client: GrizzlEClient
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.client = client

    async def _async_update_data(self) -> dict[str, GrizzlEStation]:
        try:
            stations = await self.client.get_stations()
        except GrizzlEAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except GrizzlEError as err:
            raise UpdateFailed(str(err)) from err
        for station in stations:
            _LOGGER.debug(
                "Station %s: mode=%s status=%s schedule=%s connectors=%s",
                station.serial_number or station.id,
                station.mode,
                station.status,
                station.raw.get("schedule"),
                [
                    {
                        "mode": c.mode,
                        "status": c.status,
                        "charging_session": c.charge is not None,
                        "manualChargeStartedAt": c.raw.get("manualChargeStartedAt"),
                        "isActiveBySchedule": c.raw.get("isActiveBySchedule"),
                    }
                    for c in station.connectors
                ],
            )
        return {station.id: station for station in stations}
