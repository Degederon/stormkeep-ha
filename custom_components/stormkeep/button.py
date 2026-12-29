"""Stormkeep buttons: Silence, and a test for each kind of alert."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import StormkeepEntity

# translation key, which test it runs, icon
TESTS = [
    ("test_alarm", "tornado_warning", "mdi:alarm-light-outline"),
    ("test_severe_storm", "severe_thunderstorm_warning", "mdi:weather-lightning"),
    ("test_flood", "flash_flood_warning", "mdi:home-flood"),
    ("test_hurricane", "hurricane_warning", "mdi:weather-hurricane"),
    ("test_winter", "winter_warning", "mdi:snowflake-alert"),
    ("test_evacuation", "evacuation", "mdi:exit-run"),
    ("test_watch", "watch", "mdi:eye-outline"),
    ("test_all_clear", "all_clear", "mdi:check-circle-outline"),
]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, add: AddEntitiesCallback) -> None:
    c = entry.runtime_data
    add([SilenceButton(c), *(TestButton(c, *t) for t in TESTS)])


class SilenceButton(StormkeepEntity, ButtonEntity):
    _attr_icon = "mdi:volume-off"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "silence")

    async def async_press(self) -> None:
        await self.coordinator.alarm.async_silence()


class TestButton(StormkeepEntity, ButtonEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, key: str, kind: str, icon: str) -> None:
        super().__init__(coordinator, key)
        self._kind = kind
        self._attr_icon = icon

    async def async_press(self) -> None:
        await self.coordinator.alarm.async_test(self._kind)
