"""Async client for the Grizzl-E Connect cloud API.

The API is not documented by United Chargers. Endpoints come from the
reverse-engineered client in mclare/grizzl_e-for-HA (grizzle_connect.py,
taken from the Grizzl-E Connect Android app, MIT licensed) and from the
homebridge-grizzl-e plugin.

This module only depends on aiohttp.
"""

from __future__ import annotations

import asyncio
import base64
import binascii
from collections.abc import Callable
from dataclasses import dataclass, field
import json
import logging
from typing import Any

import aiohttp

_LOGGER = logging.getLogger(__name__)

API_BASE = "https://connect-api.unitedchargers.com"

# Headers of the Grizzl-E Connect iOS app v1.7.3 (captured December 2026).
APP_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "*/*",
    "User-Agent": "GrizzlEConnect/221 CFNetwork/3896.300.71.2.4 Darwin/27.3.0",
    "x-app-client": "Apple, iPhone18,4, iOS 27.3",
    "x-app-platform": "ios",
    "x-app-version": "v1.7.3 (221)",
    "x-application-name": "Grizzl-E Connect",
}

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=20)

# StationMode enum from the app, sent to POST /client/stations/{id}/mode
MODE_ACTIVE = "Active"  # charge now
MODE_INACTIVE = "Inactive"  # off
MODE_SCHEDULE = "Schedule"  # follow the schedules

TokenCallback = Callable[[str, str | None], None]


class GrizzlEError(Exception):
    """Base error for the Grizzl-E Connect client."""


class GrizzlEConnectionError(GrizzlEError):
    """The API could not be reached or answered with a server error."""


class GrizzlEAuthError(GrizzlEError):
    """The credentials or tokens were refused."""


class GrizzlESocialLoginError(GrizzlEAuthError):
    """The account signs in with Google/Apple and has no password."""


class GrizzlENotVerifiedError(GrizzlEAuthError):
    """The account's email address hasn't been verified in the app yet."""


class GrizzlEApiError(GrizzlEError):
    """The API answered with an unexpected error or payload."""


# --- payload helpers ---------------------------------------------------------


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value


def _first(values: Any) -> float | None:
    """Meter values are lists with one entry per phase: return the first."""
    if isinstance(values, list):
        values = values[0] if values else None
    return _number(values)


@dataclass
class GrizzlECharge:
    """The charging session running on a connector."""

    power: float | None  # kW
    energy: float | None  # Wh since the session started
    current: float | None  # A
    voltage: float | None  # V
    temperature: float | None
    temperature_unit: str | None  # "Celsius" / "Fahrenheit"
    start_at: str | None
    duration: float | None  # s
    price_total: float | None
    currency: str | None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> GrizzlECharge:
        meter = data.get("meterValues") or {}
        power = _number(data.get("power"))
        if power is None:
            power = _first(meter.get("powerActiveImport"))
        return cls(
            power=power,
            energy=_number(data.get("energy")),
            current=_first(meter.get("currentImport")),
            voltage=_first(meter.get("voltage")),
            temperature=_first(meter.get("temperature")),
            temperature_unit=data.get("temperatureUnit"),
            start_at=data.get("startAt"),
            duration=_number(data.get("duration")),
            price_total=_number(data.get("priceTotal")),
            currency=data.get("currency"),
        )


@dataclass
class GrizzlEConnector:
    """One cable of a station."""

    index: int  # 0-based position in the station's connectors list
    mode: str | None
    status: str | None
    error_code: str | None
    max_power: float | None  # kW
    charge: GrizzlECharge | None
    is_active_by_schedule: bool | None
    next_schedule_time: str | None
    raw: dict[str, Any] = field(repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any], index: int) -> GrizzlEConnector:
        charge = data.get("charge")
        return cls(
            index=index,
            mode=data.get("mode"),
            status=data.get("status"),
            error_code=data.get("errorCode"),
            max_power=_number(data.get("maxPower")),
            charge=GrizzlECharge.from_dict(charge) if isinstance(charge, dict) else None,
            is_active_by_schedule=data.get("isActiveBySchedule"),
            next_schedule_time=data.get("nextScheduleTime"),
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
    model: str | None
    model_id: str | None
    hw_version: str | None
    firmware: str | None
    currency: str | None
    current_limit: float | None  # A
    dip_switch_limit: float | None  # A
    min_current: float | None  # A, hardware minimum
    max_current: float | None  # A, hardware maximum
    next_schedule_time: str | None
    zones: list[dict[str, Any]]  # schedules and rate zones (pricesByZone)
    raw: dict[str, Any] = field(repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> GrizzlEStation:
        model = data.get("model") if isinstance(data.get("model"), dict) else {}
        boot = data.get("bootNotification") or {}
        smart = data.get("smartCharging") or {}
        current_limit = _number(smart.get("currentLimit"))
        if current_limit is None:
            current_limit = _number(data.get("dipSwitchCurrentLimit"))
        firmware = str(boot.get("firmwareVersion") or "").strip() or None
        vendor = data.get("vendorData") or {}
        return cls(
            id=str(data.get("id") or data["_id"]),
            identity=data.get("identity"),
            serial_number=data.get("serialNumber") or data.get("identity"),
            online=data.get("online"),
            mode=data.get("mode"),
            status=data.get("status"),
            error_code=data.get("errorCode"),
            connectors=[
                GrizzlEConnector.from_dict(c, i)
                for i, c in enumerate(data.get("connectors") or [])
                if isinstance(c, dict)
            ],
            model=model.get("displayName")
            or model.get("name")
            or boot.get("chargePointModel"),
            model_id=str(vendor.get("modelCode") or "").strip() or None,
            hw_version=str(boot.get("chargePointModel") or "").strip() or None,
            firmware=firmware,
            currency=data.get("currency"),
            current_limit=current_limit,
            dip_switch_limit=_number(data.get("dipSwitchCurrentLimit")),
            min_current=_number(model.get("minCurrent")),
            max_current=_number(model.get("maxCurrent")),
            next_schedule_time=data.get("nextScheduleTime"),
            zones=[
                z for z in data.get("pricesByZone") or [] if isinstance(z, dict) and z.get("_id")
            ],
            raw=data,
        )

    def connector(self, index: int) -> GrizzlEConnector | None:
        return self.connectors[index] if 0 <= index < len(self.connectors) else None

    def mode_connector_id(self, index: int) -> int:
        """connectorId for commands: the 1-based cable number.

        The iOS app v1.7.3 sends 1 on a single-cable charger, for /mode and
        /manual-start alike (mclare/grizzl_e-for-HA used 0, untested on a
        real single-cable charger).
        """
        return index + 1

    def zone(self, zone_id: str) -> dict[str, Any] | None:
        return next((z for z in self.zones if z.get("_id") == zone_id), None)


# --- client --------------------------------------------------------------------


def token_identity(token: str | None) -> tuple[str | None, str | None]:
    """Account id and email read from a JWT, without checking its signature.

    Used only to name the config entry and avoid adding an account twice.
    """
    if not token or token.count(".") != 2:
        return None, None
    payload = token.split(".")[1]
    try:
        claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    except (ValueError, binascii.Error):
        return None, None
    if not isinstance(claims, dict):
        return None, None
    account_id = next(
        (str(claims[k]) for k in ("sub", "id", "_id", "userId", "clientId") if claims.get(k)),
        None,
    )
    email = claims.get("email") if isinstance(claims.get("email"), str) else None
    return account_id, email


class GrizzlEClient:
    """Client for the Grizzl-E Connect cloud.

    Mirrors the app: on HTTP 401, exchange the refresh token for a new token
    pair and retry once; if the refresh token is refused too, log in again.
    ``on_tokens_updated`` is called whenever new tokens are issued.
    """

    def __init__(
        self,
        session: aiohttp.ClientSession,
        email: str | None,
        password: str | None,
        *,
        token: str | None = None,
        refresh_token: str | None = None,
        on_tokens_updated: TokenCallback | None = None,
    ) -> None:
        self._session = session
        self._email = email
        self._password = password
        self.token = token
        self.refresh_token = refresh_token
        self._on_tokens_updated = on_tokens_updated
        self._auth_lock = asyncio.Lock()

    # --- transport -------------------------------------------------------------

    async def _send(
        self, method: str, path: str, body: Any = None, *, authenticated: bool = True
    ) -> tuple[int, Any, str]:
        headers = dict(APP_HEADERS)
        if authenticated and self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        try:
            async with self._session.request(
                method,
                f"{API_BASE}{path}",
                json=body,
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            ) as resp:
                text = await resp.text()
                status = resp.status
        except (aiohttp.ClientError, TimeoutError) as err:
            raise GrizzlEConnectionError(f"{method} {path} failed: {err}") from err

        if not authenticated:
            # Auth calls: never log the body (password) or answer (tokens)
            _LOGGER.debug("%s %s -> HTTP %s", method, path, status)
        elif method == "GET":
            _LOGGER.debug("%s %s -> HTTP %s (%d bytes)", method, path, status, len(text))
        else:
            _LOGGER.debug("%s %s %s -> HTTP %s %s", method, path, body, status, text[:500])

        if not text:
            return status, None, text
        try:
            return status, json.loads(text), text
        except ValueError:
            return status, text, text

    async def request(self, method: str, path: str, body: Any = None) -> Any:
        """Authenticated request, renewing the token on HTTP 401."""
        if not self.token:
            await self.login()
        token_used = self.token
        status, data, text = await self._send(method, path, body)
        if status == 401:
            await self._reauthenticate(token_used)
            status, data, text = await self._send(method, path, body)
            if status == 401:
                raise GrizzlEAuthError(f"{method} {path} refused after signing in again")
        if status >= 500 or status in (408, 429):
            raise GrizzlEConnectionError(f"{method} {path} -> HTTP {status}")
        if status >= 400:
            message = data.get("message") if isinstance(data, dict) else text
            raise GrizzlEApiError(f"{method} {path} -> HTTP {status}: {str(message)[:300]}")
        return data

    # --- auth ------------------------------------------------------------------

    async def login(self) -> None:
        """Log in with the email and password."""
        if not self._email or not self._password:
            # Google/Apple account: only the refresh token can renew access
            raise GrizzlEAuthError("No password for this account: a new refresh token is needed")
        status, data, text = await self._send(
            "POST",
            "/client/auth/login",
            {"emailOrPhone": self._email, "password": self._password},
            authenticated=False,
        )
        if status >= 500 or status in (408, 429):
            raise GrizzlEConnectionError(f"Login failed: HTTP {status}")
        if status >= 400 and "oAuthUsersMustUseSocialLogin" in text:
            raise GrizzlESocialLoginError("Account uses Google/Apple sign-in")
        if status >= 400:
            raise GrizzlEAuthError(f"Login refused: HTTP {status}")
        if isinstance(data, dict) and data.get("isVerified") is False:
            raise GrizzlENotVerifiedError("Email address not verified in the app")
        self._store_tokens(data)
        _LOGGER.debug("Logged in to Grizzl-E Connect")

    async def refresh(self) -> None:
        """Exchange the refresh token for a new token pair."""
        if not self.refresh_token:
            raise GrizzlEAuthError("No refresh token")
        status, data, _ = await self._send(
            "POST",
            "/client/auth/refresh-token",
            {"refreshToken": self.refresh_token},
            authenticated=False,
        )
        if status >= 500 or status in (408, 429):
            raise GrizzlEConnectionError(f"Token refresh failed: HTTP {status}")
        if status >= 400:
            raise GrizzlEAuthError(f"Token refresh refused: HTTP {status}")
        self._store_tokens(data)

    async def _reauthenticate(self, expired_token: str | None) -> None:
        async with self._auth_lock:
            if self.token != expired_token:
                return  # another request already got a new token
            if self.refresh_token:
                try:
                    await self.refresh()
                    return
                except GrizzlEAuthError:
                    _LOGGER.debug("Refresh token refused, logging in again")
            await self.login()

    def _store_tokens(self, data: Any) -> None:
        if not isinstance(data, dict) or not data.get("token"):
            raise GrizzlEApiError("Unexpected auth response")
        self.token = data["token"]
        # Keep the current refresh token if the cloud doesn't issue a new one
        self.refresh_token = data.get("refreshToken") or self.refresh_token
        if self._on_tokens_updated:
            self._on_tokens_updated(self.token, self.refresh_token)

    # --- stations --------------------------------------------------------------

    async def get_stations(self) -> list[GrizzlEStation]:
        """Every station on the account, shared ones included."""
        data = await self.request(
            "GET", "/client/stations?includeShared=true&getLegacySchedulePrices=true"
        )
        if isinstance(data, dict):
            data = data.get("stations") or data.get("data") or data.get("items")
        if not isinstance(data, list):
            raise GrizzlEApiError(f"Unexpected stations payload: {str(data)[:200]}")
        return [
            GrizzlEStation.from_dict(s)
            for s in data
            if isinstance(s, dict) and (s.get("id") or s.get("_id"))
        ]

    async def set_mode(self, station_id: str, mode: str, connector_id: int = 1) -> None:
        """Active, Inactive (off) or Schedule. connector_id is the cable number."""
        await self.request(
            "POST",
            f"/client/stations/{station_id}/mode",
            {"mode": mode, "connectorId": connector_id},
        )

    async def manual_start(self, station_id: str, connector_id: int = 1) -> None:
        """Start charging now, like the app's "Charging" button.

        With a schedule or the Club overnight offer active, mode Active is
        overridden by the schedule; the app uses this endpoint instead
        (captured from iOS app v1.7.3). The app sends connectorId 1 on a
        single-cable charger.
        """
        await self.request(
            "POST",
            f"/client/stations/{station_id}/manual-start",
            {"connectorId": connector_id},
        )

    async def set_current_limit(self, station_id: str, amps: int) -> None:
        await self.request(
            "PUT", f"/client/stations/{station_id}/currentLimit", {"value": amps}
        )

    async def reboot(self, station_id: str) -> None:
        await self.request("POST", f"/client/stations/{station_id}/reboot", {})

    # --- schedules (pricesByZone entries with isSchedule=True) -----------------

    async def update_schedule(
        self,
        station_id: str,
        *,
        name: str,
        start: tuple[int, int],
        end: tuple[int, int],
        days: list[int],
        all_day: bool = False,
        current_limit: int | None = None,
        connector_id: int = 0,
        schedule_id: str | None = None,
        base: dict[str, Any] | None = None,
    ) -> None:
        """Create (schedule_id=None) or update a charging schedule.

        days: 0=Sunday .. 6=Saturday, in the station's time zone. ``base`` is
        the existing schedule: fields not set here are kept.
        """
        price: dict[str, Any] = dict(base or {})
        price.update(
            name=name,
            startHours=0 if all_day else start[0],
            startMinutes=0 if all_day else start[1],
            endHours=0 if all_day else end[0],
            endMinutes=0 if all_day else end[1],
            allDay=all_day,
            days=days,
            isSchedule=True,
            currentLimit=current_limit,
            connectorId=connector_id,
        )
        price.pop("_id", None)
        if schedule_id:
            price["_id"] = schedule_id
        await self.request(
            "POST", f"/client/stations/{station_id}/scheduleUpdate", {"price": price}
        )

    async def enable_schedule(
        self, station_id: str, schedule_id: str, enabled: bool = True
    ) -> None:
        """Turn a schedule or rate zone on or off as a charging window."""
        await self.request(
            "POST",
            f"/client/stations/{station_id}/scheduleEnable",
            {"_id": schedule_id, "scheduleEnabled": enabled},
        )

    async def delete_schedule(self, station_id: str, schedule_id: str) -> None:
        await self.request(
            "DELETE", f"/client/stations/{station_id}/scheduleDelete/{schedule_id}"
        )

    # --- electricity rates -----------------------------------------------------

    async def set_base_rate(self, station_id: str, price_per_kwh: float) -> None:
        await self.request(
            "PUT", f"/client/stations/{station_id}/rate", {"priceKW": price_per_kwh}
        )

    async def update_rate_zone(
        self,
        station_id: str,
        *,
        name: str,
        price_per_kwh: float,
        start: tuple[int, int],
        end: tuple[int, int],
        days: list[int],
        all_day: bool = False,
        summer_price_per_kwh: float | None = None,
        zone_id: str | None = None,
        base: dict[str, Any] | None = None,
    ) -> None:
        """Create or update a time-of-use rate zone."""
        price: dict[str, Any] = dict(base or {})
        price.update(
            name=name,
            priceKW=price_per_kwh,
            startHours=0 if all_day else start[0],
            startMinutes=0 if all_day else start[1],
            endHours=0 if all_day else end[0],
            endMinutes=0 if all_day else end[1],
            allDay=all_day,
            days=days,
        )
        if summer_price_per_kwh is not None:
            price.update(priceKWSummer=summer_price_per_kwh, useSeason=True)
        else:
            price.setdefault("priceKWSummer", 0)
            price.setdefault("useSeason", False)
        price.setdefault("currentLimit", None)
        price.setdefault("connectorId", 0)
        price.pop("_id", None)
        if zone_id:
            price["_id"] = zone_id
        await self.request(
            "POST", f"/client/stations/{station_id}/pricesByZoneUpdate", {"price": price}
        )

    async def delete_rate_zone(self, station_id: str, zone_id: str) -> None:
        await self.request(
            "DELETE", f"/client/stations/{station_id}/pricesByZoneDelete/{zone_id}"
        )
