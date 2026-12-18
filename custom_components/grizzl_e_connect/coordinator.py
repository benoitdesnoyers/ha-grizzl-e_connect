"""Data update coordinator for Grizzl-E Connect."""

from __future__ import annotations

from collections.abc import Awaitable
from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD, CONF_SCAN_INTERVAL
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import GrizzlEAuthError, GrizzlEClient, GrizzlEError, GrizzlEStation
from .const import CONF_REFRESH_TOKEN, CONF_TOKEN, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)

type GrizzlEConfigEntry = ConfigEntry[GrizzlECoordinator]


def create_client(hass: HomeAssistant, entry: ConfigEntry) -> GrizzlEClient:
    """Build a client for an entry, saving any tokens the cloud issues."""

    @callback
    def tokens_updated(token: str, refresh_token: str | None) -> None:
        hass.config_entries.async_update_entry(
            entry,
            data={**entry.data, CONF_TOKEN: token, CONF_REFRESH_TOKEN: refresh_token},
        )

    return GrizzlEClient(
        async_get_clientsession(hass),
        entry.data.get(CONF_EMAIL),
        entry.data.get(CONF_PASSWORD),
        token=entry.data.get(CONF_TOKEN),
        refresh_token=entry.data.get(CONF_REFRESH_TOKEN),
        on_tokens_updated=tokens_updated,
    )


def scan_interval(entry: ConfigEntry) -> timedelta:
    """Polling interval chosen in the integration's options."""
    return timedelta(seconds=entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL))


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
            update_interval=scan_interval(entry),
        )
        self.client = client

    async def _async_update_data(self) -> dict[str, GrizzlEStation]:
        try:
            stations = await self.client.get_stations()
        except GrizzlEAuthError as err:
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN, translation_key="auth_failed"
            ) from err
        except GrizzlEError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="update_failed",
                translation_placeholders={"error": str(err)},
            ) from err
        for station in stations:
            _LOGGER.debug(
                "Station %s: mode=%s status=%s connectors=%s",
                station.serial_number or station.id,
                station.mode,
                station.status,
                [
                    {
                        "mode": c.mode,
                        "status": c.status,
                        "charging_session": c.charge is not None,
                        "manualChargeStartedAt": c.raw.get("manualChargeStartedAt"),
                        "isActiveBySchedule": c.is_active_by_schedule,
                    }
                    for c in station.connectors
                ],
            )
        return {station.id: station for station in stations}

    async def async_command(self, command: Awaitable[Any]) -> None:
        """Run a client command, show errors in the UI, then refresh."""
        try:
            await command
        except GrizzlEAuthError as err:
            self.config_entry.async_start_reauth(self.hass)
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="auth_failed"
            ) from err
        except GrizzlEError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="command_failed",
                translation_placeholders={"error": str(err)},
            ) from err
        await self.async_request_refresh()
