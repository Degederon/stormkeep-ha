"""Stormkeep sensors: status, active alerts, the worst alert and when it ends, storm arrival and nearest radar rotation."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfLength
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import STATUS_ORDER, VERSION
from .entity import StormkeepEntity

ICONS = {
    "all_clear": "mdi:weather-partly-cloudy",
    "watch": "mdi:eye-outline",
    "nearby": "mdi:weather-lightning-rainy",
    "warning": "mdi:alert",
    "tornado_warning": "mdi:weather-tornado",
    "tornado_emergency": "mdi:alarm-light",
}
KEEP = ("event", "level", "headline", "area", "at_home", "distance_mi", "storm_distance_mi", "storm_direction",
        "moving", "arrival", "expires", "emergency")


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, add: AddEntitiesCallback) -> None:
    c = entry.runtime_data
    add([StatusSensor(c), CountSensor(c), CurrentAlertSensor(c), AlertEndsSensor(c), ArrivalSensor(c), RotationSensor(c)])


class StatusSensor(StormkeepEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STATUS_ORDER
    _unrecorded_attributes = frozenset({"alerts", "last_message", "card_version"})

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "status")
        coordinator.alarm.add_listener(self._alarm_changed)

    @callback
    def _alarm_changed(self) -> None:
        if self.hass:
            self.async_write_ha_state()

    @property
    def native_value(self) -> str | None:
        return self.data.get("status")

    @property
    def icon(self) -> str:
        return ICONS.get(self.native_value or "", "mdi:weather-tornado")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        d = self.data
        return {
            "headline": d.get("headline"),
            "alerts": [{k: a.get(k) for k in KEEP} for a in (d.get("alerts") or [])[:12]],
            "radius_mi": d.get("radius"),
            "rotation_radius_mi": d.get("rotation_radius"),
            "data_ok": d.get("ok", False),
            "updated": d.get("updated"),
            "alarms_on": self.coordinator.alarm.armed,
            "last_message": self.coordinator.alarm.last_message,
            "card_version": VERSION,
        }


class CountSensor(StormkeepEntity, SensorEntity):
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:alert-box-outline"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "active_alerts")

    @property
    def native_value(self) -> int:
        return len([a for a in self.data.get("alerts") or [] if a.get("level") != "all_clear"])


def _worst(data: dict) -> dict | None:
    """The alert the status is about (the list is sorted worst first)."""
    return next((a for a in data.get("alerts") or [] if a.get("level") != "all_clear"), None)


class CurrentAlertSensor(StormkeepEntity, SensorEntity):
    _attr_icon = "mdi:bullhorn-outline"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "current_alert")

    @property
    def native_value(self) -> str:
        a = _worst(self.data)
        return a["event"] if a else "No alerts"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        a = _worst(self.data) or {}
        return {k: a.get(k) for k in ("level", "headline", "at_home", "distance_mi")}


class AlertEndsSensor(StormkeepEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:clock-end"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "current_alert_ends")

    @property
    def native_value(self) -> datetime | None:
        t = dt_util.parse_datetime((_worst(self.data) or {}).get("expires") or "")
        return t if t and t.tzinfo else None


class ArrivalSensor(StormkeepEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:clock-alert-outline"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "storm_arrival")

    @property
    def native_value(self) -> datetime | None:
        v = self.data.get("arrival")
        return datetime.fromisoformat(v) if v else None


class RotationSensor(StormkeepEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.DISTANCE
    _attr_native_unit_of_measurement = UnitOfLength.MILES
    _attr_suggested_display_precision = 0
    _attr_icon = "mdi:rotate-3d-variant"
    _unrecorded_attributes = frozenset({"cells"})

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "nearest_rotation")

    @property
    def native_value(self) -> float | None:
        cells = self.data.get("rotation") or []
        return cells[0]["distance_mi"] if cells else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        cells = self.data.get("rotation") or []
        top = cells[0] if cells else {}
        return {
            "possible_tornado": bool(top.get("tvs")),
            "strength": top.get("meso"),
            "direction": top.get("direction"),
            "moving": (f"{top['to']} at {top['mph']} mph" if top and top.get("mph", 0) >= 5 else ("nearly stationary" if top else None)),
            "approaching": top.get("approaching"),
            "cells": cells[:8],
        }
