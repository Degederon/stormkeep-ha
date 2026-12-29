"""Pure weather logic for Stormkeep (no Home Assistant imports, so it can be tested on its own).

Same rules as the Stormkeep Windows app: which warnings count, how close a storm is, when it should
arrive, and which radar rotation is worth saying out loud.
"""

from __future__ import annotations

import math
import re
from datetime import datetime, timedelta, timezone
from typing import Any

from .const import (
    STATUS_CLEAR,
    STATUS_EMERGENCY,
    STATUS_NEARBY,
    STATUS_ORDER,
    STATUS_TORNADO,
    STATUS_WARNING,
    STATUS_WATCH,
)

R_MI = 3958.8

# warnings that have storm polygons and can be "nearby"
POLYGON_WARNINGS = [
    "Tornado Warning",
    "Severe Thunderstorm Warning",
    "Flash Flood Warning",
    "Extreme Wind Warning",
    "Special Marine Warning",
]
TORNADO_LIKE = {"Tornado Warning", "Extreme Wind Warning"}
WATCHES = {"Tornado Watch", "Severe Thunderstorm Watch", "Hurricane Watch", "Tropical Storm Watch", "Storm Surge Watch", "Flood Watch"}
HOME_WARNINGS = {
    "Severe Thunderstorm Warning", "Flash Flood Warning", "Hurricane Warning", "Tropical Storm Warning",
    "Storm Surge Warning", "Flood Warning", "Blizzard Warning", "Ice Storm Warning", "Dust Storm Warning",
    "Snow Squall Warning", "Tsunami Warning", "Fire Warning", "Evacuation Immediate", "Shelter In Place Warning",
    "Civil Danger Warning", "Nuclear Power Plant Warning", "Hazardous Materials Warning", "Law Enforcement Warning",
    "Earthquake Warning", "Volcano Warning",
}


# ----------------------------------------------------------------- geometry
def dist(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Miles between two (lat, lon) points."""
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R_MI * math.asin(min(1.0, math.sqrt(h)))


def bearing(a: tuple[float, float], b: tuple[float, float]) -> float:
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dl = math.radians(b[1] - a[1])
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360


def dest(p: tuple[float, float], brg: float, miles: float) -> tuple[float, float]:
    d = miles / R_MI
    t = math.radians(brg)
    p1, l1 = math.radians(p[0]), math.radians(p[1])
    p2 = math.asin(math.sin(p1) * math.cos(d) + math.cos(p1) * math.sin(d) * math.cos(t))
    l2 = l1 + math.atan2(math.sin(t) * math.sin(d) * math.cos(p1), math.cos(d) - math.sin(p1) * math.sin(p2))
    return (math.degrees(p2), (math.degrees(l2) + 540) % 360 - 180)


COMPASS = ["north", "north-northeast", "northeast", "east-northeast", "east", "east-southeast", "southeast",
           "south-southeast", "south", "south-southwest", "southwest", "west-southwest", "west", "west-northwest",
           "northwest", "north-northwest"]
COMPASS_SHORT = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]


def compass(deg: float, short: bool = False) -> str:
    return (COMPASS_SHORT if short else COMPASS)[int((deg % 360) / 22.5 + 0.5) % 16]


def _polys(geom: dict | None) -> list:
    if not geom:
        return []
    if geom.get("type") == "Polygon":
        return [geom["coordinates"]]
    if geom.get("type") == "MultiPolygon":
        return geom["coordinates"]
    return []


def _in_ring(pt: tuple[float, float], ring: list) -> bool:
    x, y = pt
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def in_geom(geom: dict | None, lat: float, lon: float) -> bool:
    return any(_in_ring((lon, lat), p[0]) and not any(_in_ring((lon, lat), h) for h in p[1:]) for p in _polys(geom))


def geom_dist(geom: dict | None, lat: float, lon: float) -> float:
    best = math.inf
    for p in _polys(geom):
        for x, y in p[0]:
            best = min(best, dist((lat, lon), (y, x)))
    return best


# ----------------------------------------------------------------- storm motion
_MOTION = re.compile(r"^(.+?)\.\.\.[^.]*\.\.\.(\d+)DEG\.\.\.(\d+)KT\.\.\.(.+)$")


def parse_motion(props: dict) -> dict | None:
    """NWS storm motion, e.g. "2025-03-04T11:00:00-00:00...storm...269DEG...43KT...32.58,-97.43"."""
    v = (props.get("parameters") or {}).get("eventMotionDescription")
    s = v[0] if isinstance(v, list) and v else v
    if not s:
        return None
    m = _MOTION.match(str(s))
    if not m:
        return None
    pts = []
    for tok in m.group(4).split():
        try:
            la, lo = (float(x) for x in tok.split(","))
            pts.append((la, lo))
        except ValueError:
            continue
    if not pts:
        return None
    try:
        t = datetime.fromisoformat(m.group(1).replace("Z", "+00:00"))
    except ValueError:
        return None
    frm, kt = int(m.group(2)), int(m.group(3))
    return {"time": t, "from": frm, "to": (frm + 180) % 360, "kt": kt, "mph": kt * 1.15078, "pts": pts}


def now_positions(mot: dict, now: datetime) -> list[tuple[float, float]]:
    hrs = max(0.0, min(2.0, (now - mot["time"]).total_seconds() / 3600))
    return [dest(p, mot["to"], mot["mph"] * hrs) for p in mot["pts"]]


def approach(pts: list, mot: dict, lat: float, lon: float, radius: float, horizon: int = 180) -> dict:
    """Closest pass to a place, and the minutes until the storm comes within `radius` miles."""
    best = {"mi": math.inf, "min": 0, "enter": None}
    for p in pts:
        bm, enter = {"mi": math.inf, "min": 0}, None
        for t in range(horizon + 1):
            d = dist(dest(p, mot["to"], mot["mph"] * t / 60), (lat, lon))
            if d < bm["mi"]:
                bm = {"mi": d, "min": t}
            if d <= radius and enter is None:
                enter = t
        if bm["mi"] < best["mi"]:
            best = {**bm, "enter": enter}
    return best


# ----------------------------------------------------------------- alerts
def vtec_key(props: dict) -> str:
    """A key that stays the same while the Weather Service updates the same warning (so updates are not new alarms)."""
    v = (props.get("parameters") or {}).get("VTEC") or []
    for s in v:
        m = re.match(r"/O\.\w+\.(\w{4})\.(\w\w)\.(\w)\.(\d{4})\.", s)
        if m:
            return ".".join(m.groups())
    return props.get("id") or props.get("@id") or ""


def is_ending(props: dict) -> bool:
    v = (props.get("parameters") or {}).get("VTEC") or []
    return any(re.match(r"/O\.(CAN|EXP)\.", s) for s in v) or props.get("messageType") == "Cancel"


def is_emergency(props: dict) -> bool:
    p = props.get("parameters") or {}
    threat = " ".join(p.get("tornadoDamageThreat") or []).upper()
    text = f"{props.get('headline') or ''} {props.get('description') or ''}".upper()
    return "CATASTROPHIC" in threat or "TORNADO EMERGENCY" in text


def summarize(feature: dict, lat: float, lon: float, radius: float, now: datetime, at_home: bool) -> dict:
    p = feature.get("properties") or {}
    geom = feature.get("geometry")
    d = 0.0 if at_home else geom_dist(geom, lat, lon)
    item: dict[str, Any] = {
        "key": vtec_key(p),
        "id": p.get("id") or feature.get("id"),
        "event": p.get("event") or "Alert",
        "headline": p.get("headline") or p.get("event") or "",
        "area": p.get("areaDesc") or "",
        "sender": p.get("senderName") or "",
        "expires": p.get("ends") or p.get("expires"),
        "at_home": at_home,
        "distance_mi": round(d, 1) if math.isfinite(d) else None,
        "emergency": is_emergency(p),
        "ending": is_ending(p),
    }
    mot = parse_motion(p)
    if mot:
        pts = now_positions(mot, now)
        a = approach(pts, mot, lat, lon, radius)
        item["moving"] = "nearly stationary" if mot["mph"] < 5 else f"moving {compass(mot['to'])} at {round(mot['mph'])} mph"
        item["storm_distance_mi"] = round(min(dist(q, (lat, lon)) for q in pts), 1)
        item["storm_direction"] = compass(bearing((lat, lon), pts[0]))
        item["closest_mi"] = round(a["mi"], 1)
        if a["enter"] is not None and a["enter"] > 0:
            item["arrival"] = (now + timedelta(minutes=a["enter"])).isoformat()
            item["arrival_min"] = a["enter"]
        elif a["mi"] <= radius:
            item["arrival"] = now.isoformat()
        item["closest_time"] = (now + timedelta(minutes=a["min"])).isoformat()
    return item


def level_of(item: dict) -> str:
    ev = item["event"]
    if item["at_home"]:
        if ev in TORNADO_LIKE:
            return STATUS_EMERGENCY if item.get("emergency") else STATUS_TORNADO
        if ev in HOME_WARNINGS or ev.endswith("Warning"):
            return STATUS_WARNING
        if ev in WATCHES:
            return STATUS_WATCH
        return STATUS_CLEAR
    if ev in TORNADO_LIKE or ev == "Severe Thunderstorm Warning":
        return STATUS_NEARBY
    return STATUS_CLEAR


FLOOD_LIKE = ("Flood", "Storm Surge", "Tsunami")
HURRICANE_LIKE = ("Hurricane", "Tropical Storm", "Typhoon")
WINTER_LIKE = ("Winter", "Blizzard", "Ice Storm", "Snow", "Freez", "Freeze", "Cold", "Wind Chill", "Avalanche")
EMERGENCY_LIKE = ("Evacuation", "Shelter", "Civil", "Nuclear", "Radiological", "Hazardous Materials", "Law Enforcement",
                  "Earthquake", "Volcano", "Fire Warning")


def light_kind(item: dict) -> str | None:
    """Which light color an alert uses, or None if it never uses the lights (storms that are only nearby)."""
    lvl, ev = item["level"], item["event"]
    if lvl in (STATUS_TORNADO, STATUS_EMERGENCY):
        return "tornado"
    if lvl == STATUS_WATCH:
        return "watch"
    if lvl != STATUS_WARNING:
        return None
    for kind, words in (("flood", FLOOD_LIKE), ("hurricane", HURRICANE_LIKE), ("winter", WINTER_LIKE), ("emergency", EMERGENCY_LIKE)):
        if any(w in ev for w in words):
            return kind
    return "storm"


def evaluate(home_features: list, area_features: list, lat: float, lon: float, radius: float, now: datetime | None = None) -> dict:
    """Combine alerts covering home with polygon warnings nearby."""
    now = now or datetime.now(timezone.utc)
    items: dict[str, dict] = {}
    for f in home_features:
        p = f.get("properties") or {}
        if p.get("status", "Actual") != "Actual":
            continue
        it = summarize(f, lat, lon, radius, now, at_home=True)
        if it["ending"]:
            continue
        it["level"] = level_of(it)
        items[it["key"]] = it
    for f in area_features:
        p = f.get("properties") or {}
        if p.get("status", "Actual") != "Actual" or not f.get("geometry"):
            continue
        key = vtec_key(p)
        if key in items:
            continue
        home = in_geom(f["geometry"], lat, lon)
        it = summarize(f, lat, lon, radius, now, at_home=home)
        if it["ending"]:
            continue
        if not home and (it["distance_mi"] is None or it["distance_mi"] > radius):
            # still count a storm whose path brings it within the warning distance in the next hour
            if it.get("arrival_min") is None or it["arrival_min"] > 60:
                continue
        it["level"] = level_of(it)
        if it["level"] != STATUS_CLEAR:
            items[key] = it
    alerts = sorted(items.values(), key=lambda a: (-STATUS_ORDER.index(a["level"]), a.get("distance_mi") or 0))
    alerts = [a for a in alerts if a["level"] != STATUS_CLEAR] + [a for a in alerts if a["level"] == STATUS_CLEAR]
    status = alerts[0]["level"] if alerts else STATUS_CLEAR
    top = alerts[0] if alerts and status != STATUS_CLEAR else None
    arrivals = [a["arrival"] for a in alerts if a.get("arrival") and a["level"] in (STATUS_NEARBY, STATUS_TORNADO, STATUS_EMERGENCY, STATUS_WARNING)]
    return {
        "status": status,
        "headline": top["headline"] if top else "No warnings for home",
        "alerts": alerts,
        "arrival": min(arrivals) if arrivals else None,
    }


# ----------------------------------------------------------------- spoken text
def _clock(iso: str | None, tz, now: datetime | None = None) -> str:
    """'3:15 PM', 'tomorrow at 3:15 PM' or 'Monday at 3:15 PM'."""
    if not iso:
        return ""
    t = datetime.fromisoformat(iso).astimezone(tz)
    hm = t.strftime("%I:%M %p").lstrip("0")
    today = (now or datetime.now(timezone.utc)).astimezone(tz).date()
    days = (t.date() - today).days
    if days == 1:
        return f"tomorrow at {hm}"
    if days > 1:
        return f"{t.strftime('%A')} at {hm}"
    return hm


SHELTER = "Take shelter now in a basement or an interior room on the lowest floor, away from windows."
# what to do, for each kind of warning or watch (the National Weather Service's own safety advice, shortened)
ADVICE = {
    "Tornado Warning": SHELTER,
    "Extreme Wind Warning": "Take shelter now in an interior room on the lowest floor, away from windows. Winds of 115 miles per hour or more are expected.",
    "Severe Thunderstorm Warning": "Damaging wind and large hail are possible. Move indoors and away from windows.",
    "Hurricane Warning": "Hurricane conditions are expected. Finish preparations and follow evacuation orders from local officials.",
    "Tropical Storm Warning": "Tropical storm winds are expected. Finish preparations, secure outdoor objects and stay indoors.",
    "Storm Surge Warning": "Life-threatening flooding from rising ocean water is expected. Leave if told to evacuate.",
    "Flash Flood Warning": "Move to higher ground now. Never drive or walk through flooded roads.",
    "Flood Warning": "Flooding is happening or about to happen. Avoid flooded areas and never drive through water on the road.",
    "Blizzard Warning": "Heavy snow and strong winds will make travel dangerous. Stay off the roads.",
    "Ice Storm Warning": "Ice will make travel dangerous and may bring down trees and power lines. Stay off the roads.",
    "Snow Squall Warning": "A sudden burst of heavy snow and near zero visibility is coming. Avoid travel.",
    "Dust Storm Warning": "Visibility will drop suddenly. If driving, pull off the road, turn off your lights and keep your foot off the brake.",
    "Tsunami Warning": "Move to high ground or inland right away, and stay there until officials say it is safe.",
    "Fire Warning": "A fire is spreading. Be ready to leave right away, and follow directions from local officials.",
    "Evacuation Immediate": "Leave now. Follow directions from local officials.",
    "Shelter In Place Warning": "Stay indoors. Close windows and doors, and turn off fans and air conditioning that bring in outside air.",
    "Hazardous Materials Warning": "Follow directions from local officials. Stay indoors with windows closed unless told to leave.",
    "Civil Danger Warning": "Follow directions from local officials.",
    "Law Enforcement Warning": "Follow directions from local officials.",
    "Nuclear Power Plant Warning": "Follow directions from local officials.",
    "Earthquake Warning": "Drop, cover and hold on.",
    "Volcano Warning": "Follow directions from local officials.",
    "Tornado Watch": "Tornadoes are possible. Know where you would take shelter, and keep watching for warnings.",
    "Severe Thunderstorm Watch": "Severe storms are possible. Keep watching for warnings.",
    "Hurricane Watch": "Hurricane conditions are possible. Get your preparations and evacuation plan ready.",
    "Tropical Storm Watch": "Tropical storm conditions are possible. Get your preparations ready.",
    "Storm Surge Watch": "Life-threatening flooding from rising ocean water is possible. Be ready to evacuate.",
    "Flood Watch": "Flooding is possible. Be ready to move to higher ground.",
}


def say_alert(item: dict, tz, test: bool = False) -> str:
    pre = "Test. This is only a test. " if test else ""
    ev = item["event"]
    lvl = item["level"]
    if lvl == STATUS_EMERGENCY:
        s = f"{pre}Tornado emergency for your home. A large, destructive tornado is confirmed. Take shelter now in a basement or an interior room on the lowest floor."
    elif lvl == STATUS_TORNADO:
        s = f"{pre}{ev} for your home. {ADVICE.get(ev, SHELTER)}"
    elif lvl == STATUS_WARNING:
        s = f"{pre}{ev} for your home." + (f" {ADVICE[ev]}" if ev in ADVICE else "")
    elif lvl == STATUS_NEARBY:
        s = f"{pre}{ev} near your home"
        if item.get("storm_distance_mi") is not None:
            s += f". The storm is {round(item['storm_distance_mi'])} miles {item.get('storm_direction', '')}"
        if item.get("moving"):
            s += f", {item['moving'].replace(' mph', ' miles per hour')}"
        s += "."
    elif lvl == STATUS_WATCH:
        s = f"{pre}A {ev} is in effect for your area. {ADVICE.get(ev, 'Keep watching for warnings.')}"
    else:
        s = f"{pre}{item['headline']}"
    if item.get("arrival") and lvl in (STATUS_NEARBY, STATUS_TORNADO, STATUS_WARNING):
        s += f" It could reach your area around {_clock(item['arrival'], tz)}."
    if item.get("expires") and lvl in (STATUS_TORNADO, STATUS_EMERGENCY, STATUS_WARNING, STATUS_WATCH):
        s += f" In effect until {_clock(item['expires'], tz)}."
    return s


# ----------------------------------------------------------------- radar rotation (Iowa Environmental Mesonet)
def rotation_cells(geo: dict, lat: float, lon: float, radius: float) -> list[dict]:
    out = []
    for f in geo.get("features") or []:
        p = f.get("properties") or {}
        tvs = str(p.get("tvs") or "NONE").upper() not in ("NONE", "", "0")
        try:
            meso = int(p.get("meso")) if str(p.get("meso") or "NONE").upper() not in ("NONE", "") else 0
        except ValueError:
            meso = 0
        if not tvs and meso < 5:
            continue
        lo, la = f["geometry"]["coordinates"][:2]
        d = dist((lat, lon), (la, lo))
        if d > radius:
            continue
        drct, sknt = float(p.get("drct") or 0), float(p.get("sknt") or 0)
        mph = sknt * 1.15078
        to = (drct + 180) % 360
        cell = {"lat": la, "lon": lo, "distance_mi": round(d, 1), "direction": compass(bearing((lat, lon), (la, lo))),
                "tvs": tvs, "meso": meso, "mph": round(mph), "to": compass(to), "radar": p.get("nexrad"),
                "valid": p.get("valid")}
        # does its path bring it close in the next hour?
        mot = {"to": to, "mph": mph}
        a = approach([(la, lo)], mot, lat, lon, max(5.0, radius / 3), 60)
        cell["approaching"] = mph >= 5 and a["mi"] <= max(5.0, radius / 3) and 0 < a["min"] <= 60 and a["mi"] < d - 2
        out.append(cell)
    out.sort(key=lambda c: (not c["tvs"], c["distance_mi"]))
    return out


def rotation_worth_saying(c: dict, radius: float) -> bool:
    close = max(5.0, radius / 3)
    return (c["tvs"] and c["distance_mi"] <= radius) or c["distance_mi"] <= close or c["approaching"]


def say_rotation(cells: list[dict], test: bool = False) -> str:
    c = cells[0]
    what = "a possible tornado, shown as a tornado vortex signature," if c["tvs"] else "strong rotation"
    motion = "nearly stationary" if c["mph"] < 5 else f"moving {c['to']} at {c['mph']} miles per hour"
    more = ""
    if len(cells) > 1:
        n = len(cells) - 1
        more = f" {'One other area' if n == 1 else f'{n} other areas'} of rotation {'is' if n == 1 else 'are'} also nearby."
    pre = "Test. " if test else ""
    return (f"{pre}Heads up. Radar detects {what} {round(c['distance_mi'])} miles {c['direction']} of home, {motion}.{more} "
            "No warning has been issued yet. Stay alert.")
