"""Stormkeep buttons: Silence, and a test of the whole tornado alarm."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import StormkeepEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, add: AddEntitiesCallback) -> None:
    c = entry.runtime_data
    add([SilenceButton(c), TestButton(c)])


class SilenceButton(StormkeepEntity, ButtonEntity):
    _attr_icon = "mdi:volume-off"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "silence")

    async def async_press(self) -> None:
        await self.coordinator.alarm.async_silence()


class TestButton(StormkeepEntity, ButtonEntity):
    _attr_icon = "mdi:alarm-light-outline"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "test_alarm")

    async def async_press(self) -> None:
        await self.coordinator.alarm.async_test("tornado_warning")
