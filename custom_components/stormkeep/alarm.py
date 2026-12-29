"""What happens in the house when a warning arrives: speakers, phones and lights."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta, timezone
from typing import Any

from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CHANNELS,
    CONF_ALEXA,
    CONF_FLASH_SECONDS,
    CONF_LIGHT_ALERTS,
    CONF_LIGHT_COLORS,
    CONF_LIGHTS,
    CONF_OPEN_DASHBOARD,
    CONF_PHONES,
    CONF_REPEAT,
    CONF_ROT_RADIUS,
    CONF_SOUND,
    CONF_SPEAK_WATCHES,
    CONF_SPEAKERS,
    CONF_TTS,
    CONF_VOLUME,
    DOMAIN,
    EVENT_ALERT,
    LIGHT_COLORS,
    STATIC_URL,
    STATUS_CLEAR,
    STATUS_EMERGENCY,
    STATUS_NEARBY,
    STATUS_ORDER,
    STATUS_TORNADO,
    STATUS_WARNING,
    STATUS_WATCH,
)
from .logic import light_kind, rotation_worth_saying, say_alert, say_rotation

_LOGGER = logging.getLogger(__name__)
SOUND_SECONDS = {"siren": 10, "eas": 8, "chime": 2}
ROT_GAP = timedelta(minutes=15)
MAX_REPEATS = 6
ALEXA_WAIT = 30         # seconds to wait for Amazon before carrying on; the messages still go out
TORNADO = (STATUS_TORNADO, STATUS_EMERGENCY)


class Alarm:
    def __init__(self, hass: HomeAssistant, coordinator) -> None:
        self.hass = hass
        self.coordinator = coordinator
        self._store = Store(hass, 1, f"{DOMAIN}.alarm")
        self.announced: dict[str, str] = {}      # key:level -> when, kept across restarts
        self.rotation: dict[str, Any] = {}       # last rotation heads-up
        self.home_active: dict[str, dict] = {}   # warnings covering home right now
        self.armed = True
        self.channels = dict.fromkeys(CHANNELS, True)   # speakers, alexa, phones, lights: on or off, kept across restarts
        self.silenced: set[str] = set()          # warnings someone pressed Silence on, kept across restarts
        self._repeats: dict[str, int] = {}       # how often each alarm has repeated, kept across restarts
        self._last_sound: datetime | None = None  # kept across restarts, so the repeat carries on
        self._flash_task: asyncio.Task | None = None
        self.saved_lights: dict[str, dict] = {}   # how each light was before the alarm, kept across restarts
        self._lights_hold = False                 # a tornado warning is keeping the lights lit, kept across restarts
        self._lights_wait = 0
        self._volumes: dict[str, float] = {}
        self._restore_vol: asyncio.TimerHandle | None = None
        self.last_message = ""
        self._listeners: list = []

    # ------------------------------------------------------------ state
    @property
    def opts(self) -> dict[str, Any]:
        return self.coordinator.opts

    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        self.announced = data.get("announced", {})
        self.rotation = data.get("rotation", {})
        self.home_active = data.get("home_active", {})
        self.armed = data.get("armed", True)
        self.channels.update({k: v for k, v in data.get("channels", {}).items() if k in CHANNELS})
        self.saved_lights = data.get("saved_lights", {})
        # before 2.0.0 only a tornado warning used the lights, and it always kept them lit
        self._lights_hold = data.get("lights_hold", bool(self.saved_lights))
        # only for warnings that were still active at the last check; older ones are dropped here
        self.silenced = {k for k in data.get("silenced", []) if k in self.home_active}
        self._repeats = {k: n for k, n in data.get("repeats", {}).items() if k in self.home_active}
        self._last_sound = dt_util.parse_datetime(data.get("last_sound") or "")

    def _data(self) -> dict[str, Any]:
        return {
            "announced": self.announced,
            "rotation": self.rotation,
            "home_active": self.home_active,
            "armed": self.armed,
            "channels": self.channels,
            "saved_lights": self.saved_lights,
            "lights_hold": self._lights_hold,
            "silenced": sorted(self.silenced),
            "repeats": self._repeats,
            "last_sound": self._last_sound.isoformat() if self._last_sound else None,
        }

    def _save(self) -> None:
        cut = (dt_util.utcnow() - timedelta(days=2)).isoformat()
        self.announced = {k: v for k, v in self.announced.items() if v >= cut}
        self._store.async_delay_save(self._data, 2)

    def add_listener(self, cb) -> None:
        self._listeners.append(cb)

    def notify(self) -> None:
        self._changed()

    def _changed(self) -> None:
        for cb in self._listeners:
            cb()

    async def async_set_armed(self, on: bool) -> None:
        self.armed = on
        if not on:
            await self.async_silence()
        self._save()
        self._changed()

    async def async_set_channel(self, channel: str, on: bool) -> None:
        """Turn one way of alerting on or off. Turning it off also stops it if it is alarming now."""
        self.channels[channel] = on
        if not on and channel == "lights":
            await self._restore_lights()
        elif not on and channel == "speakers" and self._volumes and self.opts[CONF_SPEAKERS]:
            await self._call("media_player", "media_stop", {"entity_id": self.opts[CONF_SPEAKERS]})
        self._save()
        self._changed()

    # ------------------------------------------------------------ main loop (called after every check)
    async def async_process(self, result: dict[str, Any]) -> None:
        now = dt_util.utcnow()
        alerts = [a for a in result["alerts"] if a["level"] != STATUS_CLEAR]
        new = [a for a in alerts if f"{a['key']}:{a['level']}" not in self.announced]
        for a in new:
            self.announced[f"{a['key']}:{a['level']}"] = now.isoformat()

        # warnings covering home that have ended: all clear
        current_home = {a["key"]: a for a in alerts if a["at_home"] and a["level"] in (STATUS_WARNING, *TORNADO)}
        ended = [a for k, a in self.home_active.items() if k not in current_home]
        self.home_active = {k: {"event": a["event"], "level": a["level"]} for k, a in current_home.items()}

        # the tornado warning is over but another warning goes on: no all clear yet, but the lights go back
        if (self._lights_hold and any(a["level"] in TORNADO for a in ended)
                and not any(a["level"] in TORNADO for a in current_home.values())):
            await self._restore_lights()
        await self._finish_flash()

        if new:
            worst = max(new, key=lambda a: STATUS_ORDER.index(a["level"]))
            await self.async_announce(worst)
            for a in new:
                if a is not worst:
                    await self._push_for(a, say_alert(a, dt_util.get_default_time_zone()))
        elif ended and not current_home:
            await self.async_all_clear(ended[0])
        else:
            await self._maybe_repeat(alerts, now)

        # radar rotation heads-up: only when no warning is already sounding for home
        if result.get("rotation") and not any(a["level"] in (STATUS_NEARBY, STATUS_WARNING, *TORNADO) for a in alerts):
            await self._maybe_rotation(result["rotation"], now)
        self._save()

    async def _maybe_repeat(self, alerts: list[dict], now: datetime) -> None:
        every = int(self.opts[CONF_REPEAT] or 0)
        if not every or not self.armed:
            return
        for a in alerts:
            if a["level"] in TORNADO and a["at_home"] and a["key"] not in self.silenced:
                n = self._repeats.get(a["key"], 0)
                if n < MAX_REPEATS and self._last_sound and now - self._last_sound >= timedelta(minutes=every):
                    if not self._speaker_ready():
                        return   # speakers still starting up after a restart: try again at the next check
                    self._repeats[a["key"]] = n + 1
                    await self._say(say_alert(a, dt_util.get_default_time_zone()), self.opts[CONF_SOUND])
                return

    async def _maybe_rotation(self, cells: list[dict], now: datetime) -> None:
        say = [c for c in cells if rotation_worth_saying(c, float(self.opts[CONF_ROT_RADIUS]))]
        if not say:
            return
        c = say[0]
        last = self.rotation
        due = (
            not last
            or now - datetime.fromisoformat(last["t"]) >= ROT_GAP
            or (c["tvs"] and not last.get("tvs"))
            or c["distance_mi"] < (last.get("d") or 0) / 2
        )
        if not due:
            return
        self.rotation = {"t": now.isoformat(), "d": c["distance_mi"], "tvs": c["tvs"]}
        msg = say_rotation(say)
        self.last_message = msg
        self._fire({"kind": "rotation", "message": msg, "distance_mi": c["distance_mi"], "tvs": c["tvs"]})
        if self.armed:
            await self._say(msg, "chime")
            await self._push("Radar rotation near home", msg, critical=False, tag="stormkeep_rotation", urgent=c["tvs"])
        self._changed()

    # ------------------------------------------------------------ announcements
    async def async_announce(self, a: dict, test: bool = False) -> None:
        tz = dt_util.get_default_time_zone()
        msg = say_alert(a, tz, test)
        self.last_message = msg
        self._fire({"kind": "alert", "level": a["level"], "event": a["event"], "headline": a["headline"], "message": msg,
                    "at_home": a["at_home"], "test": test})
        self._changed()
        if not self.armed and not test:
            _LOGGER.info("Stormkeep alarms are off; not sounding: %s", msg)
            return
        lvl = a["level"]
        if lvl in TORNADO:
            await asyncio.gather(
                self._say(msg, self.opts[CONF_SOUND]),
                self._push(("TEST: " if test else "") + a["event"] + " for home", msg, critical=True, tag=f"stormkeep_{a['key']}"),
                self._lights_alarm(a, test),
            )
        elif lvl in (STATUS_WARNING, STATUS_NEARBY):
            await asyncio.gather(
                self._say(msg, "chime"),
                self._push(("TEST: " if test else "") + a["event"] + (" for home" if a["at_home"] else " near home"), msg,
                           critical=False, urgent=True, tag=f"stormkeep_{a['key']}"),
                self._lights_alarm(a, test),
            )
        elif lvl == STATUS_WATCH:
            await self._lights_alarm(a, test)
            if self.opts[CONF_SPEAK_WATCHES]:
                await self._say(msg, "chime")
            await self._push(("TEST: " if test else "") + a["event"], msg, critical=False, tag=f"stormkeep_{a['key']}")

    async def _push_for(self, a: dict, msg: str) -> None:
        if self.armed:
            await self._push(a["event"] + (" for home" if a.get("at_home") and a["level"] != STATUS_WATCH else ""), msg, critical=a["level"] in TORNADO, urgent=a["level"] != STATUS_WATCH, tag=f"stormkeep_{a['key']}")

    async def async_all_clear(self, a: dict, test: bool = False) -> None:
        msg = f"{'Test. ' if test else ''}The {a['event']} for your home has ended."
        self.last_message = msg
        self._fire({"kind": "all_clear", "event": a["event"], "message": msg, "test": test})
        if not (test and self.home_active):   # a test must not touch a real warning
            self.silenced.clear()
            self._repeats.clear()
            await self._restore_lights()
        if self.armed or test:
            await self._say(msg, "chime")
            await self._push("All clear", msg, critical=False, tag="stormkeep_clear")
        self._changed()

    async def async_silence(self) -> None:
        """Stop the sound and the lights; a new or worse warning still sounds."""
        self.silenced.update(self.home_active.keys())
        speakers = self.opts[CONF_SPEAKERS]
        if speakers:
            await self._call("media_player", "media_stop", {"entity_id": speakers})
        await self._restore_lights()
        self._restore_volumes()
        self._save()
        self._changed()

    async def async_test(self, kind: str) -> None:
        now = dt_util.utcnow()
        until = (now + timedelta(minutes=45)).isoformat()
        base = {"key": "test", "at_home": True, "area": "Test", "expires": until, "emergency": False}
        if kind == "rotation":
            cell = {"distance_mi": 8, "direction": "southwest", "tvs": False, "mph": 30, "to": "northeast", "approaching": True}
            msg = say_rotation([cell], test=True)
            self.last_message = msg
            self._fire({"kind": "rotation", "message": msg, "test": True})
            await self._say(msg, "chime")
            await self._push("TEST: Radar rotation near home", msg, critical=False, tag="stormkeep_test")
            self._changed()
            return
        if kind == "all_clear":
            await self.async_all_clear({"event": "Tornado Warning"}, test=True)
            return
        a = {
            "tornado_warning": {**base, "event": "Tornado Warning", "level": STATUS_TORNADO, "headline": "Test tornado warning",
                                "arrival": (now + timedelta(minutes=12)).isoformat()},
            "nearby": {**base, "event": "Tornado Warning", "level": STATUS_NEARBY, "at_home": False, "headline": "Test nearby warning",
                       "storm_distance_mi": 18, "storm_direction": "west-southwest", "moving": "moving east-northeast at 40 mph",
                       "arrival": (now + timedelta(minutes=20)).isoformat()},
            "watch": {**base, "event": "Tornado Watch", "level": STATUS_WATCH, "headline": "Test tornado watch"},
            "hurricane_warning": {**base, "event": "Hurricane Warning", "level": STATUS_WARNING, "headline": "Test hurricane warning",
                                  "expires": (now + timedelta(hours=24)).isoformat()},
            "severe_thunderstorm_warning": {**base, "event": "Severe Thunderstorm Warning", "level": STATUS_WARNING,
                                            "headline": "Test severe thunderstorm warning"},
            "flash_flood_warning": {**base, "event": "Flash Flood Warning", "level": STATUS_WARNING, "headline": "Test flash flood warning"},
            "winter_warning": {**base, "event": "Blizzard Warning", "level": STATUS_WARNING, "headline": "Test blizzard warning"},
            "evacuation": {**base, "event": "Evacuation Immediate", "level": STATUS_WARNING, "headline": "Test evacuation order"},
        }[kind]
        await self.async_announce(a, test=True)

    # ------------------------------------------------------------ speakers
    def _sound_url(self, name: str) -> str | None:
        try:
            base = get_url(self.hass, prefer_external=False)
        except NoURLAvailableError:
            return None
        return f"{base}{STATIC_URL}/sounds/{name}.mp3"

    def _tts_entity(self) -> str | None:
        ent = self.opts[CONF_TTS]
        if ent and self.hass.states.get(ent):
            return ent
        states = self.hass.states.async_all("tts")
        return states[0].entity_id if states else None

    async def _say(self, message: str, sound: str | None) -> None:
        """Read a message aloud on the speakers and the Alexa devices at the same time."""
        await asyncio.gather(self._speakers(message, sound), self._alexa(message))

    def _speaker_ready(self) -> bool:
        if self._alexas():
            return True
        if not self.channels["speakers"]:
            return False
        states = [self.hass.states.get(s) for s in (self.opts[CONF_SPEAKERS] or [])]
        return any(st and st.state != STATE_UNAVAILABLE for st in states)

    async def _speakers(self, message: str, sound: str | None) -> None:
        speakers = [s for s in (self.opts[CONF_SPEAKERS] or []) if self.hass.states.get(s)]
        if not speakers or not self.channels["speakers"]:
            return
        self._last_sound = dt_util.utcnow()
        vol = float(self.opts[CONF_VOLUME])
        for s in speakers:
            st = self.hass.states.get(s)
            if s not in self._volumes and st and st.attributes.get("volume_level") is not None:
                self._volumes[s] = st.attributes["volume_level"]
        await self._call("media_player", "volume_set", {"entity_id": speakers, "volume_level": vol})
        if sound and sound != "none":
            url = self._sound_url(sound)
            if url:
                await self._call("media_player", "play_media",
                                 {"entity_id": speakers, "media_content_id": url, "media_content_type": "music"})
                await asyncio.sleep(SOUND_SECONDS.get(sound, 3) + 0.5)
        tts = self._tts_entity()
        if not self.channels["speakers"]:
            pass   # turned off while the siren was playing
        elif tts:
            await self._call("tts", "speak", {"entity_id": tts, "media_player_entity_id": speakers, "message": message, "cache": True})
        else:
            _LOGGER.warning("Stormkeep: no text-to-speech service found, so the warning was not spoken")
        self._restore_volumes_later()

    def _alexas(self) -> list[str]:
        """The chosen Alexa devices that can be used right now."""
        if not self.channels["alexa"]:
            return []
        services = self.hass.services.async_services().get("notify", {})
        out = []
        for a in self.opts[CONF_ALEXA] or []:
            st = self.hass.states.get(a) if a.startswith("notify.") else None
            if (st and st.state != STATE_UNAVAILABLE) or a in services:
                out.append(a)
        return out

    def _alexa_player(self, target: str) -> str | None:
        """The media player of the same Echo, used to set its volume."""
        if not target.startswith("notify."):
            return "media_player." + target.removeprefix("alexa_media_")
        reg = er.async_get(self.hass)
        ent = reg.async_get(target)
        if not ent or not ent.device_id:
            return None
        return next((e.entity_id for e in er.async_entries_for_device(reg, ent.device_id) if e.domain == "media_player"), None)

    async def _alexa(self, message: str) -> None:
        targets = self._alexas()
        if not targets:
            return
        self._last_sound = dt_util.utcnow()
        players = []
        for p in {self._alexa_player(t) for t in targets}:
            st = self.hass.states.get(p) if p else None
            # only when the volume now is known, so it can be put back
            if st and st.state != STATE_UNAVAILABLE and st.attributes.get("volume_level") is not None:
                self._volumes.setdefault(p, st.attributes["volume_level"])
                players.append(p)
        if players:
            await self._no_longer_than(8, [
                self._call("media_player", "volume_set", {"entity_id": p, "volume_level": float(self.opts[CONF_VOLUME])}) for p in players])
        await self._no_longer_than(ALEXA_WAIT, [
            self._call("notify", "send_message", {"entity_id": t, "message": message}) if t.startswith("notify.")
            else self._call("notify", t, {"message": message, "data": {"type": "announce"}})
            for t in targets])
        self._restore_volumes_later()

    async def _no_longer_than(self, seconds: float, calls: list) -> None:
        """Run calls together. Amazon can be slow with several devices: past the limit they finish in the background."""
        await asyncio.wait([self.hass.async_create_background_task(c, "stormkeep_alexa") for c in calls], timeout=seconds)

    def _restore_volumes_later(self) -> None:
        if self._restore_vol:
            self._restore_vol.cancel()
        self._restore_vol = self.hass.loop.call_later(90, self._restore_volumes)

    def _restore_volumes(self) -> None:
        vols, self._volumes = self._volumes, {}
        for ent, v in vols.items():
            self.hass.async_create_task(self._call("media_player", "volume_set", {"entity_id": ent, "volume_level": v}))

    # ------------------------------------------------------------ phones
    def _phones(self) -> list[str]:
        if not self.channels["phones"]:
            return []
        have = self.hass.services.async_services().get("notify", {})
        return [p for p in (self.opts[CONF_PHONES] or []) if p in have]

    async def _push(self, title: str, message: str, critical: bool, tag: str, urgent: bool = False) -> None:
        url = (self.opts.get(CONF_OPEN_DASHBOARD) or "").strip()
        for svc in self._phones():
            data: dict[str, Any] = {"tag": tag, "group": "stormkeep"}
            if url:
                data["url"] = url
                data["clickAction"] = url
            if critical:
                data.update({
                    # iPhone: sounds even on silent and Do Not Disturb
                    "push": {"sound": {"name": "default", "critical": 1, "volume": 1.0}, "interruption-level": "critical"},
                    # Android: uses the alarm volume, like an alarm clock
                    "ttl": 0, "priority": "high", "channel": "alarm_stream",
                })
            elif urgent:
                data.update({"push": {"interruption-level": "time-sensitive"}, "ttl": 0, "priority": "high"})
            await self._call("notify", svc, {"title": title, "message": message, "data": data})

    # ------------------------------------------------------------ lights
    async def _lights_alarm(self, a: dict, test: bool = False) -> None:
        """Flash the lights in this alert's color. A real tornado warning then keeps them lit until silenced or over."""
        kind = light_kind(a)
        if not self.channels["lights"] or kind not in (self.opts[CONF_LIGHT_ALERTS] or []):
            return
        hold = kind == "tornado" and not test
        if self._lights_hold and not hold:
            return   # never take the lights away from a tornado warning
        lights = [l for l in (self.opts[CONF_LIGHTS] or []) if self.hass.states.get(l)]
        if not lights:
            return
        # stop earlier flashing first, so it can't put the lights back in the middle of this one
        if self._flash_task and not self._flash_task.done():
            self._flash_task.cancel()
        for l in lights:
            if l in self.saved_lights:
                continue   # still lit by an earlier alert: keep how it was before that
            st = self.hass.states.get(l)
            at = st.attributes
            keep = {"state": st.state, "brightness": at.get("brightness"), "color_mode": at.get("color_mode")}
            for k in ("color_temp_kelvin", "rgb_color", "hs_color", "xy_color", "rgbw_color", "rgbww_color"):
                if at.get(k) is not None:
                    keep[k] = list(at[k]) if isinstance(at[k], (list, tuple)) else at[k]
            self.saved_lights[l] = keep
        self._lights_hold = hold
        # written straight away, so a restart during the warning can still put the lights back
        await self._store.async_save(self._data())
        color = list({**LIGHT_COLORS, **(self.opts[CONF_LIGHT_COLORS] or {})}[kind])
        self._flash_task = self.hass.async_create_background_task(self._flash(lights, color, hold), "stormkeep_flash")

    async def _flash(self, lights: list[str], color: list[int], hold: bool) -> None:
        on = {"entity_id": lights, "rgb_color": color, "brightness": 255, "transition": 0}
        try:
            for i in range(int(self.opts[CONF_FLASH_SECONDS])):
                if i % 2 == 0:
                    await self._call("light", "turn_on", on)
                else:
                    await self._call("light", "turn_off", {"entity_id": lights, "transition": 0})
                await asyncio.sleep(1)
            if hold:
                await self._call("light", "turn_on", on)   # then stay lit until silenced or the warning ends
            else:
                await self._put_lights_back()
        except asyncio.CancelledError:
            pass

    async def _finish_flash(self) -> None:
        """Put the lights back if a restart cut the flashing short, once they are available again."""
        if not self.saved_lights or self._lights_hold or (self._flash_task and not self._flash_task.done()):
            return
        self._lights_wait += 1
        states = [self.hass.states.get(l) for l in self.saved_lights]
        if self._lights_wait < 5 and not all(st and st.state != STATE_UNAVAILABLE for st in states):
            return
        await self._restore_lights()

    async def _restore_lights(self) -> None:
        if self._flash_task and not self._flash_task.done():
            self._flash_task.cancel()
        self._flash_task = None
        self._lights_hold = False
        await self._put_lights_back()

    async def _put_lights_back(self) -> None:
        if not self.saved_lights:
            return
        for ent, k in list(self.saved_lights.items()):
            if k.get("state") != "on":
                await self._call("light", "turn_off", {"entity_id": ent})
            else:
                data: dict[str, Any] = {"entity_id": ent}
                if k.get("brightness") is not None:
                    data["brightness"] = k["brightness"]
                if k.get("color_mode") == "color_temp" and k.get("color_temp_kelvin"):
                    data["color_temp_kelvin"] = k["color_temp_kelvin"]
                else:
                    for c in ("rgbww_color", "rgbw_color", "rgb_color", "hs_color", "xy_color"):
                        if k.get(c) is not None:
                            data[c] = k[c]
                            break
                await self._call("light", "turn_on", data)
            self.saved_lights.pop(ent, None)
        self._lights_wait = 0
        self._save()

    # ------------------------------------------------------------ helpers
    def _fire(self, data: dict) -> None:
        self.hass.bus.async_fire(EVENT_ALERT, data)

    async def _call(self, domain: str, service: str, data: dict) -> bool:
        try:
            await self.hass.services.async_call(domain, service, data, blocking=True)
            return True
        except Exception as err:  # noqa: BLE001 - one broken speaker or phone must not stop the rest
            _LOGGER.warning("Stormkeep: %s.%s failed: %s", domain, service, err)
            return False

    async def async_stop(self) -> None:
        # saving the settings reloads Stormkeep: write now, so the reloaded alarm knows about a Silence pressed a moment ago
        await self._store.async_save(self._data())
        if self._flash_task and not self._flash_task.done():
            self._flash_task.cancel()
        if self._restore_vol:
            self._restore_vol.cancel()
