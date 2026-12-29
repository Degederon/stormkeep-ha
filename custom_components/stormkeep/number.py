"""Stormkeep "Alarm volume" slider: the same setting as "Speaker volume for alarms" under Configure."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_VOLUME
from .entity import StormkeepEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, add: AddEntitiesCallback) -> None:
    add([VolumeNumber(entry.runtime_data)])


class VolumeNumber(StormkeepEntity, NumberEntity):
    _attr_icon = "mdi:volume-high"
    _attr_native_min_value = 10
    _attr_native_max_value = 100
    _attr_native_step = 5
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "alarm_volume")
        coordinator.alarm.add_listener(self._changed)

    @callback
    def _changed(self) -> None:
        if self.hass:
            self.async_write_ha_state()

    @property
    def native_value(self) -> int:
        return round(float(self.coordinator.opts[CONF_VOLUME]) * 100)

    async def async_set_native_value(self, value: float) -> None:
        entry = self.coordinator.entry
        self.hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_VOLUME: round(value / 100, 2)})
