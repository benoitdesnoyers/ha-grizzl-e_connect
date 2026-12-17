"""Async client for the Grizzl-E Connect cloud API.

The API is not documented by United Chargers. Endpoints and headers come from
the homebridge-grizzl-e plugin, which captured them from the iOS app.

This module only depends on aiohttp so it can later move to its own PyPI
package, as Home Assistant recommends.
"""

from __future__ import annotations

import asyncio
import base64
import json
import logging
import time
from dataclasses import dataclass, field
from typing import Any

import aiohttp

_LOGGER = logging.getLogger(__name__)

API_BASE = "https://connect-api.unitedchargers.com"

# Headers of the Grizzl-E Connect iOS app (from homebridge-grizzl-e).
APP_HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "GrizzlEConnect/115 CFNetwork/3826.500.131 Darwin/24.5.0",
    "x-app-client": "Apple, iPad14,3, iPadOS 18.5",
    "x-app-version": "v0.9.2 (115)",
    "x-application-name": "Grizzl-E Connect",
}

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=20)
TOKEN_MARGIN = 60  # seconds before expiry when the token is renewed


class GrizzlEError(Exception):
    """Base error for the Grizzl-E Connect client."""


class GrizzlEConnectionError(GrizzlEError):
    """The API could not be reached or answered with a server error."""


class GrizzlEAuthError(GrizzlEError):
    """The credentials were refused."""


class GrizzlESocialLoginError(GrizzlEAuthError):
    """The account signs in with Google/Apple and has no password."""


class GrizzlEApiError(GrizzlEError):
    """The API answered with an unexpected error or payload."""


@dataclass
class GrizzlEConnector:
    """One connector of a station."""

    id: int
    status: str | None
    error_code: str | None
    power: float | None
    max_power: float | None
    raw: dict[str, Any] = field(repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> GrizzlEConnector:
        return cls(
            id=data.get("id", 1),
            status=data.get("status"),
            error_code=data.get("errorCode"),
            power=data.get("power"),
            max_power=data.get("maxPower"),
            raw=data,
        )


@dataclass
class GrizzlEStation:
    """A charging station linked to the account."""

    id: str
    identity: str | None
    serial_number: str | None
    online: bool | None
    mode: str | None
    status: str | None
    error_code: str | None
    connectors: list[GrizzlEConnector]
    raw: dict[str, Any] = field(repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> GrizzlEStation:
        return cls(
            id=str(data["id"]),
            identity=data.get("identity"),
            serial_number=data.get("serialNumber"),
            online=data.get("online"),
            mode=data.get("mode"),
            status=data.get("status"),
            error_code=data.get("errorCode"),
            connectors=[
                GrizzlEConnector.from_dict(c) for c in data.get("connectors") or []
            ],
            raw=data,
        )


def _jwt_expiry(token: str) -> float:
    """Return the expiry of a JWT as a UNIX timestamp, or 0 if unknown."""
    try:
        payload = token.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        return float(json.loads(base64.urlsafe_b64decode(payload))["exp"])
    except (IndexError, KeyError, ValueError, TypeError):
        return 0.0


class GrizzlEClient:
    """Client for the Grizzl-E Connect cloud."""

    def __init__(
        self, session: aiohttp.ClientSession, email: str, password: str
    ) -> None:
        self._session = session
        self._email = email
        self._password = password
        self._token: str | None = None
        self._token_expiry = 0.0
        self._login_lock = asyncio.Lock()

    async def _raw_request(
        self,
        method: str,
        path: str,
        *,
        json_body: dict[str, Any] | None = None,
        auth: bool = True,
    ) -> Any:
        headers = dict(APP_HEADERS)
        if auth and self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        try:
            async with self._session.request(
                method,
                f"{API_BASE}{path}",
                json=json_body,
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            ) as resp:
                text = await resp.text()
                if resp.status in (401, 403):
                    raise GrizzlEAuthError(f"HTTP {resp.status}")
                if resp.status >= 500:
                    raise GrizzlEConnectionError(f"HTTP {resp.status}: {text[:200]}")
                if resp.status >= 400 and "oAuthUsersMustUseSocialLogin" in text:
                    raise GrizzlESocialLoginError(text[:200])
                if resp.status >= 400:
                    raise GrizzlEApiError(f"HTTP {resp.status}: {text[:200]}")
        except (aiohttp.ClientError, TimeoutError) as err:
            raise GrizzlEConnectionError(str(err)) from err

        if not text:
            return None
        try:
            return json.loads(text)
        except ValueError as err:
            raise GrizzlEApiError(f"Invalid JSON: {text[:200]}") from err

    async def login(self) -> None:
        """Log in and store the session token."""
        async with self._login_lock:
            data = await self._raw_request(
                "POST",
                "/client/auth/login",
                json_body={"emailOrPhone": self._email, "password": self._password},
                auth=False,
            )
            token = data.get("token") if isinstance(data, dict) else None
            if not token:
                raise GrizzlEAuthError("Login response had no token")
            self._token = token
            expiry = _jwt_expiry(token)
            # Unknown expiry: renew after one hour to be safe
            self._token_expiry = expiry or time.time() + 3600
            _LOGGER.debug("Logged in to Grizzl-E Connect")

    async def _request(
        self, method: str, path: str, json_body: dict[str, Any] | None = None
    ) -> Any:
        """Authenticated request, logging in again when the token is refused."""
        if not self._token or time.time() > self._token_expiry - TOKEN_MARGIN:
            await self.login()
        try:
            return await self._raw_request(method, path, json_body=json_body)
        except GrizzlEAuthError:
            await self.login()
            return await self._raw_request(method, path, json_body=json_body)

    async def get_stations(self) -> list[GrizzlEStation]:
        """Return every station linked to the account, shared ones included."""
        data = await self._request(
            "GET", "/client/stations?includeShared=true&getLegacySchedulePrices=true"
        )
        if isinstance(data, dict):
            data = data.get("data") or data.get("stations") or data.get("items")
        if not isinstance(data, list):
            raise GrizzlEApiError(f"Unexpected stations payload: {str(data)[:200]}")
        return [GrizzlEStation.from_dict(s) for s in data]

    async def get_station(self, station_id: str) -> GrizzlEStation:
        """Return one station."""
        data = await self._request(
            "GET", f"/client/stations/{station_id}?getLegacySchedulePrices=true"
        )
        if not isinstance(data, dict):
            raise GrizzlEApiError(f"Unexpected station payload: {str(data)[:200]}")
        return GrizzlEStation.from_dict(data)

    async def set_mode(self, station_id: str, mode: str, connector_id: int = 1) -> None:
        """Change the station mode (e.g. Active / Inactive)."""
        await self._request(
            "POST",
            f"/client/stations/{station_id}/mode",
            {"mode": mode, "connectorId": connector_id},
        )
