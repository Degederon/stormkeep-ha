"""Constants for Stormkeep."""

DOMAIN = "stormkeep"
VERSION = "1.1.0-beta.2"
NAME = "Stormkeep"

# frontend
CARD_FILENAME = "stormkeep-card.js"
STATIC_URL = "/stormkeep_static"
CARD_URL = f"{STATIC_URL}/{CARD_FILENAME}"

# options
CONF_RADIUS = "radius"                 # miles: warnings this close count as "nearby"
CONF_ROT_ENABLED = "rotation"          # radar rotation heads-ups
CONF_ROT_RADIUS = "rotation_radius"    # miles
CONF_SPEAKERS = "speakers"             # media_player entity ids
CONF_TTS = "tts_entity"                # tts.* entity id
CONF_ALEXA = "alexa"                   # Alexa devices: notify.* entity ids, or alexa_media_* notify service names
CONF_VOLUME = "volume"                 # 0.1 .. 1.0
CONF_SOUND = "sound"                   # siren | eas | none
CONF_PHONES = "phones"                 # notify service names (mobile_app_*), without "notify."
CONF_LIGHTS = "lights"                 # light entity ids
CONF_FLASH_SECONDS = "flash_seconds"
CONF_LIGHT_ALERTS = "light_alerts"     # which kinds of alert (LIGHT_KINDS) use the lights
CONF_LIGHT_COLORS = "light_colors"     # kind -> [r, g, b]
CONF_REPEAT = "repeat_minutes"         # repeat the tornado alarm while it lasts (0 = never)
CONF_SPEAK_WATCHES = "speak_watches"
CONF_OPEN_DASHBOARD = "open_dashboard"  # path opened when a phone notification is tapped

# kinds of alert for the lights, each with its usual color
LIGHT_COLORS = {
    "tornado": [255, 0, 0],
    "storm": [255, 110, 0],
    "flood": [0, 80, 255],
    "hurricane": [160, 0, 255],
    "winter": [0, 220, 255],
    "emergency": [255, 0, 150],
    "watch": [255, 200, 0],
}
LIGHT_KINDS = list(LIGHT_COLORS)

DEFAULTS = {
    CONF_RADIUS: 15,
    CONF_ROT_ENABLED: True,
    CONF_ROT_RADIUS: 30,
    CONF_SPEAKERS: [],
    CONF_TTS: None,
    CONF_ALEXA: [],
    CONF_VOLUME: 0.9,
    CONF_SOUND: "siren",
    CONF_PHONES: [],
    CONF_LIGHTS: [],
    CONF_FLASH_SECONDS: 30,
    CONF_LIGHT_ALERTS: ["tornado"],
    CONF_LIGHT_COLORS: LIGHT_COLORS,
    CONF_REPEAT: 5,
    CONF_SPEAK_WATCHES: True,
    CONF_OPEN_DASHBOARD: "",
}
CHANNELS = ["speakers", "alexa", "phones", "lights"]  # each has its own on/off switch
SOUNDS = ["siren", "eas", "none"]

# status, from calm to worst
STATUS_CLEAR = "all_clear"
STATUS_WATCH = "watch"
STATUS_NEARBY = "nearby"
STATUS_WARNING = "warning"
STATUS_TORNADO = "tornado_warning"
STATUS_EMERGENCY = "tornado_emergency"
STATUS_ORDER = [STATUS_CLEAR, STATUS_WATCH, STATUS_NEARBY, STATUS_WARNING, STATUS_TORNADO, STATUS_EMERGENCY]

# data sources (free, public, no keys)
NWS = "https://api.weather.gov"
IEM_CELLS = "https://mesonet.agron.iastate.edu/geojson/nexrad_attr.geojson"
USER_AGENT = f"Stormkeep-HA/{VERSION} (+https://github.com/Degederon/stormkeep-ha)"

UPDATE_SECONDS = 60
ROTATION_SECONDS = 120

EVENT_ALERT = "stormkeep_alert"
SIGNAL_SILENCED = "stormkeep_silenced"
