"""Fixtures for Grizzl-E Connect tests."""

from __future__ import annotations

from collections.abc import Generator
from unittest.mock import AsyncMock, patch

import pytest

from custom_components.grizzl_e_connect.api import GrizzlEStation

STATION_RAW = {
    "id": "abc123",
    "identity": "GRS123456",
    "serialNumber": "GRS123456",
    "online": True,
    "mode": "Active",
    "status": "Available",
    "errorCode": "NoError",
    "connectors": [
        {"id": 1, "status": "Charging", "errorCode": "NoError", "power": 7.2, "maxPower": 9.6}
    ],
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
