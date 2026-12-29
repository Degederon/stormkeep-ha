# Changelog

## 1.1.0-beta.2 (December 2026)
- **A test button for each kind of alert** on the Stormkeep page: tornado, severe storm, flood, hurricane, winter storm, evacuation, tornado watch and all clear.
- **Separate switches** for speaker, Alexa, phone and light alerts, so you can turn one off and keep the rest.
- **Alarm volume slider** on the Stormkeep page.
- **Current alert** and **Current alert ends** sensors: the name of the worst active alert and when it ends.
- **The all clear test** no longer changes the lights or Silence while a real warning is active.

## 1.1.0-beta.1 (December 2026)
- **Alexa speaks the alerts.** Pick your Echo devices in Stormkeep's settings and Alexa chimes, then reads each warning aloud. Works with Home Assistant's Alexa Devices integration and with Alexa Media Player.
- **Lights by alert type.** Choose which alerts flash your lights, each in its own color: tornado, severe storm, flood, hurricane, winter weather, emergency orders and watches. You can change every color. Until you choose more, only tornado warnings flash the lights, as before.
- **Lights go back sooner.** When a tornado warning ends but another warning is still active, the lights now go back to how they were instead of staying red.
- **New test** for a severe thunderstorm warning.

## 1.0.2 (December 2026)
- **The tornado alarm keeps repeating after a restart.** Before, if Home Assistant restarted or you saved Stormkeep's settings during a tornado warning, the alarm stopped repeating. Thanks to Frenck for finding it.
- **Silence is remembered.** A warning you silenced stays silent after a restart or a settings save. A new or worse warning still sounds.
- **The limit of 6 repeats** now counts across restarts.
- **After a restart, the repeat waits for your speakers** to be ready instead of being used up while they start.

## 1.0.1 (December 2026)
- **Map card stays centered on your home.** The dashboard often sizes the card after the map is drawn, which left home off in a corner. Home now stays in the middle until you move the map yourself.
- **New ⌂ button** on the map takes you back to home.
- **The map card now loads even if the Weather Service is unreachable when Home Assistant starts.** Before, the dashboard showed "Configuration error" until the next restart.
- **The card grows to its map height** instead of overlapping the cards below it.
- **New tests** for a hurricane warning, a flash flood warning and an evacuation order.
- **Test dashboard** (docs/test-dashboard.yaml) with the map, every sensor and a button for each test.

## 1.0.0 (December 2026)
- First release of Stormkeep for Home Assistant.
- **Integration:** every National Weather Service warning and watch for your home (tornado, severe thunderstorm, hurricane, tropical storm, storm surge, flood, winter storm, extreme wind and emergency alerts) and nearby storms, storm arrival times, and radar rotation heads-ups from Iowa State, checked every minute.
- **Alarms:** siren and spoken warning on your speakers, critical phone alerts that sound through silent and Do Not Disturb, and lights that flash red then go back to how they were.
- **Safety advice for every kind of alert:** hurricane, tropical storm, storm surge, flood, winter storm, fire, tsunami, evacuation, shelter in place and more each come with what to do. Times on another day say so ("until tomorrow at 11:47 AM").
- **Sensors and events** for your own automations, plus Silence, Test and an Alarms switch.
- **Map card** in the glass style: names the alert ("Hurricane warning", "Flash flood warning"), live radar loop, warning areas in the Weather Service's colors, home and rotation, with Esri or USGS maps.
- **Sidebar app:** the full Stormkeep map in the Home Assistant sidebar.
- **License:** MIT for everything, including the sidebar app.
