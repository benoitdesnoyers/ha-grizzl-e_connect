"""Tests for the Grizzl-E Connect API client."""

from __future__ import annotations

import pytest
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
    AiohttpClientMockResponse,
)

from custom_components.grizzl_e_connect.api import (
    API_BASE,
    GrizzlEApiError,
    GrizzlEAuthError,
    GrizzlEClient,
    GrizzlENotVerifiedError,
    GrizzlESocialLoginError,
    GrizzlEStation,
    token_identity,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .conftest import STATION_RAW

STATIONS_URL = f"{API_BASE}/client/stations?includeShared=true&getLegacySchedulePrices=true"
LOGIN_URL = f"{API_BASE}/client/auth/login"
REFRESH_URL = f"{API_BASE}/client/auth/refresh-token"


def _client(hass: HomeAssistant, **kwargs) -> GrizzlEClient:
    return GrizzlEClient(async_get_clientsession(hass), "a@b.c", "pw", **kwargs)


def test_parse_station() -> None:
    station = GrizzlEStation.from_dict(STATION_RAW)
    assert station.model == "Grizzl-E Classic Connect"
    assert station.current_limit == 32
    assert station.min_current == 7
    assert station.zones[0]["name"] == "Hilo"
    assert station.mode_connector_id(0) == 1
    charge = station.connectors[0].charge
    assert charge is not None
    assert (charge.power, charge.energy, charge.current) == (9.67, 33027, 39.96)


async def test_login_saves_tokens(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.post(LOGIN_URL, json={"token": "t1", "refreshToken": "r1"})
    aioclient_mock.get(STATIONS_URL, json=[STATION_RAW])
    saved = []
    client = _client(hass, on_tokens_updated=lambda t, r: saved.append((t, r)))

    stations = await client.get_stations()
    assert stations[0].id == "abc123"
    assert saved == [("t1", "r1")]
    assert aioclient_mock.mock_calls[0][2] == {"emailOrPhone": "a@b.c", "password": "pw"}
    assert aioclient_mock.mock_calls[1][3]["Authorization"] == "Bearer t1"


async def test_401_refreshes_token(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    calls = 0

    async def stations(method, url, data):
        nonlocal calls
        calls += 1
        if calls == 1:
            return AiohttpClientMockResponse(method, url, status=401)
        return AiohttpClientMockResponse(method, url, json=[STATION_RAW])

    aioclient_mock.get(STATIONS_URL, side_effect=stations)
    aioclient_mock.post(REFRESH_URL, json={"token": "t2", "refreshToken": "r2"})
    client = _client(hass, token="old", refresh_token="r1")

    await client.get_stations()
    assert client.token == "t2"
    refresh_call = next(c for c in aioclient_mock.mock_calls if str(c[1]) == REFRESH_URL)
    assert refresh_call[2] == {"refreshToken": "r1"}


async def test_refused_refresh_logs_in_again(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    calls = 0

    async def stations(method, url, data):
        nonlocal calls
        calls += 1
        status = 401 if calls == 1 else 200
        return AiohttpClientMockResponse(method, url, status=status, json=[STATION_RAW])

    aioclient_mock.get(STATIONS_URL, side_effect=stations)
    aioclient_mock.post(REFRESH_URL, status=401)
    aioclient_mock.post(LOGIN_URL, json={"token": "t3", "refreshToken": "r3"})
    client = _client(hass, token="old", refresh_token="r1")

    await client.get_stations()
    assert client.token == "t3"


async def test_bad_credentials(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    aioclient_mock.post(LOGIN_URL, status=401)
    with pytest.raises(GrizzlEAuthError):
        await _client(hass).get_stations()


async def test_social_login_account(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.post(
        LOGIN_URL,
        status=400,
        json={"statusCode": 400, "message": "validation.oAuthUsersMustUseSocialLogin"},
    )
    with pytest.raises(GrizzlESocialLoginError):
        await _client(hass).login()


async def test_unverified_account(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.post(LOGIN_URL, json={"token": "t", "isVerified": False})
    with pytest.raises(GrizzlENotVerifiedError):
        await _client(hass).login()


async def test_command_error_message(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.put(
        f"{API_BASE}/client/stations/abc123/currentLimit",
        status=400,
        json={"message": "validation.currentLimitTooHigh"},
    )
    with pytest.raises(GrizzlEApiError, match="currentLimitTooHigh"):
        await _client(hass, token="t").set_current_limit("abc123", 99)


@pytest.mark.parametrize(
    ("call", "method", "path", "body"),
    [
        (lambda c: c.set_mode("abc123", "Inactive"), "POST", "mode", {"mode": "Inactive", "connectorId": 1}),
        (lambda c: c.manual_start("abc123"), "POST", "manual-start", {"connectorId": 1}),
        (lambda c: c.set_current_limit("abc123", 24), "PUT", "currentLimit", {"value": 24}),
        (lambda c: c.reboot("abc123"), "POST", "reboot", {}),
        (
            lambda c: c.enable_schedule("abc123", "z1", False),
            "POST",
            "scheduleEnable",
            {"_id": "z1", "scheduleEnabled": False},
        ),
        (lambda c: c.delete_schedule("abc123", "z1"), "DELETE", "scheduleDelete/z1", None),
        (lambda c: c.set_base_rate("abc123", 0.08), "PUT", "rate", {"priceKW": 0.08}),
        (lambda c: c.delete_rate_zone("abc123", "z2"), "DELETE", "pricesByZoneDelete/z2", None),
    ],
)
async def test_commands(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    call,
    method: str,
    path: str,
    body,
) -> None:
    aioclient_mock.request(method.lower(), f"{API_BASE}/client/stations/abc123/{path}", status=201)
    await call(_client(hass, token="t"))
    assert aioclient_mock.mock_calls[-1][2] == body


async def test_update_schedule_keeps_base_fields(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.post(f"{API_BASE}/client/stations/abc123/scheduleUpdate", status=201)
    base = {"_id": "z1", "name": "Old", "scheduleEnabled": True, "extra": 1}
    await _client(hass, token="t").update_schedule(
        "abc123", name="New", start=(23, 0), end=(6, 0), days=[1], schedule_id="z1", base=base
    )
    price = aioclient_mock.mock_calls[-1][2]["price"]
    assert price["name"] == "New"
    assert price["extra"] == 1
    assert price["_id"] == "z1"
    assert (price["startHours"], price["endHours"], price["isSchedule"]) == (23, 6, True)


async def test_refresh_keeps_token_when_not_rotated(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.post(REFRESH_URL, json={"token": "t2"})
    client = _client(hass, token="old", refresh_token="r1")
    await client.refresh()
    assert client.token == "t2"
    assert client.refresh_token == "r1"


async def test_token_only_account_cannot_log_in(hass: HomeAssistant) -> None:
    client = GrizzlEClient(async_get_clientsession(hass), None, None, refresh_token="r1")
    with pytest.raises(GrizzlEAuthError):
        await client.login()


def test_token_identity() -> None:
    import base64 as b64
    import json as js

    payload = b64.urlsafe_b64encode(js.dumps({"id": 7, "email": "[email protected]"}).encode())
    token = "h." + payload.decode().rstrip("=") + ".s"
    assert token_identity(token) == ("7", "[email protected]")
    assert token_identity("not-a-jwt") == (None, None)
    assert token_identity("a.!!!.c") == (None, None)
