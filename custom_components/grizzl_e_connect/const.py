"""Constants for the Grizzl-E Connect integration."""

from typing import Final

from .api import MODE_ACTIVE, MODE_INACTIVE, MODE_SCHEDULE

DOMAIN: Final = "grizzl_e_connect"

DEFAULT_SCAN_INTERVAL: Final = 30  # seconds
MIN_SCAN_INTERVAL: Final = 15
MAX_SCAN_INTERVAL: Final = 300

CONF_TOKEN: Final = "token"
CONF_REFRESH_TOKEN: Final = "refresh_token"

# Home Assistant option (snake_case, translatable) -> API mode.
# Any other mode reported by the API is added to the select's options.
KNOWN_MODES: Final = {
    "active": MODE_ACTIVE,
    "schedule": MODE_SCHEDULE,
    "inactive": MODE_INACTIVE,
}

# The API numbers days 0=Sunday .. 6=Saturday
WEEKDAYS: Final = [
    "sunday",
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
]

# OCPP 1.6 connector statuses
STATUS_CHARGING: Final = "Charging"
STATUS_FAULTED: Final = "Faulted"

# API value -> Home Assistant sensor state (snake_case, translatable)
OCPP_STATUSES: Final = {
    "Available": "available",
    "Preparing": "preparing",
    "Charging": "charging",
    "SuspendedEVSE": "suspended_evse",
    "SuspendedEV": "suspended_ev",
    "Finishing": "finishing",
    "Reserved": "reserved",
    "Unavailable": "unavailable",
    "Faulted": "faulted",
}

CAR_CONNECTED_STATUSES: Final = {
    "Preparing",
    "Charging",
    "SuspendedEVSE",
    "SuspendedEV",
    "Finishing",
}

# Used when the station doesn't say what the hardware supports
DEFAULT_MIN_CURRENT: Final = 6
DEFAULT_MAX_CURRENT: Final = 48
