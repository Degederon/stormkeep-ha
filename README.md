<div align="center">

<img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/icon.png" alt="Stormkeep icon" width="96">

# Stormkeep

**Severe weather and emergency alarm for your whole house: tornadoes, hurricanes, floods, storms and more.**

*Created by Degederon as a concept weather application. Be sure to post your [comments and feedback](https://github.com/Degederon/stormkeep-ha/issues)!*

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/docs/faq/custom_repositories)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2024.11%2B-41BDF5.svg?logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![Version](https://img.shields.io/badge/version-1.1.0--beta.2-6E56CF.svg)](CHANGELOG.md)
[![Languages](https://img.shields.io/badge/languages-Python%20%7C%20JavaScript-2EA043.svg)](#)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

Stormkeep watches **every National Weather Service warning and watch for your home**, plus live radar, and makes sure the whole house hears about it. Hurricanes, tropical storms, storm surge, tornadoes, severe thunderstorms, flash floods, floods, extreme wind, winter storms, wildfires, tsunamis, and emergency orders like evacuations, shelter in place and hazardous materials.

It speaks each warning on your speakers and Alexa devices with what to do about it, sends it to every phone in the house, and for the most dangerous warnings sounds a siren, rings phones through silent mode and flashes your lights red.

<div align="center"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/sidebar-app.png" alt="The Stormkeep sidebar app during a tornado warning" width="100%"></div>

It matches the look of [HouseCall](https://github.com/Degederon/HouseCall), [Glass Message Board](https://github.com/Degederon/GlassMessageBoard) and [Grand Marquee](https://github.com/Degederon/grand-marquee).

> **Safety notice:** Stormkeep is not an official warning service and is not made or endorsed by the National Weather Service. Alerts can be late or missed if the internet, a data source, a device or Home Assistant fails. Always keep a second way to get warnings, such as a NOAA Weather Radio or the emergency alerts on your phone.

## Every kind of severe weather

The map card names the alert, draws the warning area in the Weather Service's own colors, and shows your home and how far your warning distance reaches.

<table>
<tr>
<td align="center" width="33%"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/card-tornado.png" alt="Tornado warning" width="260"><br><sub><b>Tornado warning</b></sub></td>
<td align="center" width="33%"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/card-hurricane.png" alt="Hurricane and storm surge warnings" width="260"><br><sub><b>Hurricane and storm surge warnings</b></sub></td>
<td align="center" width="33%"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/card-tropical.png" alt="Tropical storm warning and flood watch" width="260"><br><sub><b>Tropical storm warning and flood watch</b></sub></td>
</tr>
<tr>
<td align="center" width="33%"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/card-flood.png" alt="Flash flood warning" width="260"><br><sub><b>Flash flood warning</b></sub></td>
<td align="center" width="33%"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/card-wind.png" alt="Extreme wind warning" width="260"><br><sub><b>Extreme wind warning</b></sub></td>
<td align="center" width="33%"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/card-evac.png" alt="Evacuation order" width="260"><br><sub><b>Evacuation order</b></sub></td>
</tr>
<tr>
<td align="center" width="33%"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/card-nearby.png" alt="Storm heading your way" width="260"><br><sub><b>Storm heading your way</b></sub></td>
<td align="center" width="33%"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/card-watch.png" alt="Tornado watch" width="260"><br><sub><b>Tornado watch</b></sub></td>
<td align="center" width="33%"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/card-clear.png" alt="All clear" width="260"><br><sub><b>All clear</b></sub></td>
</tr>
</table>

## What it covers, and how loud it gets

The more dangerous the alert, the harder Stormkeep works to make sure you hear it.

| Alert | Speakers | Phones | Lights |
|---|---|---|---|
| 🌪️ **Tornado warning**, **tornado emergency**, 💨 **extreme wind warning** for your home | Siren, then the warning read aloud. Repeats every few minutes until someone presses **Silence**. | **Critical alert:** rings through silent and Do Not Disturb | Flash red, then stay red until the warning ends |
| 🌀 **Hurricane**, 🌧️ **tropical storm**, 🌊 **storm surge** warnings for your home | Chime, then the warning and what to do | **Time-sensitive** alert | Optional: flash in their own color |
| ⛈️ **Severe thunderstorm**, 💧 **flash flood**, **flood** warnings for your home | Chime, then the warning and what to do | **Time-sensitive** alert | Optional: flash in their own color |
| ❄️ **Blizzard**, **ice storm**, **snow squall**, 🌫️ **dust storm**, 🔥 **fire**, 🌊 **tsunami** and **earthquake** warnings for your home | Chime, then the warning and what to do | **Time-sensitive** alert | Optional: flash in their own color |
| 🚨 **Evacuation**, **shelter in place**, ☣️ **hazardous materials**, **civil danger** and **law enforcement** alerts for your home | Chime, then the order and what to do | **Time-sensitive** alert | Optional: flash in their own color |
| 📍 **Storm heading your way:** a tornado or severe thunderstorm warning nearby | Chime, distance, direction, speed and *when it could reach you* | **Time-sensitive** alert | |
| 👁️ **Watches:** tornado, severe thunderstorm, hurricane, tropical storm, storm surge and flood | Optional | Notice | Optional: flash in their own color |
| 🔄 **Radar rotation** near home, often before a warning is issued | Chime and heads-up | Notice | |
| ✅ **All clear** when the warning for your home ends | Spoken | Notice | Put back how they were |

## What you'll hear

Every warning comes with the Weather Service's safety advice for that kind of danger. These are real messages from Stormkeep:

| Alert | Spoken on your speakers and sent to your phones |
|---|---|
| Tornado warning | *"Tornado Warning for your home. Take shelter now in a basement or an interior room on the lowest floor, away from windows. It could reach your area around 11:51 AM. In effect until 12:27 PM."* |
| Hurricane warning | *"Hurricane Warning for your home. Hurricane conditions are expected. Finish preparations and follow evacuation orders from local officials. In effect until tomorrow at 11:47 AM."* |
| Storm surge warning | *"Storm Surge Warning for your home. Life-threatening flooding from rising ocean water is expected. Leave if told to evacuate."* |
| Tropical storm warning | *"Tropical Storm Warning for your home. Tropical storm winds are expected. Finish preparations, secure outdoor objects and stay indoors."* |
| Flash flood warning | *"Flash Flood Warning for your home. Move to higher ground now. Never drive or walk through flooded roads."* |
| Extreme wind warning | *"Extreme Wind Warning for your home. Take shelter now in an interior room on the lowest floor, away from windows. Winds of 115 miles per hour or more are expected."* |
| Evacuation order | *"Evacuation Immediate for your home. Leave now. Follow directions from local officials."* |
| Storm heading your way | *"Severe Thunderstorm Warning near your home. The storm is 15 miles west, moving east at 35 miles per hour. It could reach your area around 11:48 AM."* |
| Flood watch | *"A Flood Watch is in effect for your area. Flooding is possible. Be ready to move to higher ground. In effect until Monday at 11:47 AM."* |
| Tornado watch | *"A Tornado Watch is in effect for your area. Tornadoes are possible. Know where you would take shelter, and keep watching for warnings."* |

<table>
<tr>
<td align="center" width="40%"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/phone-alerts.png" alt="Stormkeep alerts on a phone" width="300"><br><sub><b>Alerts on your phones</b> (illustration)</sub></td>
<td>

### On your phones

- **Tornado and extreme wind warnings** are **critical alerts**. On iPhone they ring even on silent and Do Not Disturb. On Android they use the alarm volume.
- **Other warnings** are **time-sensitive**, so they can break through Focus modes.
- **Watches and all clears** arrive as normal notices.
- Tap an alert to open your storm dashboard, if you pick one in the settings.
- Each alert replaces the last one for the same warning, so your lock screen doesn't fill up.

</td>
</tr>
</table>

## Estimated arrival times

Every warned storm comes with the direction and speed it's moving. Stormkeep uses that to work out **when the storm reaches your area, when it's closest to your home and how close it comes, and when it has passed**. It updates the times every minute as the Weather Service updates the warning.

<div align="center"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/arrival-timeline.png" alt="Estimated arrival timeline: warning issued, storm enters your area, closest to home, clears your area" width="100%"></div>

**Where you'll see the times:**
- **Spoken and on your phones:** *"It could reach your area around 2:03 PM."* For a storm that isn't over your home yet: *"The storm is 15 miles west, moving east at 35 miles per hour."*
- **On the map card:** **Storm may reach home 2:03 PM**, right under the alert.
- **As a sensor:** `sensor.stormkeep_storm_arrival` holds the arrival time, so automations can count down to it.
- **In the sidebar app:** forecast paths for every warned storm. Drag the timeline to see where each storm will be, minute by minute. The red part of the slider is the stretch when the storm is within your warning distance.

<div align="center"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/forecast-path.gif" alt="The forecast timeline in the sidebar app moving the storm toward home minute by minute" width="720"><br><sub>The sidebar app's forecast timeline moving a tornado-warned storm past home. <b>CLOSEST</b> marks when and how near each storm passes, and <b>CLEARS</b> marks when it's gone.</sub></div>

> Arrival times are estimates. Storms can turn, speed up or slow down, so take shelter as soon as a warning covers your home, not when the countdown gets close.

## The sidebar app

*Installed from the Add-on Store; see [Install](#3-the-sidebar-app-optional-home-assistant-os).*

The full Stormkeep map, right in the Home Assistant sidebar:
- every active warning in the country, with a radar loop;
- **forecast paths** showing where each storm is heading, **when it's closest to you**, and when it clears;
- a big banner when a warning covers your home;
- a **map key** explaining every color and line.

Your home is already set from Home Assistant.

## Features

- **Straight from the source:** warnings from the **National Weather Service**, radar and rotation from **Iowa State University**. Checked every minute. No accounts, keys or paid services.
- **No repeats:** each warning sounds once, even if Home Assistant restarts. Updates to the same warning don't set it off again. A worse warning always sounds.
- **Repeat until heard:** a tornado warning for home repeats every few minutes (you choose, at most 6 times) until someone presses **Silence**, even if Home Assistant restarts or you save the settings in between.
- **Critical phone alerts:** on iPhone they sound through silent and Do Not Disturb; on Android they use the alarm volume.
- **Alexa speaks too:** Echo devices read each warning in Alexa's own voice.
- **Lights by alert type:** pick which alerts flash the lights, and the color for each.
- **Lights put back:** each light's color and brightness is saved before it flashes, and restored afterwards, even after a restart.
- **Volume put back:** speakers are turned up for the alarm, then returned to their earlier volume.
- **Made for automations:** sensors for every kind of alert, a storm arrival time, and a `stormkeep_alert` event.
- **No YAML:** everything is set up from the Home Assistant screens.

## Install

### 1. The integration (alarms, sensors and the map card)

[![Open Stormkeep in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Degederon&repository=stormkeep-ha&category=integration)

Click the button to open Stormkeep in your HACS and skip to step 4, or:

1. In Home Assistant, open **HACS**.
2. Click the **⋮** menu in the top right, then **Custom repositories**.
3. In **Repository**, paste `https://github.com/Degederon/stormkeep-ha`. In **Type**, choose **Integration**. Click **Add**.
4. Search HACS for **Stormkeep**, open it, and click **Download**, then **Download** again.
5. Restart Home Assistant: **Settings** > **System** > the power icon in the top right > **Restart Home Assistant**.
6. Go to **Settings** > **Devices & services** > **Add integration**, search for **Stormkeep** and click it.
7. **First screen:** your home is already filled in from Home Assistant. Choose your **Warning distance** (15 miles is a good start) and click **Submit**.
8. **Second screen:** pick your **Speakers**, your **Phones** and the **Lights** to flash. Click **Submit**.
9. On the Stormkeep page, click the **Test tornado alarm** button. Everything says **TEST**. There are test buttons for the other kinds of alert too.

> **iPhone:** to let alerts ring on silent, open the iPhone **Settings** > **Notifications** > **Home Assistant** and turn on **Critical Alerts**.

### 2. The map card

1. Open a dashboard and click the **pencil** (Edit dashboard) in the top right.
2. Click **Add card**, search for **Stormkeep** and click it.
3. Pick a **Map style** and **Map height**, then click **Save**.

### 3. The sidebar app (optional, Home Assistant OS)

[![Add the sidebar app to my Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FDegederon%2Fstormkeep-ha)

Click the button, or go to **Settings** > **Add-ons** > **Add-on Store** > **⋮** > **Repositories**, paste `https://github.com/Degederon/stormkeep-ha` (this same repository), and click **Add**. Then install **Stormkeep**, turn on **Show in sidebar** and click **Start**.

### 4. A test dashboard (optional)

[docs/test-dashboard.yaml](docs/test-dashboard.yaml) is a ready-made dashboard with the map, every Stormkeep sensor, and a test button for each kind of alert: tornado, storm nearby, hurricane, flash flood, evacuation, watch, radar rotation and all clear, plus a big **Silence** button.

1. Go to **Settings** > **Dashboards** > **Add dashboard** > **New dashboard from scratch**. Name it **Stormkeep test** and click **Create**.
2. Open the new dashboard, click the **pencil** in the top right, then the **⋮** menu > **Raw configuration editor**.
3. Delete everything there, paste in the whole file, and click **Save**, then **Done**.

## Settings

Open **Settings** > **Devices & services** > **Stormkeep** > **Configure** to change any of these:

<table><tr>
<td align="center"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/settings-1.png" alt="Stormkeep settings, first part" width="420"></td>
<td align="center"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/settings-2.png" alt="Stormkeep settings, second part" width="420"></td>
</tr></table>

| Setting | What it does |
|---|---|
| Warning distance | Warnings this close to home count as nearby (5 to 50 miles). |
| Radar rotation heads-ups | Speak up when radar sees rotation near home, and how far to look. |
| Speakers, Voice | Where alerts are heard, and which text-to-speech voice reads them. |
| Alexa devices | Echos that read alerts aloud. See [Alexa devices](#alexa-devices). |
| Alarm sound | Tornado siren, Emergency Alert System tone, or voice only. |
| Speaker volume | The volume used for alarms. |
| Phones | Phones with the Home Assistant app. |
| Lights, flash time | Lights that flash for alerts, and for how long. |
| Alerts that flash the lights, Light colors | Which kinds of alert use the lights, and the color for each. See [Light colors](#light-colors). |
| Repeat | Repeat the tornado alarm every few minutes until silenced (0 = never). |
| Announce watches | Also speak watches, not just send them to phones. |
| Open this dashboard | Where a phone alert takes you when tapped. |

### Alexa devices

Echos can't play Stormkeep's siren or voice as normal speakers, so they have their own setting. Alexa chimes and reads the warning.

1. If your Echos aren't in Home Assistant yet, go to **Settings** > **Devices & services** > **Add integration** and add **Alexa Devices**. It's free and built in (Home Assistant 2025.6 or newer). Your Amazon account must use an authenticator app for two-step verification.
2. Open **Settings** > **Devices & services** > **Stormkeep** > **Configure**.
3. In **Alexa devices that speak alerts**, pick the **Announce** entry for each Echo, then click **Submit**.

For several Echos, make a speaker group in the Alexa app and pick just that group. Amazon can delay messages sent to many devices one by one. Echos set up with **Alexa Media Player** from HACS also appear in the list.

Alexa needs the internet and Amazon's service, so keep your phones turned on for alerts too.

### Light colors

| Alert for your home | Usual color |
|---|---|
| Tornado, extreme wind | Red |
| Severe thunderstorm and other weather warnings | Orange |
| Flood, storm surge, tsunami | Blue |
| Hurricane, tropical storm | Purple |
| Winter weather | Light blue |
| Evacuation, fire and other emergency orders | Pink |
| Watches | Yellow |

Only tornado warnings flash the lights until you tick more under **Alerts that flash the lights**. Change the colors under **Light colors**. A tornado warning keeps the lights lit until it ends or you press **Silence**; other alerts flash and then put the lights back.

## Use Stormkeep in automations

<div align="center"><img src="https://raw.githubusercontent.com/Degederon/stormkeep-ha/main/docs/images/device.png" alt="The Stormkeep device in Home Assistant" width="640"></div>

| Entity | What it tells you |
|---|---|
| `sensor.stormkeep_status` | `all_clear`, `watch`, `nearby`, `warning`, `tornado_warning` or `tornado_emergency`, with every alert (its name, area and distance) in its attributes |
| `binary_sensor.stormkeep_tornado_warning` | On during a tornado warning for your home |
| `binary_sensor.stormkeep_warning_at_home` | On during any warning for your home: hurricane, flood, evacuation and all the rest |
| `binary_sensor.stormkeep_storm_nearby` | On when a warned storm is near or heading your way |
| `binary_sensor.stormkeep_tornado_watch` | On during a tornado watch for your area |
| `sensor.stormkeep_storm_arrival` | When the storm could reach your area (a time, so automations can count down to it) |
| `sensor.stormkeep_nearest_radar_rotation` | Miles to the nearest radar rotation |
| `binary_sensor.stormkeep_weather_data` | Off if the Weather Service can't be reached |
| `sensor.stormkeep_current_alert` | The name of the worst active alert, or `No alerts` |
| `sensor.stormkeep_current_alert_ends` | When that alert ends |
| `switch.stormkeep_alarms` | Turn all of Stormkeep's alarms off and on. Test buttons still work while it's off |
| `switch.stormkeep_speaker_alerts`, `switch.stormkeep_alexa_alerts`, `switch.stormkeep_phone_alerts`, `switch.stormkeep_light_alerts` | Turn one way of alerting off and on, for tests too |
| `number.stormkeep_alarm_volume` | The volume used for alarms (10 to 100%) |
| `button.stormkeep_silence` | Stop the alarm and put the lights back |

Every alert also fires a `stormkeep_alert` event with the alert's name (`event`), `level`, `message` and whether it's `at_home`. Example: light the way to your safe room during a tornado warning.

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

Another example: close the hurricane shutters as soon as a hurricane warning is issued for your home.

```yaml
automation:
  - alias: Hurricane warning - close the shutters
    triggers:
      - trigger: event
        event_type: stormkeep_alert
        event_data:
          kind: alert
          event: Hurricane Warning
          at_home: true
          test: false
    actions:
      - action: cover.close_cover
        target:
          entity_id: cover.storm_shutters
```

And one that counts down: announce on the kitchen speaker 10 minutes before a storm reaches your area.

```yaml
automation:
  - alias: Storm 10 minutes away
    triggers:
      - trigger: template
        value_template: >
          {{ states('sensor.stormkeep_storm_arrival') not in ['unknown', 'unavailable']
             and now() >= as_datetime(states('sensor.stormkeep_storm_arrival')) - timedelta(minutes=10) }}
    actions:
      - action: tts.speak
        target:
          entity_id: tts.home_assistant_cloud
        data:
          media_player_entity_id: media_player.kitchen
          message: The storm is about 10 minutes from reaching our area.
```

Actions: `stormkeep.test` (with `kind`: `tornado_warning`, `nearby`, `hurricane_warning`, `severe_thunderstorm_warning`, `flash_flood_warning`, `winter_warning`, `evacuation`, `watch`, `rotation` or `all_clear`) and `stormkeep.silence`.

## Comments and feedback

Stormkeep was created by Degederon as a concept weather application, and your comments shape where it goes next. Tell me what works, what doesn't, and what you'd like to see:

1. Open [Issues](https://github.com/Degederon/stormkeep-ha/issues) on this page.
2. Click **New issue**.
3. Give it a short title, describe your idea or what happened, and click **Create**.

Screenshots and your Home Assistant version help a lot when something isn't working.

## Privacy

Stormkeep has no accounts, ads or tracking. Your home location stays in Home Assistant. Stormkeep sends your home's coordinates to the National Weather Service to check for warnings; the map card and sidebar app load map pictures from Esri, the U.S. Geological Survey and Iowa State University. Nothing is sent to the author.

## License

Freeware by Jay Appell (Degederon). Everything in this repository, including the sidebar app, is free to use, copy, change and share under the [MIT license](LICENSE). Leaflet, the map library, is included under its own BSD 2-Clause license.

Stormkeep is provided as is, without warranty. It is not an official warning service; see the safety notice at the top.
