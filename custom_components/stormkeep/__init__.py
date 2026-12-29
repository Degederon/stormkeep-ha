"""Stormkeep: tornado and severe storm alarm for your home."""

from __future__ import annotations

from pathlib import Path

import voluptuous as vol

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import HomeAssistantView, StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.http import KEY_HASS

from .alarm import Alarm
from .const import CARD_FILENAME, CONF_VOLUME, DOMAIN, STATIC_URL, VERSION
from .coordinator import StormkeepCoordinator

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.BUTTON, Platform.SWITCH, Platform.NUMBER]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
TEST_KINDS = ["tornado_warning", "nearby", "hurricane_warning", "severe_thunderstorm_warning", "flash_flood_warning", "winter_warning",
              "evacuation", "watch", "rotation", "all_clear"]


async def _register_frontend(hass: HomeAssistant) -> None:
    """Serve the map card (with its map library and alarm sounds) and load it on every dashboard."""
    flag = f"{DOMAIN}_frontend"
    if hass.data.get(flag):
        return
    folder = Path(__file__).parent / "frontend"
    await hass.http.async_register_static_paths([StaticPathConfig(STATIC_URL, str(folder), False)])
    hass.http.register_view(WarningsView())
    add_extra_js_url(hass, f"{STATIC_URL}/{CARD_FILENAME}?v={VERSION}")
    hass.data[flag] = True


class WarningsView(HomeAssistantView):
    """The warning areas Stormkeep is alarming on, for the map card (signed-in users only)."""

    url = "/api/stormkeep/warnings"
    name = "api:stormkeep:warnings"
    requires_auth = True

    async def get(self, request):
        hass = request.app[KEY_HASS]
        entries = [e for e in hass.config_entries.async_entries(DOMAIN) if getattr(e, "runtime_data", None)]
        shapes = entries[0].runtime_data.shapes if entries else []
        return self.json({"type": "FeatureCollection", "features": shapes})


def _alarm(hass: HomeAssistant) -> Alarm:
    entries = hass.config_entries.async_loaded_entries(DOMAIN) if hasattr(hass.config_entries, "async_loaded_entries") else [
        e for e in hass.config_entries.async_entries(DOMAIN) if getattr(e, "runtime_data", None)]
    if not entries:
        raise HomeAssistantError("Stormkeep is not set up")
    return entries[0].runtime_data.alarm


def _register_services(hass: HomeAssistant) -> None:
    if hass.services.has_service(DOMAIN, "test"):
        return

    async def test(call: ServiceCall) -> None:
        await _alarm(hass).async_test(call.data.get("kind", "tornado_warning"))

    async def silence(call: ServiceCall) -> None:
        await _alarm(hass).async_silence()

    hass.services.async_register(DOMAIN, "test", test, schema=vol.Schema({vol.Optional("kind", default="tornado_warning"): vol.In(TEST_KINDS)}))
    hass.services.async_register(DOMAIN, "silence", silence)


CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Load the map card and the actions as soon as Home Assistant starts,
    even if the Weather Service can't be reached yet."""
    await _register_frontend(hass)
    _register_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = StormkeepCoordinator(hass, entry)
    alarm = Alarm(hass, coordinator)
    await alarm.async_load()
    coordinator.alarm = alarm
    entry.runtime_data = coordinator
    coordinator.loaded_options = dict(entry.options)
    await coordinator.async_config_entry_first_refresh()

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    c = entry.runtime_data
    old, c.loaded_options = c.loaded_options, dict(entry.options)
    if {**old, CONF_VOLUME: None} == {**entry.options, CONF_VOLUME: None}:
        c.alarm.notify()   # only the volume slider moved: no reload, so an alarm in progress carries on
        return
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        await entry.runtime_data.alarm.async_stop()
    return ok
