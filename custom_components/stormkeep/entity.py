"""Shared base for Stormkeep entities: one Stormkeep device holds them all."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, NAME, VERSION
from .coordinator import StormkeepCoordinator


class StormkeepEntity(CoordinatorEntity[StormkeepCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: StormkeepCoordinator, key: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.entry.entry_id)},
            name=NAME,
            manufacturer="Jay Appell",
            model="Severe weather and emergency alarm",
            sw_version=VERSION,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://github.com/Degederon/stormkeep-ha",
        )

    @property
    def data(self) -> dict:
        return self.coordinator.data or {}
