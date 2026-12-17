"""Fixtures for Grizzl-E Connect tests."""

from __future__ import annotations

from collections.abc import Generator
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
    "connectors": [
        {
            "type": "J1772",
            "maxPower": 9.6,
            "status": "Charging",
            "power": 0,
            "errorCode": "NoError",
            "mode": "Active",
            "charge": {
                "connectorId": 1,
                "startAt": "2026-12-16T23:25:31.000Z",
                "duration": 12263,
                "energy": 33027,
                "power": 9.67,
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
    "model": {"displayName": "Grizzl-E Classic Connect"},
    "bootNotification": {"firmwareVersion": "USGCW070L-03.15.6"},
    "smartCharging": {"currentLimit": 40},
    "nextScheduleTime": None,
}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Allow loading custom_components in every test."""
    yield


@pytest.fixture
def mock_client() -> Generator[AsyncMock]:
    """Patch the API client everywhere it is created."""
    client = AsyncMock()
    client.get_stations.return_value = [GrizzlEStation.from_dict(dict(STATION_RAW))]
    with (
        patch(
            "custom_components.grizzl_e_connect.GrizzlEClient", return_value=client
        ),
        patch(
            "custom_components.grizzl_e_connect.config_flow.GrizzlEClient",
            return_value=client,
        ),
    ):
        yield client
