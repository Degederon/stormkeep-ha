<div align="center">

<img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/icon.png" alt="Stormkeep icon" width="96">

# Stormkeep

**Severe weather and emergency alarm for your whole house: tornadoes, hurricanes, floods, storms and more.**

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/docs/faq/custom_repositories)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2024.11%2B-41BDF5.svg?logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![Version](https://img.shields.io/badge/version-1.0.0-6E56CF.svg)](CHANGELOG.md)
[![Languages](https://img.shields.io/badge/languages-Python%20%7C%20JavaScript-2EA043.svg)](#)
[![License](https://img.shields.io/badge/License-Free%20for%20personal%20use-yellow.svg)](LICENSE)

</div>

Stormkeep watches every National Weather Service warning and watch for your home, plus live radar, and makes sure the whole house hears about it. It covers tornadoes, severe thunderstorms, hurricanes and tropical storms, storm surge, flash floods and floods, winter storms, extreme wind, and emergency alerts such as evacuations, shelter in place and hazardous materials.

How loud it gets depends on how dangerous the alert is:
- **Tornado or extreme wind warning for your home:** a siren on your speakers, the warning read aloud, critical alerts to your phones that ring even on silent, and your lights flash red.
- **Any other warning for your home:** a chime, the warning read aloud, and urgent phone alerts.
- **Watches and storms nearby:** a phone notice, with how far away the storm is and when it could reach you.

It matches the look of [HouseCall](https://github.com/Degederon/HouseCall), [Glass Message Board](https://github.com/Degederon/GlassMessageBoard) and [Grand Marquee](https://github.com/Degederon/grand-marquee).

> **Safety notice:** Stormkeep is not an official warning service and is not made or endorsed by the National Weather Service. Alerts can be late or missed if the internet, a data source, a device or Home Assistant fails. Always keep a second way to get warnings, such as a NOAA Weather Radio or the emergency alerts on your phone.

## What it does

| | |
|---|---|
| 🌪️ **Tornado or extreme wind warning for home** | Siren, then the warning read aloud on your speakers. Critical phone alerts. Lights flash red, then stay red until you press **Silence** or the warning ends. |
| ⚠️ **Every other warning for home** | Severe thunderstorm, hurricane, tropical storm, storm surge, flash flood, flood, blizzard, ice storm, snow squall, dust storm, fire, tsunami, and emergency alerts like evacuation, shelter in place and hazardous materials: a chime and the warning read aloud, plus urgent phone alerts. |
| 📍 **Storms nearby** | A tornado or severe storm warning within your warning distance, or heading your way within the hour, with *when it could reach you*. |
| 👁️ **Watches** | Tornado, severe thunderstorm, hurricane, tropical storm, storm surge and flood watches: a phone notice, and spoken if you want. |
| 🌀 **Radar rotation** | A heads-up when radar sees a rotating storm near home, often before a warning is issued. |
| ✅ **All clear** | Spoken and sent to phones when the warning for your home ends. Your lights go back to how they were. |
| 🗺️ **Map card** | Live radar loop, warning areas and your home, in the glass style. |
| 📺 **Sidebar app** | The full Stormkeep map, with forecast paths and a map key, in the Home Assistant sidebar. |

<div align="center"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/card-tornado-warning.png" alt="Stormkeep card during a tornado warning" width="420"></div>

## Features

- **Straight from the source:** warnings from the **National Weather Service**, radar and rotation from **Iowa State University**. Checked every minute. No accounts, keys or paid services.
- **No repeats:** each warning sounds once, even if Home Assistant restarts. Updates to the same warning don't set it off again. A worse warning always sounds.
- **Repeat until heard:** a tornado warning for home repeats every few minutes (you choose) until someone presses **Silence**.
- **Critical phone alerts:** on iPhone they sound through silent and Do Not Disturb; on Android they use the alarm volume.
- **Lights put back:** each light's color and brightness is saved before it flashes, and restored afterwards, even after a restart.
- **Volume put back:** speakers are turned up for the alarm, then returned to their earlier volume.
- **Made for automations:** sensors for every kind of alert, a storm arrival time, and a `stormkeep_alert` event.
- **No YAML:** everything is set up from the Home Assistant screens.

## Install

### 1. The integration (alarms, sensors and the map card)

1. In Home Assistant, open **HACS**.
2. Click the **⋮** menu in the top right, then **Custom repositories**.
3. In **Repository**, paste `https://github.com/Degederon/stormkeep-ha`. In **Type**, choose **Integration**. Click **Add**.
4. Search HACS for **Stormkeep**, open it, and click **Download**, then **Download** again.
5. Restart Home Assistant: **Settings** > **System** > the power icon in the top right > **Restart Home Assistant**.
6. Go to **Settings** > **Devices & services** > **Add integration**, search for **Stormkeep** and click it.
7. **First screen:** your home is already filled in from Home Assistant. Choose your **Warning distance** (15 miles is a good start) and click **Submit**.
8. **Second screen:** pick your **Speakers**, your **Phones** and the **Lights** to flash. Click **Submit**.
9. On the Stormkeep page, click the **Test tornado alarm** button. Everything says **TEST**.

> **iPhone:** to let alerts ring on silent, open the iPhone **Settings** > **Notifications** > **Home Assistant** and turn on **Critical Alerts**.

### 2. The map card

1. Open a dashboard and click the **pencil** (Edit dashboard) in the top right.
2. Click **Add card**, search for **Stormkeep** and click it.
3. Pick a **Map style** and **Map height**, then click **Save**.

### 3. The sidebar app (optional, Home Assistant OS)

1. Go to **Settings** > **Add-ons** > **Add-on Store**.
2. Click the **⋮** menu in the top right, then **Repositories**.
3. Paste `https://github.com/Degederon/stormkeep-ha` and click **Add**, then **Close**.
4. Find **Stormkeep** in the store, click it, then **Install**.
5. Turn on **Show in sidebar**, then click **Start**.
6. Click **Stormkeep** in the sidebar. Accept the safety notice; your home is already set.

## Settings

Open **Settings** > **Devices & services** > **Stormkeep** > **Configure** to change any of these:

| Setting | What it does |
|---|---|
| Warning distance | Warnings this close to home count as nearby (5 to 50 miles). |
| Radar rotation heads-ups | Speak up when radar sees rotation near home, and how far to look. |
| Speakers, Voice | Where alerts are heard, and which text-to-speech voice reads them. |
| Alarm sound | Tornado siren, Emergency Alert System tone, or voice only. |
| Speaker volume | The volume used for alarms. |
| Phones | Phones with the Home Assistant app. |
| Lights, flash time | Lights that flash red for a tornado warning for home, and for how long. |
| Repeat | Repeat the tornado alarm every few minutes until silenced (0 = never). |
| Announce watches | Also speak watches, not just send them to phones. |
| Open this dashboard | Where a phone alert takes you when tapped. |

## Use Stormkeep in automations

| Entity | What it tells you |
|---|---|
| `sensor.stormkeep_status` | `all_clear`, `watch`, `nearby`, `warning`, `tornado_warning` or `tornado_emergency`, with every alert in its attributes |
| `binary_sensor.stormkeep_tornado_warning` | On during a tornado warning for your home |
| `binary_sensor.stormkeep_warning_at_home` | On during any warning for your home |
| `binary_sensor.stormkeep_storm_nearby` | On when a warned storm is near or heading your way |
| `binary_sensor.stormkeep_tornado_watch` | On during a tornado watch for your area |
| `sensor.stormkeep_storm_arrival` | When the storm could reach your area |
| `sensor.stormkeep_nearest_radar_rotation` | Miles to the nearest radar rotation |
| `binary_sensor.stormkeep_weather_data` | Off if the Weather Service can't be reached |
| `switch.stormkeep_alarms` | Turn Stormkeep's speakers, phone alerts and lights off and on |
| `button.stormkeep_silence` | Stop the alarm and put the lights back |

Every alert also fires a `stormkeep_alert` event. Example: light the way to your safe room during a tornado warning.

```yaml
automation:
  - alias: Tornado warning - light the way to the safe room
    triggers:
      - trigger: state
        entity_id: binary_sensor.stormkeep_tornado_warning
        to: "on"
    actions:
      - action: light.turn_on
        target:
          entity_id: light.hallway
        data:
          brightness_pct: 100
```

Actions: `stormkeep.test` (with `kind`: `tornado_warning`, `nearby`, `watch`, `rotation` or `all_clear`) and `stormkeep.silence`.

## Privacy

Stormkeep has no accounts, ads or tracking. Your home location stays in Home Assistant. Stormkeep sends your home's coordinates to the National Weather Service to check for warnings; the map card and sidebar app load map pictures from Esri, the U.S. Geological Survey and Iowa State University. Nothing is sent to the author.

## License

Free for personal use, [all rights reserved](LICENSE) © 2026 Jay Appell (Degederon)
