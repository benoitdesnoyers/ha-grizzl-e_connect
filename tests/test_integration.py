"""Tests for the Grizzl-E Connect integration."""

from __future__ import annotations

from unittest.mock import AsyncMock

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.grizzl_e_connect.api import (
    GrizzlEAuthError,
    GrizzlESocialLoginError,
    GrizzlEStation,
)
from custom_components.grizzl_e_connect.const import DOMAIN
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

    mode = hass.states.get("select.grizzl_e_grs123456_mode")
    assert mode is not None
    assert mode.state == "active"
    assert mode.attributes["options"] == ["active", "inactive"]

    assert hass.states.get("sensor.grizzl_e_grs123456_status").state == "charging"
    assert hass.states.get("binary_sensor.grizzl_e_grs123456_charging").state == "on"
    assert hass.states.get("binary_sensor.grizzl_e_grs123456_car_connected").state == "on"
    assert hass.states.get("binary_sensor.grizzl_e_grs123456_problem").state == "off"


async def test_select_mode(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    await _setup(hass)
    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": "select.grizzl_e_grs123456_mode", "option": "inactive"},
        blocking=True,
    )
    mock_client.set_mode.assert_awaited_once_with("abc123", "Inactive")


async def test_unknown_mode_is_learned(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    raw = dict(STATION_RAW, mode="Schedule")
    mock_client.get_stations.return_value = [GrizzlEStation.from_dict(raw)]
    await _setup(hass)

    mode = hass.states.get("select.grizzl_e_grs123456_mode")
    assert mode.state == "schedule"
    assert "schedule" in mode.attributes["options"]

    await hass.services.async_call(
        "select",
        "select_option",
        {"entity_id": "select.grizzl_e_grs123456_mode", "option": "schedule"},
        blocking=True,
    )
    mock_client.set_mode.assert_awaited_once_with("abc123", "Schedule")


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
