#!/usr/bin/with-contenv bashio
# Stormkeep sidebar app: start the map at your Home Assistant home location, then serve the page.
bashio::log.info "Getting your home location from Home Assistant"
if curl -fsS -H "Authorization: Bearer ${SUPERVISOR_TOKEN}" http://supervisor/core/api/config \
    | jq '{lat: .latitude, lon: .longitude, name: .location_name}' > /var/www/stormkeep/ha-home.json; then
  bashio::log.info "Home location ready"
else
  echo '{}' > /var/www/stormkeep/ha-home.json
  bashio::log.warning "Could not read the home location; set it in Stormkeep instead"
fi
bashio::log.info "Stormkeep is ready in the sidebar"
exec nginx -g 'daemon off;'
