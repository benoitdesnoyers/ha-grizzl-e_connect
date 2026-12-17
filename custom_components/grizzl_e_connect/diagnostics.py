"""Diagnostics for Grizzl-E Connect.

Downloading diagnostics shows the raw API data, which is the easiest way to
find unknown values such as the mode used for "Scheduled" or power units.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.core import HomeAssistant

from .coordinator import GrizzlEConfigEntry

TO_REDACT = {
    CONF_EMAIL,
    CONF_PASSWORD,
    "token",
    "refresh_token",
    "refreshToken",
    "email",
    "phone",
    "firstName",
    "lastName",
    "address",
    "stationAddress",
    "street_1",
    "street_2",
    "city",
    "zip",
    "latitude",
    "longitude",
    "owner",
    "users",
    "sharedUser",
    "sharedWith",
    "membership",
    "idTag",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: GrizzlEConfigEntry
) -> dict[str, Any]:
    coordinator = entry.runtime_data
    return {
        "entry": async_redact_data(dict(entry.data), TO_REDACT),
        "stations": [
            async_redact_data(station.raw, TO_REDACT)
            for station in coordinator.data.values()
        ],
    }
