"""Stormkeep "Alarms" switch: off keeps watching but stays quiet (speakers, phones and lights)."""

from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import StormkeepEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, add: AddEntitiesCallback) -> None:
    add([AlarmSwitch(entry.runtime_data)])


class AlarmSwitch(StormkeepEntity, SwitchEntity):
    _attr_icon = "mdi:alarm-light"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "alarms")
        coordinator.alarm.add_listener(self._changed)

    @callback
    def _changed(self) -> None:
        if self.hass:
            self.async_write_ha_state()

    @property
    def is_on(self) -> bool:
        return self.coordinator.alarm.armed

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.alarm.async_set_armed(True)

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.alarm.async_set_armed(False)
