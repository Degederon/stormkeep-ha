"""Stormkeep switches: "Alarms" turns everything quiet, the others turn off one way of alerting."""

from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import StormkeepEntity

CHANNEL_ICONS = {"speakers": "mdi:speaker", "alexa": "mdi:account-voice", "phones": "mdi:cellphone-message", "lights": "mdi:lightbulb-alert-outline"}


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, add: AddEntitiesCallback) -> None:
    c = entry.runtime_data
    add([AlarmSwitch(c), *(ChannelSwitch(c, k, icon) for k, icon in CHANNEL_ICONS.items())])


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


class ChannelSwitch(StormkeepEntity, SwitchEntity):
    """Speakers, Alexa, phones or lights: off keeps this one quiet, for tests too."""

    def __init__(self, coordinator, channel: str, icon: str) -> None:
        super().__init__(coordinator, f"{channel}_alerts")
        self._channel = channel
        self._attr_icon = icon
        coordinator.alarm.add_listener(self._changed)

    @callback
    def _changed(self) -> None:
        if self.hass:
            self.async_write_ha_state()

    @property
    def is_on(self) -> bool:
        return self.coordinator.alarm.channels[self._channel]

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.alarm.async_set_channel(self._channel, True)

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.alarm.async_set_channel(self._channel, False)
