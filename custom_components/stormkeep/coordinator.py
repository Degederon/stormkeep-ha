"""Fetches warnings from the National Weather Service and radar rotation from Iowa State, once a minute."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Any

import aiohttp
from yarl import URL

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_RADIUS,
    CONF_ROT_ENABLED,
    CONF_ROT_RADIUS,
    DEFAULTS,
    DOMAIN,
    IEM_CELLS,
    NWS,
    ROTATION_SECONDS,
    UPDATE_SECONDS,
    USER_AGENT,
)
from .logic import POLYGON_WARNINGS, evaluate, rotation_cells, vtec_key

_LOGGER = logging.getLogger(__name__)
STALE_AFTER = timedelta(minutes=10)


class StormkeepCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=UPDATE_SECONDS),
            config_entry=entry,
        )
        self.entry = entry
        self.alarm = None  # set by __init__.py
        self._rot_at: datetime | None = None
        self._rotation: list[dict] = []
        self._last_good: datetime | None = None
        self.failures = 0
        self.shapes: list[dict] = []

    @property
    def opts(self) -> dict[str, Any]:
        return {**DEFAULTS, **self.entry.data, **self.entry.options}

    async def _get(self, url: str) -> dict:
        session = async_get_clientsession(self.hass)
        headers = {"User-Agent": USER_AGENT, "Accept": "application/geo+json, application/json"}
        async with session.get(URL(url, encoded=True), headers=headers, timeout=aiohttp.ClientTimeout(total=25)) as r:
            if r.status != 200:
                raise UpdateFailed(f"{url.split('?')[0]} answered {r.status}")
            return await r.json(content_type=None)

    async def _async_update_data(self) -> dict[str, Any]:
        lat, lon = self.hass.config.latitude, self.hass.config.longitude
        o = self.opts
        radius = float(o[CONF_RADIUS])
        now = datetime.now(timezone.utc)
        try:
            home = await self._get(f"{NWS}/alerts/active?point={lat:.4f},{lon:.4f}")
            events = ",".join(e.replace(" ", "%20") for e in POLYGON_WARNINGS)
            area = await self._get(f"{NWS}/alerts/active?status=actual&event={events}")
        except (aiohttp.ClientError, TimeoutError, UpdateFailed) as err:
            self.failures += 1
            # keep showing the last good answer for a while, but say the data is not current
            if self.data and self._last_good and now - self._last_good < STALE_AFTER:
                _LOGGER.warning("Weather Service check failed (%s); keeping the last answer", err)
                return {**self.data, "ok": False, "error": str(err)}
            raise UpdateFailed(f"Could not reach the National Weather Service: {err}") from err

        result = evaluate(home.get("features") or [], area.get("features") or [], lat, lon, radius, now)
        # the warning areas behind those alerts, for the map card (kept out of entity attributes, which would be too big)
        keys = {a["key"] for a in result["alerts"]}
        shapes, seen = [], set()
        for f in (home.get("features") or []) + (area.get("features") or []):
            p = f.get("properties") or {}
            k = vtec_key(p)
            if k in keys and k not in seen and f.get("geometry"):
                seen.add(k)
                shapes.append({"type": "Feature", "geometry": f["geometry"], "properties": {
                    "event": p.get("event"), "headline": p.get("headline"), "areaDesc": p.get("areaDesc"), "ends": p.get("ends") or p.get("expires")}})
        self.shapes = shapes

        # radar rotation every 2 minutes (a failure here never hides the warnings)
        if o[CONF_ROT_ENABLED]:
            if not self._rot_at or now - self._rot_at >= timedelta(seconds=ROTATION_SECONDS):
                try:
                    cells = await self._get(IEM_CELLS)
                    self._rotation = rotation_cells(cells, lat, lon, float(o[CONF_ROT_RADIUS]))
                    self._rot_at = now
                except (aiohttp.ClientError, TimeoutError, UpdateFailed, KeyError, ValueError) as err:
                    _LOGGER.debug("Radar rotation check failed: %s", err)
        else:
            self._rotation = []

        self.failures = 0
        self._last_good = now
        result.update(
            ok=True,
            error=None,
            updated=now.isoformat(),
            lat=lat,
            lon=lon,
            radius=radius,
            rotation_radius=float(o[CONF_ROT_RADIUS]),
            rotation=self._rotation,
        )
        if self.alarm:
            try:
                await self.alarm.async_process(result)
            except Exception:  # noqa: BLE001 - an alarm problem must never stop the warnings from updating
                _LOGGER.exception("Stormkeep alarm failed")
        return result
