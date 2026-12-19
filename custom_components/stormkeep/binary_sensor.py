"""Stormkeep on/off sensors, made for automations."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import STATUS_EMERGENCY, STATUS_NEARBY, STATUS_TORNADO, STATUS_WARNING, STATUS_WATCH
from .entity import StormkeepEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, add: AddEntitiesCallback) -> None:
    c = entry.runtime_data
    add([
        AlertSensor(c, "tornado_warning", lambda a: a["at_home"] and a["level"] in (STATUS_TORNADO, STATUS_EMERGENCY), "mdi:weather-tornado"),
        AlertSensor(c, "warning_at_home", lambda a: a["at_home"] and a["level"] in (STATUS_WARNING, STATUS_TORNADO, STATUS_EMERGENCY), "mdi:alert"),
        AlertSensor(c, "storm_nearby", lambda a: a["level"] == STATUS_NEARBY, "mdi:weather-lightning-rainy"),
        AlertSensor(c, "tornado_watch", lambda a: a["at_home"] and a["level"] == STATUS_WATCH and a["event"] == "Tornado Watch", "mdi:eye-outline"),
        DataSensor(c),
    ])


class AlertSensor(StormkeepEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.SAFETY

    def __init__(self, coordinator, key, test, icon) -> None:
        super().__init__(coordinator, key)
        self._test = test
        self._attr_icon = icon

    def _matches(self) -> list[dict]:
        return [a for a in self.data.get("alerts") or [] if self._test(a)]

    @property
    def is_on(self) -> bool:
        return bool(self._matches())

    @property
    def extra_state_attributes(self) -> dict:
        m = self._matches()
        return {"headline": m[0]["headline"] if m else None, "expires": m[0].get("expires") if m else None}


class DataSensor(StormkeepEntity, BinarySensorEntity):
    """On while warnings are arriving normally from the National Weather Service."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "weather_data")

    @property
    def available(self) -> bool:
        return True

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.last_update_success and self.data.get("ok"))

    @property
    def extra_state_attributes(self) -> dict:
        return {"last_check": self.data.get("updated"), "problem": self.data.get("error") or (
            None if self.coordinator.last_update_success else str(self.coordinator.last_exception))}
