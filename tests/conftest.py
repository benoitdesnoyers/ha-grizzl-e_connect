"""Fixtures for Grizzl-E Connect tests."""

from __future__ import annotations

from collections.abc import Generator
import copy
from unittest.mock import AsyncMock, patch

import pytest

from custom_components.grizzl_e_connect.api import GrizzlEStation

# Shape of a real payload: a manual "charge now" while the station is on
# Schedule (station mode Schedule, connector mode Active).
STATION_RAW = {
    "id": "abc123",
    "identity": "GRS123456",
    "serialNumber": "GRS123456",
    "online": True,
    "mode": "Schedule",
    "status": "Available",
    "errorCode": "NoError",
    "currency": "CAD",
    "connectors": [
        {
            "type": "J1772",
            "maxPower": 9.6,
            "status": "Charging",
            "power": 0,
            "errorCode": "NoError",
            "mode": "Active",
            "isActiveBySchedule": False,
            "charge": {
                "connectorId": 1,
                "startAt": "2026-12-16T23:25:31.000Z",
                "duration": 12263,
                "energy": 33027,
                "power": 9.67,
                "priceTotal": 2.5,
                "currency": "CAD",
                "temperatureUnit": "Celsius",
                "stationAddress": {"street_1": "1 Test St", "zip": "H0H0H0"},
                "meterValues": {
                    "currentImport": [39.96],
                    "voltage": [242],
                    "temperature": [19],
                },
            },
            "nextScheduleTime": None,
        }
    ],
    "model": {"displayName": "Grizzl-E Classic Connect", "minCurrent": 7, "maxCurrent": 40},
    "bootNotification": {
        "firmwareVersion": "USGCW070L-03.15.6",
        "chargePointModel": "GRC 40A CLUB 2025",
    },
    "vendorData": {"modelCode": " GRS-077-W-14-25J40-A-GB"},
    "smartCharging": {"currentLimit": 32},
    "dipSwitchCurrentLimit": 40,
    "pricesByZone": [
        {
            "_id": "zone1",
            "name": "Hilo",
            "startHours": 22,
            "startMinutes": 1,
            "endHours": 4,
            "endMinutes": 59,
            "days": [],
            "allDay": False,
            "isSchedule": True,
            "scheduleEnabled": True,
            "currentLimit": None,
            "connectorId": 0,
        }
    ],
    "nextScheduleTime": None,
}


def station(**changes) -> GrizzlEStation:
    """A copy of STATION_RAW with top-level changes."""
    raw = copy.deepcopy(STATION_RAW)
    raw.update(changes)
    return GrizzlEStation.from_dict(raw)


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Allow loading custom_components in every test."""
    yield


@pytest.fixture
def mock_client() -> Generator[AsyncMock]:
    """Patch the API client everywhere it is created."""
    client = AsyncMock()
    client.token = "tok"
    client.refresh_token = "ref"
    client.get_stations.return_value = [station()]
    with (
        patch(
            "custom_components.grizzl_e_connect.coordinator.GrizzlEClient",
            return_value=client,
        ),
        patch(
            "custom_components.grizzl_e_connect.config_flow.GrizzlEClient",
            return_value=client,
        ),
    ):
        yield client
