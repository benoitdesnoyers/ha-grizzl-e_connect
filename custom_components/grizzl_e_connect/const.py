"""Constants for the Grizzl-E Connect integration."""

from datetime import timedelta
from typing import Final

DOMAIN: Final = "grizzl_e_connect"

UPDATE_INTERVAL: Final = timedelta(seconds=30)

# Mode values (what the user picks in the Grizzl-E Connect app):
# "Active" = Charging, "Inactive" = Off, "Schedule" = Scheduled.
# Any other mode reported by the API is added to the select's options.
MODE_ACTIVE: Final = "Active"
MODE_INACTIVE: Final = "Inactive"
MODE_SCHEDULE: Final = "Schedule"
# Home Assistant option (snake_case, translatable) -> API value
KNOWN_MODES: Final = {
    "active": MODE_ACTIVE,
    "schedule": MODE_SCHEDULE,
    "inactive": MODE_INACTIVE,
}

# OCPP 1.6 connector statuses
STATUS_AVAILABLE: Final = "Available"
STATUS_PREPARING: Final = "Preparing"
STATUS_CHARGING: Final = "Charging"
STATUS_SUSPENDED_EVSE: Final = "SuspendedEVSE"
STATUS_SUSPENDED_EV: Final = "SuspendedEV"
STATUS_FINISHING: Final = "Finishing"
STATUS_RESERVED: Final = "Reserved"
STATUS_UNAVAILABLE: Final = "Unavailable"
STATUS_FAULTED: Final = "Faulted"

# API value -> Home Assistant sensor state (snake_case, translatable)
OCPP_STATUSES: Final = {
    STATUS_AVAILABLE: "available",
    STATUS_PREPARING: "preparing",
    STATUS_CHARGING: "charging",
    STATUS_SUSPENDED_EVSE: "suspended_evse",
    STATUS_SUSPENDED_EV: "suspended_ev",
    STATUS_FINISHING: "finishing",
    STATUS_RESERVED: "reserved",
    STATUS_UNAVAILABLE: "unavailable",
    STATUS_FAULTED: "faulted",
}

CAR_CONNECTED_STATUSES: Final = {
    STATUS_PREPARING,
    STATUS_CHARGING,
    STATUS_SUSPENDED_EVSE,
    STATUS_SUSPENDED_EV,
    STATUS_FINISHING,
}

# Order used to pick the "most active" status when a station has several connectors
STATUS_PRIORITY: Final = [
    STATUS_FAULTED,
    STATUS_CHARGING,
    STATUS_PREPARING,
    STATUS_SUSPENDED_EVSE,
    STATUS_SUSPENDED_EV,
    STATUS_FINISHING,
]
