"""Tests for the Grizzl-E Connect API client."""

from __future__ import annotations

import base64
import json
import time

import pytest
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.grizzl_e_connect.api import (
    API_BASE,
    GrizzlEAuthError,
    GrizzlEClient,
    GrizzlESocialLoginError,
    _jwt_expiry,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .conftest import STATION_RAW

STATIONS_URL = f"{API_BASE}/client/stations?includeShared=true&getLegacySchedulePrices=true"


def _jwt(exp: float) -> str:
    payload = base64.urlsafe_b64encode(json.dumps({"exp": exp}).encode()).decode().rstrip("=")
    return f"header.{payload}.sig"


def test_jwt_expiry() -> None:
    assert _jwt_expiry(_jwt(1234567890)) == 1234567890
    assert _jwt_expiry("not-a-jwt") == 0


async def test_login_and_stations(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.post(
        f"{API_BASE}/client/auth/login", json={"token": _jwt(time.time() + 3600)}
    )
    aioclient_mock.get(STATIONS_URL, json=[STATION_RAW])
    client = GrizzlEClient(async_get_clientsession(hass), "a@b.c", "pw")

    stations = await client.get_stations()
    assert stations[0].id == "abc123"
    assert stations[0].connectors[0].status == "Charging"
    login_call = aioclient_mock.mock_calls[0]
    assert login_call[2] == {"emailOrPhone": "a@b.c", "password": "pw"}
    assert aioclient_mock.mock_calls[1][3]["Authorization"].startswith("Bearer ")


async def test_bad_credentials(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.post(f"{API_BASE}/client/auth/login", status=401)
    client = GrizzlEClient(async_get_clientsession(hass), "a@b.c", "bad")
    with pytest.raises(GrizzlEAuthError):
        await client.get_stations()


async def test_social_login_account(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.post(
        f"{API_BASE}/client/auth/login",
        status=400,
        json={
            "statusCode": 400,
            "path": "/client/auth/login",
            "message": "validation.oAuthUsersMustUseSocialLogin",
            "description": "Bad Request",
        },
    )
    client = GrizzlEClient(async_get_clientsession(hass), "a@b.c", "pw")
    with pytest.raises(GrizzlESocialLoginError):
        await client.login()


async def test_set_mode(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.post(
        f"{API_BASE}/client/auth/login", json={"token": _jwt(time.time() + 3600)}
    )
    aioclient_mock.post(f"{API_BASE}/client/stations/abc123/mode", json={})
    client = GrizzlEClient(async_get_clientsession(hass), "a@b.c", "pw")
    await client.set_mode("abc123", "Inactive")
    assert aioclient_mock.mock_calls[-1][2] == {"mode": "Inactive", "connectorId": 1}
