"""Config flow for Grizzl-E Connect."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD, CONF_SCAN_INTERVAL
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import (
    GrizzlEAuthError,
    GrizzlEClient,
    GrizzlEConnectionError,
    GrizzlEError,
    GrizzlENotVerifiedError,
    GrizzlESocialLoginError,
    token_identity,
)
from .const import (
    CONF_REFRESH_TOKEN,
    CONF_TOKEN,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)

_LOGGER = logging.getLogger(__name__)

USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_EMAIL): str,
        vol.Required(CONF_PASSWORD): str,
    }
)
REAUTH_SCHEMA = vol.Schema({vol.Required(CONF_PASSWORD): str})
TOKEN_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_REFRESH_TOKEN): selector.TextSelector(
            selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
        )
    }
)


def _is_token_entry(entry: ConfigEntry) -> bool:
    """Google/Apple accounts are stored without a password."""
    return not entry.data.get(CONF_PASSWORD)


class GrizzlEConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Grizzl-E Connect."""

    VERSION = 1

    def __init__(self) -> None:
        self._tokens: dict[str, str | None] = {}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> GrizzlEOptionsFlow:
        return GrizzlEOptionsFlow()

    async def _validate(self, email: str, password: str) -> dict[str, str]:
        """Try to log in and list stations. Return form errors."""
        client = GrizzlEClient(async_get_clientsession(self.hass), email, password)
        return await self._check(client, client.login)

    async def _validate_token(self, refresh_token: str) -> dict[str, str]:
        """Exchange a refresh token captured from the app, then list stations."""
        client = GrizzlEClient(
            async_get_clientsession(self.hass), None, None, refresh_token=refresh_token
        )
        errors = await self._check(client, client.refresh)
        if errors.get("base") == "invalid_auth":
            return {"base": "invalid_token"}
        return errors

    async def _check(self, client: GrizzlEClient, authenticate: Any) -> dict[str, str]:
        try:
            await authenticate()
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
        """Choose how the account signs in."""
        return self.async_show_menu(step_id="user", menu_options=["password", "token"])

    async def async_step_password(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the Grizzl-E Connect email and password."""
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
            step_id="password",
            data_schema=self.add_suggested_values_to_schema(USER_SCHEMA, user_input),
            errors=errors,
        )

    async def async_step_token(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Google or Apple account: paste a refresh token captured from the app."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = await self._validate_token(user_input[CONF_REFRESH_TOKEN].strip())
            if not errors:
                account_id, email = token_identity(self._tokens[CONF_TOKEN])
                if account_id or email:
                    await self.async_set_unique_id((email or account_id).lower())
                    self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=email or "Grizzl-E Connect (Google/Apple)",
                    data=dict(self._tokens),
                )
        return self.async_show_form(step_id="token", data_schema=TOKEN_SCHEMA, errors=errors)

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Start reauthentication when the password or token was refused."""
        if _is_token_entry(self._get_reauth_entry()):
            return await self.async_step_reauth_token()
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_token(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for a new refresh token."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = await self._validate_token(user_input[CONF_REFRESH_TOKEN].strip())
            if not errors:
                return self.async_update_reload_and_abort(entry, data_updates=self._tokens)
        return self.async_show_form(
            step_id="reauth_token",
            data_schema=TOKEN_SCHEMA,
            description_placeholders={"account": entry.title},
            errors=errors,
        )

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

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change the account or password without removing the integration."""
        entry = self._get_reconfigure_entry()
        if _is_token_entry(entry):
            return await self.async_step_reconfigure_token()
        errors: dict[str, str] = {}
        if user_input is not None:
            email = user_input[CONF_EMAIL].strip()
            if email.lower() != entry.unique_id:
                await self.async_set_unique_id(email.lower())
                self._abort_if_unique_id_configured()
            errors = await self._validate(email, user_input[CONF_PASSWORD])
            if not errors:
                return self.async_update_reload_and_abort(
                    entry,
                    unique_id=email.lower(),
                    title=email,
                    data_updates={
                        CONF_EMAIL: email,
                        CONF_PASSWORD: user_input[CONF_PASSWORD],
                        **self._tokens,
                    },
                )
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                USER_SCHEMA, user_input or {CONF_EMAIL: entry.data[CONF_EMAIL]}
            ),
            errors=errors,
        )


    async def async_step_reconfigure_token(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Replace the refresh token of a Google/Apple account."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = await self._validate_token(user_input[CONF_REFRESH_TOKEN].strip())
            if not errors:
                account_id, email = token_identity(self._tokens[CONF_TOKEN])
                new_id = (email or account_id or "").lower() or entry.unique_id
                if new_id != entry.unique_id:
                    await self.async_set_unique_id(new_id)
                    self._abort_if_unique_id_configured()
                return self.async_update_reload_and_abort(
                    entry,
                    unique_id=new_id,
                    title=email or entry.title,
                    data_updates=self._tokens,
                )
        return self.async_show_form(
            step_id="reconfigure_token", data_schema=TOKEN_SCHEMA, errors=errors
        )


class GrizzlEOptionsFlow(OptionsFlow):
    """Options: how often the cloud is polled."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(
                data={CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL])}
            )
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SCAN_INTERVAL,
                    default=self.config_entry.options.get(
                        CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
                    ),
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=MIN_SCAN_INTERVAL,
                        max=MAX_SCAN_INTERVAL,
                        step=5,
                        unit_of_measurement="s",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
