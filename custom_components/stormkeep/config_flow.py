"""Stormkeep setup screens: everything is picked from lists, nothing to type in YAML."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.selector import (
    BooleanSelector,
    ColorRGBSelector,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from .const import (
    CONF_ALEXA,
    CONF_FLASH_SECONDS,
    CONF_LIGHT_ALERTS,
    CONF_LIGHT_COLORS,
    CONF_LIGHTS,
    CONF_OPEN_DASHBOARD,
    CONF_PHONES,
    CONF_RADIUS,
    CONF_REPEAT,
    CONF_ROT_ENABLED,
    CONF_ROT_RADIUS,
    CONF_SOUND,
    CONF_SPEAK_WATCHES,
    CONF_SPEAKERS,
    CONF_TTS,
    CONF_VOLUME,
    DEFAULTS,
    DOMAIN,
    LIGHT_COLORS,
    LIGHT_KINDS,
    NAME,
    SOUNDS,
)


def _phone_options(hass: HomeAssistant, chosen: list[str]) -> list[SelectOptionDict]:
    names = sorted(n for n in hass.services.async_services().get("notify", {}) if n.startswith("mobile_app_"))
    for c in chosen or []:
        if c not in names:
            names.append(c)
    out = []
    for n in names:
        nice = n.removeprefix("mobile_app_").replace("_", " ").title()
        out.append(SelectOptionDict(value=n, label=f"{nice} (Home Assistant app)"))
    return out


def _alexa_options(hass: HomeAssistant, chosen: list[str]) -> list[SelectOptionDict]:
    """Echo devices from Home Assistant's Alexa Devices integration, and from Alexa Media Player (HACS)."""
    found: dict[str, str] = {}
    for e in er.async_get(hass).entities.values():
        if e.domain == "notify" and e.platform == "alexa_devices" and not e.disabled_by:
            st = hass.states.get(e.entity_id)
            found[e.entity_id] = (st.name if st else None) or e.name or e.original_name or e.entity_id
    for n in hass.services.async_services().get("notify", {}):
        if n.startswith("alexa_media_") and not n.startswith("alexa_media_last_called"):
            found[n] = n.removeprefix("alexa_media_").replace("_", " ").title() + " (Alexa Media Player)"
    for c in chosen or []:
        found.setdefault(c, c)
    return [SelectOptionDict(value=v, label=label) for v, label in sorted(found.items(), key=lambda x: x[1].lower())]


def _where_schema(o: dict[str, Any]) -> dict:
    return {
        vol.Required(CONF_RADIUS, default=o[CONF_RADIUS]): NumberSelector(
            NumberSelectorConfig(min=5, max=50, step=1, unit_of_measurement="mi", mode=NumberSelectorMode.SLIDER)),
        vol.Required(CONF_ROT_ENABLED, default=o[CONF_ROT_ENABLED]): BooleanSelector(),
        vol.Required(CONF_ROT_RADIUS, default=o[CONF_ROT_RADIUS]): NumberSelector(
            NumberSelectorConfig(min=10, max=60, step=5, unit_of_measurement="mi", mode=NumberSelectorMode.SLIDER)),
    }


def _alarm_schema(hass: HomeAssistant, o: dict[str, Any]) -> dict:
    colors = {**LIGHT_COLORS, **(o[CONF_LIGHT_COLORS] or {})}
    return {
        vol.Optional(CONF_SPEAKERS, description={"suggested_value": o[CONF_SPEAKERS]}): EntitySelector(
            EntitySelectorConfig(domain="media_player", multiple=True)),
        vol.Optional(CONF_TTS, description={"suggested_value": o[CONF_TTS]}): EntitySelector(EntitySelectorConfig(domain="tts")),
        vol.Optional(CONF_ALEXA, description={"suggested_value": o[CONF_ALEXA]}): SelectSelector(
            SelectSelectorConfig(options=_alexa_options(hass, o[CONF_ALEXA]), multiple=True, custom_value=True,
                                 mode=SelectSelectorMode.DROPDOWN)),
        vol.Required(CONF_SOUND, default=o[CONF_SOUND]): SelectSelector(
            SelectSelectorConfig(options=SOUNDS, translation_key="sound", mode=SelectSelectorMode.DROPDOWN)),
        vol.Required(CONF_VOLUME, default=o[CONF_VOLUME]): NumberSelector(
            NumberSelectorConfig(min=0.1, max=1.0, step=0.05, mode=NumberSelectorMode.SLIDER)),
        vol.Optional(CONF_PHONES, description={"suggested_value": o[CONF_PHONES]}): SelectSelector(
            SelectSelectorConfig(options=_phone_options(hass, o[CONF_PHONES]), multiple=True, custom_value=True,
                                 mode=SelectSelectorMode.LIST)),
        vol.Optional(CONF_LIGHTS, description={"suggested_value": o[CONF_LIGHTS]}): EntitySelector(
            EntitySelectorConfig(domain="light", multiple=True)),
        vol.Required(CONF_FLASH_SECONDS, default=o[CONF_FLASH_SECONDS]): NumberSelector(
            NumberSelectorConfig(min=5, max=120, step=5, unit_of_measurement="s", mode=NumberSelectorMode.SLIDER)),
        vol.Optional(CONF_LIGHT_ALERTS, description={"suggested_value": o[CONF_LIGHT_ALERTS]}): SelectSelector(
            SelectSelectorConfig(options=LIGHT_KINDS, translation_key="light_alerts", multiple=True, mode=SelectSelectorMode.LIST)),
        vol.Required(CONF_LIGHT_COLORS): section(
            vol.Schema({vol.Required(k, default=list(colors[k])): ColorRGBSelector() for k in LIGHT_KINDS}), {"collapsed": True}),
        vol.Required(CONF_REPEAT, default=o[CONF_REPEAT]): NumberSelector(
            NumberSelectorConfig(min=0, max=15, step=1, unit_of_measurement="min", mode=NumberSelectorMode.SLIDER)),
        vol.Required(CONF_SPEAK_WATCHES, default=o[CONF_SPEAK_WATCHES]): BooleanSelector(),
        vol.Optional(CONF_OPEN_DASHBOARD, description={"suggested_value": o[CONF_OPEN_DASHBOARD]}): TextSelector(),
    }


def _clean(user_input: dict[str, Any]) -> dict[str, Any]:
    """What the person submitted, with anything they emptied stored as empty rather than as its default."""
    out = {**DEFAULTS, **user_input}
    for k in (CONF_SPEAKERS, CONF_ALEXA, CONF_PHONES, CONF_LIGHTS, CONF_LIGHT_ALERTS):
        out[k] = user_input.get(k) or []
    out.setdefault(CONF_TTS, None)
    out.setdefault(CONF_OPEN_DASHBOARD, "")
    for k in (CONF_RADIUS, CONF_ROT_RADIUS, CONF_FLASH_SECONDS, CONF_REPEAT):
        out[k] = int(out.get(k, DEFAULTS[k]))
    return out


class StormkeepConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._where: dict[str, Any] = {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if self.hass.config.latitude == 0 and self.hass.config.longitude == 0:
            return self.async_abort(reason="no_home")
        if user_input is not None:
            self._where = user_input
            return await self.async_step_alarms()
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(_where_schema(DEFAULTS)),
            description_placeholders={"lat": f"{self.hass.config.latitude:.4f}", "lon": f"{self.hass.config.longitude:.4f}"},
        )

    async def async_step_alarms(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title=NAME, data={}, options=_clean({**self._where, **user_input}))
        return self.async_show_form(step_id="alarms", data_schema=vol.Schema(_alarm_schema(self.hass, DEFAULTS)))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return StormkeepOptionsFlow()


class StormkeepOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        o = {**DEFAULTS, **self.config_entry.options}
        if user_input is not None:
            return self.async_create_entry(data=_clean(user_input))
        return self.async_show_form(step_id="init", data_schema=vol.Schema({**_where_schema(o), **_alarm_schema(self.hass, o)}))
