"""Tests for the Grizzl-E Connect integration."""

from __future__ import annotations

import base64
import copy
import json
from unittest.mock import AsyncMock

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.grizzl_e_connect.api import (
    GrizzlEAuthError,
    GrizzlENotVerifiedError,
    GrizzlESocialLoginError,
    GrizzlEStation,
)
from custom_components.grizzl_e_connect.const import DOMAIN
from custom_components.grizzl_e_connect.diagnostics import (
    async_get_config_entry_diagnostics,
)
from homeassistant import config_entries
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr

from .conftest import STATION_RAW, station

USER_INPUT = {CONF_EMAIL: "[email protected]", CONF_PASSWORD: "secret"}
DEV = "grizzl_e_grs123456"


# --- config flow -----------------------------------------------------------------


def _jwt(claims: dict) -> str:
    payload = base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
    return f"eyJhbGciOiJIUzI1NiJ9.{payload}.sig"


async def _start(hass: HomeAssistant, method: str) -> dict:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.MENU
    assert set(result["menu_options"]) == {"password", "token"}
    return await hass.config_entries.flow.async_configure(
        result["flow_id"], {"next_step_id": method}
    )


async def test_config_flow_token(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    """Google/Apple accounts: a refresh token captured from the app."""
    mock_client.token = _jwt({"sub": "u42", "email": "[email protected]", "exp": 1})
    result = await _start(hass, "token")
    assert result["step_id"] == "token"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"refresh_token": "  captured  "}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "[email protected]"
    assert result["result"].unique_id == "[email protected]"
    assert result["data"] == {"token": mock_client.token, "refresh_token": "ref"}
    mock_client.refresh.assert_awaited_once()
    mock_client.login.assert_not_awaited()
    await hass.async_block_till_done()


async def test_config_flow_token_refused(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    mock_client.refresh.side_effect = GrizzlEAuthError
    result = await _start(hass, "token")
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"refresh_token": "bad"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "invalid_token"}


async def test_token_entry_reauth_asks_for_token(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="[email protected]",
        unique_id="[email protected]",
        data={"token": "old", "refresh_token": "old-ref"},
    )
    entry.add_to_hass(hass)
    result = await entry.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_token"
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"refresh_token": "new-ref"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert entry.data == {"token": "tok", "refresh_token": "ref"}


async def test_config_flow_success(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    result = await _start(hass, "password")
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "password"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], USER_INPUT)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "[email protected]"
    assert result["data"] == {**USER_INPUT, "token": "tok", "refresh_token": "ref"}
    await hass.async_block_till_done()


@pytest.mark.parametrize(
    ("error", "key"),
    [
        (GrizzlEAuthError, "invalid_auth"),
        (GrizzlESocialLoginError, "social_login"),
        (GrizzlENotVerifiedError, "not_verified"),
    ],
)
async def test_config_flow_errors(
    hass: HomeAssistant, mock_client: AsyncMock, error: type[Exception], key: str
) -> None:
    mock_client.login.side_effect = error
    result = await _start(hass, "password")
    result = await hass.config_entries.flow.async_configure(result["flow_id"], USER_INPUT)
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": key}


# --- setup and entities ------------------------------------------------------------


async def _setup(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data=USER_INPUT, unique_id="[email protected]")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _state(hass: HomeAssistant, entity_id: str) -> str:
    state = hass.states.get(entity_id)
    assert state is not None, f"{entity_id} missing"
    return state.state


async def test_entities(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    await _setup(hass)

    # Connector mode (Active) wins over the station mode (Schedule)
    mode = hass.states.get(f"select.{DEV}_mode")
    assert mode.state == "active"
    assert mode.attributes["options"] == ["active", "schedule", "inactive"]

    assert _state(hass, f"sensor.{DEV}_status") == "charging"
    assert float(_state(hass, f"sensor.{DEV}_power")) == 9.67
    assert float(_state(hass, f"sensor.{DEV}_session_energy")) == 33.027
    assert float(_state(hass, f"sensor.{DEV}_current")) == 39.96
    assert float(_state(hass, f"sensor.{DEV}_session_cost")) == 2.5
    assert hass.states.get(f"sensor.{DEV}_session_cost").attributes["unit_of_measurement"] == "CAD"
    assert float(_state(hass, f"sensor.{DEV}_session_time")) == pytest.approx(3.406, 0.01)
    assert _state(hass, f"sensor.{DEV}_session_start") == "2026-12-16T23:25:31+00:00"
    assert _state(hass, f"sensor.{DEV}_station_error_code") == "NoError"
    assert _state(hass, f"binary_sensor.{DEV}_charging") == "on"
    assert _state(hass, f"binary_sensor.{DEV}_car_connected") == "on"
    assert _state(hass, f"binary_sensor.{DEV}_schedule_active") == "off"
    assert _state(hass, f"binary_sensor.{DEV}_problem") == "off"
    assert _state(hass, f"binary_sensor.{DEV}_connectivity") == "on"

    limit = hass.states.get(f"number.{DEV}_current_limit")
    assert float(limit.state) == 32
    assert limit.attributes["min"] == 7
    assert limit.attributes["max"] == 40

    schedule = hass.states.get(f"switch.{DEV}_schedule_hilo")
    assert schedule.state == "on"
    assert schedule.attributes["start"] == "22:01"
    assert schedule.attributes["end"] == "04:59"
    assert schedule.attributes["days"][0] == "sunday"

    assert hass.states.get(f"button.{DEV}_restart") is not None


async def test_idle_values(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    raw = copy.deepcopy(STATION_RAW)
    raw["connectors"][0].update(status="Preparing", mode="Schedule", charge=None)
    raw["nextScheduleTime"] = "2026-12-17T04:00:00.000Z"
    mock_client.get_stations.return_value = [GrizzlEStation.from_dict(raw)]
    await _setup(hass)

    assert _state(hass, f"select.{DEV}_mode") == "schedule"
    assert float(_state(hass, f"sensor.{DEV}_power")) == 0
    assert _state(hass, f"sensor.{DEV}_session_energy") == "unknown"
    assert _state(hass, f"sensor.{DEV}_next_scheduled_charge") == "2026-12-17T04:00:00+00:00"


async def test_duo_entities(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    raw = copy.deepcopy(STATION_RAW)
    second = copy.deepcopy(raw["connectors"][0])
    second.update(status="Available", mode="Inactive", charge=None)
    raw["connectors"].append(second)
    mock_client.get_stations.return_value = [GrizzlEStation.from_dict(raw)]
    await _setup(hass)

    assert _state(hass, f"select.{DEV}_mode_1") == "active"
    assert _state(hass, f"select.{DEV}_mode_2") == "inactive"
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": f"select.{DEV}_mode_2", "option": "inactive"},
        blocking=True,
    )
    mock_client.set_mode.assert_awaited_once_with("abc123", "Inactive", 2)
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": f"select.{DEV}_mode_2", "option": "active"},
        blocking=True,
    )
    mock_client.manual_start.assert_awaited_once_with("abc123", 2)


# --- commands ----------------------------------------------------------------------


async def test_select_mode_single_cable(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    await _setup(hass)
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": f"select.{DEV}_mode", "option": "schedule"},
        blocking=True,
    )
    # connectorId 1 on a single-cable charger, like the app
    mock_client.set_mode.assert_awaited_once_with("abc123", "Schedule", 1)


async def test_charging_uses_manual_start(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    raw = copy.deepcopy(STATION_RAW)
    raw["connectors"][0].update(mode="Schedule", status="Preparing", charge=None)
    mock_client.get_stations.return_value = [GrizzlEStation.from_dict(raw)]
    await _setup(hass)
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": f"select.{DEV}_mode", "option": "active"},
        blocking=True,
    )
    # Like the app: manual start, connectorId 1 on a single-cable charger
    mock_client.manual_start.assert_awaited_once_with("abc123", 1)
    mock_client.set_mode.assert_not_called()


async def test_unknown_mode_is_learned(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    raw = copy.deepcopy(STATION_RAW)
    raw["connectors"][0]["mode"] = "SolarOnly"
    mock_client.get_stations.return_value = [GrizzlEStation.from_dict(raw)]
    await _setup(hass)

    mode = hass.states.get(f"select.{DEV}_mode")
    assert mode.state == "solaronly"
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": f"select.{DEV}_mode", "option": "solaronly"},
        blocking=True,
    )
    mock_client.set_mode.assert_awaited_once_with("abc123", "SolarOnly", 1)


async def test_current_limit(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    await _setup(hass)
    await hass.services.async_call(
        "number",
        "set_value",
        {"entity_id": f"number.{DEV}_current_limit", "value": 24},
        blocking=True,
    )
    mock_client.set_current_limit.assert_awaited_once_with("abc123", 24)


async def test_reboot(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    await _setup(hass)
    await hass.services.async_call(
        "button", "press", {"entity_id": f"button.{DEV}_restart"}, blocking=True
    )
    mock_client.reboot.assert_awaited_once_with("abc123")


async def test_schedule_switch(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    entry = await _setup(hass)
    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": f"switch.{DEV}_schedule_hilo"}, blocking=True
    )
    mock_client.enable_schedule.assert_awaited_once_with("abc123", "zone1", False)

    # A schedule deleted from the app disappears
    mock_client.get_stations.return_value = [station(pricesByZone=[])]
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(f"switch.{DEV}_schedule_hilo") is None


async def test_overnight_offer_overrides_schedules(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    raw = copy.deepcopy(STATION_RAW)
    raw["pricesByZone"].append(
        {
            "_id": "overnightOffer",
            "isSchedule": True,
            "scheduleEnabled": True,
            "overnightOffer": True,
            "validFrom": "2020-01-01T05:00:00.000Z",
            "validTo": "2099-01-01T05:00:00.000Z",
            "days": [],
            "allDay": False,
            "startHours": 23,
            "startMinutes": 0,
            "endHours": 4,
            "endMinutes": 0,
        }
    )
    mock_client.get_stations.return_value = [GrizzlEStation.from_dict(raw)]
    await _setup(hass)

    hilo = hass.states.get(f"switch.{DEV}_schedule_hilo")
    assert hilo.state == "off"
    assert hilo.attributes["enabled_in_cloud"] is True
    assert hilo.attributes["ignored_by_overnight_offer"] is True
    assert _state(hass, f"switch.{DEV}_overnight_offer") == "on"

    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            "switch", "turn_on", {"entity_id": f"switch.{DEV}_schedule_hilo"}, blocking=True
        )
    mock_client.enable_schedule.assert_not_called()


async def test_command_error_is_shown(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    from custom_components.grizzl_e_connect.api import GrizzlEApiError

    await _setup(hass)
    mock_client.reboot.side_effect = GrizzlEApiError("HTTP 400")
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            "button", "press", {"entity_id": f"button.{DEV}_restart"}, blocking=True
        )
    assert err.value.translation_key == "command_failed"
    assert "HTTP 400" in str(err.value)


async def test_device_info(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    await _setup(hass)
    device = dr.async_get(hass).async_get_device(identifiers={(DOMAIN, "abc123")})
    assert device.model == "Grizzl-E Classic Connect"
    assert device.model_id == "GRS-077-W-14-25J40-A-GB"
    assert device.hw_version == "GRC 40A CLUB 2025"
    assert device.sw_version == "USGCW070L-03.15.6"


async def test_reconfigure(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    entry = await _setup(hass)
    result = await entry.start_reconfigure_flow(hass)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_EMAIL: "[email protected]", CONF_PASSWORD: "new"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert entry.unique_id == "[email protected]"
    assert entry.title == "[email protected]"
    assert entry.data[CONF_PASSWORD] == "new"


async def test_options_scan_interval(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    entry = await _setup(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"scan_interval": 60}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.runtime_data.update_interval.total_seconds() == 60
    assert entry.state is config_entries.ConfigEntryState.LOADED


# --- services ----------------------------------------------------------------------


def _device_id(hass: HomeAssistant) -> str:
    device = dr.async_get(hass).async_get_device(identifiers={(DOMAIN, "abc123")})
    assert device is not None
    return device.id


async def test_set_schedule_new(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    await _setup(hass)
    await hass.services.async_call(
        DOMAIN,
        "set_schedule",
        {
            "device_id": _device_id(hass),
            "name": "Nuit",
            "start": "23:00:00",
            "end": "06:00:00",
            "days": ["monday", "friday"],
            "current_limit": 30,
        },
        blocking=True,
    )
    mock_client.update_schedule.assert_awaited_once_with(
        "abc123",
        name="Nuit",
        start=(23, 0),
        end=(6, 0),
        days=[1, 5],
        all_day=False,
        current_limit=30,
        connector_id=0,
        schedule_id=None,
        base=None,
    )


async def test_set_schedule_update_keeps_fields(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    await _setup(hass)
    await hass.services.async_call(
        DOMAIN,
        "set_schedule",
        {"device_id": _device_id(hass), "schedule_id": "zone1", "end": "05:30:00"},
        blocking=True,
    )
    kwargs = mock_client.update_schedule.await_args.kwargs
    assert kwargs["name"] == "Hilo"
    assert kwargs["start"] == (22, 1)
    assert kwargs["end"] == (5, 30)
    assert kwargs["schedule_id"] == "zone1"


async def test_service_unknown_schedule(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    await _setup(hass)
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN,
            "delete_schedule",
            {"device_id": _device_id(hass), "schedule_id": "nope"},
            blocking=True,
        )


async def test_rate_services(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    await _setup(hass)
    device_id = _device_id(hass)
    await hass.services.async_call(
        DOMAIN, "set_base_rate", {"device_id": device_id, "price": 0.08}, blocking=True
    )
    mock_client.set_base_rate.assert_awaited_once_with("abc123", 0.08)
    await hass.services.async_call(
        DOMAIN,
        "set_rate_zone",
        {
            "device_id": device_id,
            "name": "Pointe",
            "price": 0.2,
            "start": "06:00:00",
            "end": "09:00:00",
        },
        blocking=True,
    )
    kwargs = mock_client.update_rate_zone.await_args.kwargs
    assert kwargs["price_per_kwh"] == 0.2
    assert kwargs["days"] == list(range(7))


# --- auth and diagnostics ------------------------------------------------------------


async def test_auth_failure_starts_reauth(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    mock_client.get_stations.side_effect = GrizzlEAuthError
    entry = MockConfigEntry(domain=DOMAIN, data=USER_INPUT, unique_id="[email protected]")
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is config_entries.ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress()
    assert any(f["context"]["source"] == "reauth" for f in flows)


async def test_diagnostics_redacts_private_data(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    entry = await _setup(hass)
    hass.config_entries.async_update_entry(
        entry, data={**entry.data, "token": "tok-secret", "refresh_token": "ref-secret"}
    )
    text = json.dumps(await async_get_config_entry_diagnostics(hass, entry))
    for secret in ("1 Test St", "H0H0H0", "secret", "tok-secret", "ref-secret"):
        assert secret not in text
