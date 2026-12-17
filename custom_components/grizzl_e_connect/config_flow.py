"""Config flow for Grizzl-E Connect."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import (
    GrizzlEAuthError,
    GrizzlEClient,
    GrizzlEConnectionError,
    GrizzlEError,
    GrizzlENotVerifiedError,
    GrizzlESocialLoginError,
)
from .const import CONF_REFRESH_TOKEN, CONF_TOKEN, DOMAIN

_LOGGER = logging.getLogger(__name__)

USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_EMAIL): str,
        vol.Required(CONF_PASSWORD): str,
    }
)
REAUTH_SCHEMA = vol.Schema({vol.Required(CONF_PASSWORD): str})


class GrizzlEConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Grizzl-E Connect."""

    VERSION = 1

    _tokens: dict[str, str | None] = {}

    async def _validate(self, email: str, password: str) -> dict[str, str]:
        """Try to log in and list stations. Return form errors."""
        client = GrizzlEClient(async_get_clientsession(self.hass), email, password)
        try:
            await client.login()
            await client.get_stations()
        except GrizzlESocialLoginError:
            return {"base": "social_login"}
        except GrizzlENotVerifiedError:
            return {"base": "not_verified"}
        except GrizzlEAuthError:
            return {"base": "invalid_auth"}
        except GrizzlEConnectionError:
            return {"base": "cannot_connect"}
        except GrizzlEError:
            _LOGGER.exception("Unexpected API response")
            return {"base": "unknown"}
        self._tokens = {CONF_TOKEN: client.token, CONF_REFRESH_TOKEN: client.refresh_token}
        return {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the Grizzl-E Connect account."""
        errors: dict[str, str] = {}
        if user_input is not None:
            email = user_input[CONF_EMAIL].strip()
            await self.async_set_unique_id(email.lower())
            self._abort_if_unique_id_configured()
            errors = await self._validate(email, user_input[CONF_PASSWORD])
            if not errors:
                return self.async_create_entry(
                    title=email,
                    data={
                        CONF_EMAIL: email,
                        CONF_PASSWORD: user_input[CONF_PASSWORD],
                        **self._tokens,
                    },
                )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(USER_SCHEMA, user_input),
            errors=errors,
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Start reauthentication when the password was refused."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the new password."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = await self._validate(
                entry.data[CONF_EMAIL], user_input[CONF_PASSWORD]
            )
            if not errors:
                return self.async_update_reload_and_abort(
                    entry,
                    data_updates={CONF_PASSWORD: user_input[CONF_PASSWORD], **self._tokens},
                )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=REAUTH_SCHEMA,
            description_placeholders={"email": entry.data[CONF_EMAIL]},
            errors=errors,
        )
