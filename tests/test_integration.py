"""Tests for the Grizzl-E Connect integration."""

from __future__ import annotations

import copy
import json

from unittest.mock import AsyncMock

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.grizzl_e_connect.api import (
    GrizzlEAuthError,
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

from .conftest import STATION_RAW

USER_INPUT = {CONF_EMAIL: "[email protected]", CONF_PASSWORD: "secret"}


async def test_config_flow_success(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.flow.async_configure(result["flow_id"], USER_INPUT)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "[email protected]"
    assert result["data"] == USER_INPUT
    await hass.async_block_till_done()


async def test_config_flow_invalid_auth(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    mock_client.login.side_effect = GrizzlEAuthError
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(result["flow_id"], USER_INPUT)
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "invalid_auth"}


async def test_config_flow_social_login(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    mock_client.login.side_effect = GrizzlESocialLoginError
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(result["flow_id"], USER_INPUT)
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "social_login"}


async def _setup(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data=USER_INPUT, unique_id="[email protected]")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_entities(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    await _setup(hass)

    # Connector mode (Active) wins over the station mode (Schedule)
    mode = hass.states.get("select.grizzl_e_grs123456_mode")
    assert mode is not None
    assert mode.state == "active"
    assert mode.attributes["options"] == ["active", "schedule", "inactive"]

    def state(entity_id: str) -> str:
        return hass.states.get(entity_id).state

    assert state("sensor.grizzl_e_grs123456_status") == "charging"
    assert float(state("sensor.grizzl_e_grs123456_power")) == 9.67
    assert float(state("sensor.grizzl_e_grs123456_session_energy")) == 33.027
    assert float(state("sensor.grizzl_e_grs123456_current")) == 39.96
    assert float(state("sensor.grizzl_e_grs123456_current_limit")) == 40
    assert state("binary_sensor.grizzl_e_grs123456_charging") == "on"
    assert state("binary_sensor.grizzl_e_grs123456_car_connected") == "on"
    assert state("binary_sensor.grizzl_e_grs123456_problem") == "off"


async def test_idle_values(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    raw = copy.deepcopy(STATION_RAW)
    raw["connectors"][0].update(
        status="Preparing",
        mode="Schedule",
        charge=None,
        nextScheduleTime="2026-12-17T04:00:00.000Z",
    )
    mock_client.get_stations.return_value = [GrizzlEStation.from_dict(raw)]
    await _setup(hass)

    assert hass.states.get("select.grizzl_e_grs123456_mode").state == "schedule"
    assert float(hass.states.get("sensor.grizzl_e_grs123456_power").state) == 0
    assert hass.states.get("sensor.grizzl_e_grs123456_session_energy").state == "unknown"
    assert hass.states.get("sensor.grizzl_e_grs123456_next_scheduled_charge").state == (
        "2026-12-17T04:00:00+00:00"
    )


async def test_select_mode(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    await _setup(hass)
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": "select.grizzl_e_grs123456_mode", "option": "schedule"},
        blocking=True,
    )
    mock_client.set_mode.assert_awaited_once_with("abc123", "Schedule", 0)


async def test_unknown_mode_is_learned(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    raw = copy.deepcopy(STATION_RAW)
    raw["connectors"][0]["mode"] = "SolarOnly"
    mock_client.get_stations.return_value = [GrizzlEStation.from_dict(raw)]
    await _setup(hass)

    mode = hass.states.get("select.grizzl_e_grs123456_mode")
    assert mode.state == "solaronly"
    assert "solaronly" in mode.attributes["options"]

    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": "select.grizzl_e_grs123456_mode", "option": "solaronly"},
        blocking=True,
    )
    mock_client.set_mode.assert_awaited_once_with("abc123", "SolarOnly", 0)


async def test_diagnostics_redacts_address(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    entry = await _setup(hass)
    data = await async_get_config_entry_diagnostics(hass, entry)
    text = json.dumps(data)
    assert "1 Test St" not in text
    assert "H0H0H0" not in text
    assert "secret" not in text


async def test_auth_failure_starts_reauth(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    mock_client.get_stations.side_effect = GrizzlEAuthError
    entry = MockConfigEntry(domain=DOMAIN, data=USER_INPUT, unique_id="[email protected]")
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is config_entries.ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress()
    assert any(f["context"]["source"] == "reauth" for f in flows)
