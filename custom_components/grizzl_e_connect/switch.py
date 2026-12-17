"""Schedule switches for Grizzl-E Connect.

The cloud keeps charging schedules and electricity rate zones in the station's
``pricesByZone`` list; either can be turned on or off as a charging window.
One switch per entry; switches are added and removed as schedules are created
or deleted (from Home Assistant or the app).
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .api import GrizzlEStation

from .const import DOMAIN, WEEKDAYS
from .coordinator import GrizzlEConfigEntry, GrizzlECoordinator
from .entity import GrizzlEEntity

PARALLEL_UPDATES = 1


def overnight_offer_active(station: GrizzlEStation) -> bool:
    """True while an enabled Club overnight offer is in its validity period.

    While it is, the cloud ignores every other schedule (the app shows them
    as off even though their scheduleEnabled flag stays true).
    """
    now = dt_util.utcnow()
    for zone in station.zones:
        if not zone.get("overnightOffer") or not zone.get("scheduleEnabled"):
            continue
        valid_from = dt_util.parse_datetime(zone.get("validFrom") or "")
        valid_to = dt_util.parse_datetime(zone.get("validTo") or "")
        if (valid_from is None or valid_from <= now) and (valid_to is None or now < valid_to):
            return True
    return False


def _unique_id(station_id: str, zone_id: str) -> str:
    return f"{station_id}_schedule_{zone_id}"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: GrizzlEConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    registry = er.async_get(hass)
    known: set[str] = set()  # unique ids

    def current() -> dict[str, tuple[str, str]]:
        return {
            _unique_id(station_id, zone["_id"]): (station_id, zone["_id"])
            for station_id, station in (coordinator.data or {}).items()
            for zone in station.zones
        }

    # Drop switches for schedules deleted while Home Assistant wasn't running
    existing = current()
    for reg_entry in er.async_entries_for_config_entry(registry, entry.entry_id):
        if (
            reg_entry.domain == "switch"
            and "_schedule_" in reg_entry.unique_id
            and reg_entry.unique_id not in existing
        ):
            registry.async_remove(reg_entry.entity_id)

    @callback
    def sync() -> None:
        zones = current()
        added = set(zones) - known
        if added:
            known.update(added)
            async_add_entities(
                GrizzlEScheduleSwitch(coordinator, *zones[uid]) for uid in sorted(added)
            )
        for uid in known - set(zones):
            known.discard(uid)
            if entity_id := registry.async_get_entity_id("switch", DOMAIN, uid):
                registry.async_remove(entity_id)

    sync()
    entry.async_on_unload(coordinator.async_add_listener(sync))


class GrizzlEScheduleSwitch(GrizzlEEntity, SwitchEntity):
    """Turns a schedule or rate zone on or off as a charging window."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:calendar-clock"

    def __init__(
        self, coordinator: GrizzlECoordinator, station_id: str, zone_id: str
    ) -> None:
        super().__init__(coordinator, station_id, f"schedule_{zone_id}")
        self.zone_id = zone_id
        zone = self.zone or {}
        if zone.get("overnightOffer"):
            self._attr_translation_key = "overnight_offer"
        elif zone.get("isSchedule"):
            self._attr_translation_key = "schedule"
        else:
            self._attr_translation_key = "rate_zone"
        self._attr_translation_placeholders = {"name": str(zone.get("name") or zone_id)}

    @property
    def zone(self) -> dict[str, Any] | None:
        if self.station_id not in self.coordinator.data:
            return None
        return self.station.zone(self.zone_id)

    @property
    def available(self) -> bool:
        return super().available and self.zone is not None

    @property
    def _ignored(self) -> bool:
        """Overridden by an active overnight offer."""
        zone = self.zone or {}
        return not zone.get("overnightOffer") and overnight_offer_active(self.station)

    @property
    def is_on(self) -> bool | None:
        zone = self.zone
        if zone is None:
            return None
        # Same as the app: ignored schedules show as off
        return bool(zone.get("scheduleEnabled")) and not self._ignored

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        zone = self.zone
        if zone is None:
            return {}
        attrs: dict[str, Any] = {
            "schedule_id": self.zone_id,
            "kind": "schedule" if zone.get("isSchedule") else "rate_zone",
            "name": zone.get("name"),
            "start": _hhmm(zone.get("startHours"), zone.get("startMinutes")),
            "end": _hhmm(zone.get("endHours"), zone.get("endMinutes")),
            "all_day": bool(zone.get("allDay")),
            "days": _day_names(zone.get("days")),
            "enabled_in_cloud": bool(zone.get("scheduleEnabled")),
            "ignored_by_overnight_offer": self._ignored,
        }
        if zone.get("isSchedule"):
            attrs["current_limit"] = zone.get("currentLimit")
            attrs["connector"] = zone.get("connectorId")
        if "priceKW" in zone:
            attrs["price_per_kwh"] = zone.get("priceKW")
            if zone.get("useSeason"):
                attrs["summer_price_per_kwh"] = zone.get("priceKWSummer")
        if "startHours2" in zone:
            attrs["start_2"] = _hhmm(zone.get("startHours2"), zone.get("startMinutes2"))
            attrs["end_2"] = _hhmm(zone.get("endHours2"), zone.get("endMinutes2"))
        if zone.get("overnightOffer"):
            attrs["valid_from"] = zone.get("validFrom")
            attrs["valid_to"] = zone.get("validTo")
        return attrs

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)

    async def _set(self, enabled: bool) -> None:
        if self._ignored:
            raise ServiceValidationError(
                "This schedule is ignored while the Club overnight offer is active"
            )
        await self.coordinator.async_command(
            self.coordinator.client.enable_schedule(self.station_id, self.zone_id, enabled)
        )


def _day_names(days: Any) -> list[str]:
    """An empty list means every day."""
    if not days:
        return list(WEEKDAYS)
    return [WEEKDAYS[d] for d in days if isinstance(d, int) and 0 <= d < 7]


def _hhmm(hours: Any, minutes: Any) -> str:
    return f"{int(hours or 0):02d}:{int(minutes or 0):02d}"
