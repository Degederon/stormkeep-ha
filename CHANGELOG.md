# Changelog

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
- **License:** MIT for the integration and card; the sidebar app keeps its own personal-use license.
