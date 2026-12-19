/* Stormkeep card — glass-style live storm map for Home Assistant.
   Warnings: National Weather Service. Radar: Iowa Environmental Mesonet. Base map: Esri (default) or USGS. */
(() => {
  const VERSION = "1.0.0";
  const BASE = "/stormkeep_static";
  const IEM = "https://mesonet.agron.iastate.edu";
  const ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/";
  const USGS = "https://basemap.nationalmap.gov/arcgis/rest/services/";
  const TYPE_COLOR = {
    "Tornado Warning": "#ff2b2b", "Extreme Wind Warning": "#ff1493", "Severe Thunderstorm Warning": "#ffa500",
    "Flash Flood Warning": "#00d26a", "Special Marine Warning": "#ffa500", "Tornado Watch": "#ffd400",
    "Severe Thunderstorm Watch": "#db7093", "Flood Watch": "#2e8b57", "Hurricane Warning": "#dc143c",
    "Tropical Storm Warning": "#b22222", "Storm Surge Warning": "#b524f7",
    // official Weather Service colors for the other warning types
    "Flood Warning": "#00ff00", "Blizzard Warning": "#ff4500", "Ice Storm Warning": "#8b008b", "Snow Squall Warning": "#c71585",
    "Dust Storm Warning": "#ffe4c4", "Tsunami Warning": "#fd6347", "Fire Warning": "#a0522d", "Evacuation Immediate": "#7fff00",
    "Shelter In Place Warning": "#fa8072", "Hazardous Materials Warning": "#9370db", "Civil Danger Warning": "#ffb6c1",
    "Earthquake Warning": "#8b4513", "Hurricane Watch": "#ff00ff", "Tropical Storm Watch": "#f08080", "Storm Surge Watch": "#db7ff7",
  };
  const STATUS = {
    all_clear: { label: "All clear", color: "#7CF0B5", tint: "rgba(124,240,181,0.14)" },
    watch: { label: "Watch", color: "#FFD43B", tint: "rgba(255,212,59,0.15)" },
    nearby: { label: "Storm nearby", color: "#FFB547", tint: "rgba(255,181,71,0.16)" },
    warning: { label: "Warning", color: "#FF8A3D", tint: "rgba(255,138,61,0.18)" },
    tornado_warning: { label: "Tornado warning", color: "#FF5A5A", tint: "rgba(255,90,90,0.22)" },
    tornado_emergency: { label: "Tornado emergency", color: "#FF2BD6", tint: "rgba(255,43,214,0.24)" },
  };
  const STYLES = {
    esri: { name: "Dark gray (Esri)", base: [ESRI + "World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}"], labels: ESRI + "World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}", credit: "Base map © Esri" },
    usgs_dark: { name: "Dark topographic (USGS)", base: [USGS + "USGSTopo/MapServer/tile/{z}/{y}/{x}"], filter: "invert(1) hue-rotate(180deg) saturate(0.35) brightness(0.78) contrast(0.92)", credit: "Base map: USGS The National Map" },
    satellite: { name: "Satellite (USGS)", base: [USGS + "USGSImageryOnly/MapServer/tile/{z}/{y}/{x}"], filter: "brightness(0.7) saturate(0.85)", credit: "Imagery: USGS The National Map" },
  };
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const hm = (d) => (d ? new Date(d).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" }) : "");

  /* Leaflet is loaded once, from inside the integration (no outside website needed) */
  let leafletReady = null, leafletCss = null;
  const loadLeaflet = () => {
    if (leafletReady) return leafletReady;
    leafletReady = Promise.all([
      window.L ? Promise.resolve() : new Promise((ok, fail) => {
        const s = document.createElement("script");
        s.src = `${BASE}/leaflet/leaflet.js?v=1.9.4`; s.onload = ok; s.onerror = fail;
        document.head.appendChild(s);
      }),
      fetch(`${BASE}/leaflet/leaflet.css?v=1.9.4`).then((r) => r.text()).then((t) => (leafletCss = t)),
    ]);
    return leafletReady;
  };

  const CSS = `
    :host { display:block; --sk-text:#EEF2FF; --sk-muted:#A9B4D0; }
    * { box-sizing:border-box; }
    ha-card { display:block; overflow:hidden; border-radius:var(--ha-card-border-radius, 24px); }
    .card { position:relative; overflow:hidden; border-radius:var(--ha-card-border-radius, 24px); color:var(--sk-text);
      font-family: Inter, var(--ha-card-header-font-family, system-ui), sans-serif; background-color: rgba(8,12,26,0.72);
      background-image: radial-gradient(520px 360px at 8% 0%, rgba(94,230,255,0.18), transparent 70%),
        radial-gradient(520px 380px at 100% 10%, rgba(167,120,255,0.20), transparent 70%);
      border:1px solid rgba(255,255,255,0.13); backdrop-filter:blur(22px); -webkit-backdrop-filter:blur(22px);
      box-shadow:0 20px 60px rgba(0,0,0,0.30); }
    .card.alarm { border-color:rgba(255,90,90,0.75); animation: skGlow 2s ease-in-out infinite; }
    @keyframes skGlow { 0%,100% { box-shadow:0 0 0 rgba(255,60,60,0); } 50% { box-shadow:0 0 34px rgba(255,60,60,0.55); } }
    @media (prefers-reduced-motion: reduce) { .card.alarm { animation:none; box-shadow:0 0 30px rgba(255,60,60,0.5); } }
    header { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px; padding:16px 18px 12px; }
    .brand { display:flex; align-items:center; gap:12px; min-width:0; }
    .logo { flex:none; width:42px; height:42px; border-radius:14px; display:flex; align-items:center; justify-content:center; color:#7FE3FF;
      background:rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.16); box-shadow:0 0 26px rgba(94,230,255,0.25); }
    .logo svg { width:24px; height:24px; fill:none; stroke:currentColor; stroke-width:2; stroke-linecap:round; }
    h2 { margin:0; font-size:19px; font-weight:700; letter-spacing:-0.01em; }
    .sub { font-size:12px; color:var(--sk-muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:52ch; }
    .right { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
    .pill { display:inline-flex; align-items:center; gap:7px; padding:7px 12px; border-radius:999px; font-size:12.5px; font-weight:700;
      background:rgba(255,255,255,0.07); border:1px solid rgba(255,255,255,0.14); }
    .pill i { width:9px; height:9px; border-radius:50%; display:block; }
    button.btn { cursor:pointer; border:1px solid rgba(255,255,255,0.16); background:rgba(255,255,255,0.08); color:var(--sk-text);
      padding:7px 12px; border-radius:12px; font:600 12.5px Inter, system-ui, sans-serif; }
    button.btn:hover { background:rgba(255,255,255,0.14); }
    button.btn.red { background:#FF5A5A; color:#1A0508; border-color:transparent; box-shadow:0 8px 22px rgba(255,90,90,0.4); }
    button.btn.off { color:#FFB0B0; border-color:rgba(255,107,107,0.45); }
    button:focus-visible { outline:2px solid #7FE3FF; outline-offset:2px; }
    .info { display:flex; flex-wrap:wrap; gap:8px 16px; padding:0 18px 12px; font-size:12.5px; color:var(--sk-muted); }
    .info b { color:var(--sk-text); }
    .mapwrap { position:relative; margin:0 12px 12px; border-radius:18px; overflow:hidden; border:1px solid rgba(255,255,255,0.11); }
    .map { width:100%; background:#10131c; }
    .time { position:absolute; z-index:500; top:10px; left:50%; transform:translateX(-50%); padding:6px 12px 8px; border-radius:12px; font-size:12px;
      background:rgba(8,12,26,0.78); border:1px solid rgba(255,255,255,0.14); white-space:nowrap; pointer-events:none; }
    .time .bar { position:absolute; left:10px; right:10px; bottom:4px; height:2px; border-radius:2px; background:rgba(255,255,255,0.12); }
    .time .bar i { display:block; height:100%; border-radius:2px; background:#7FE3FF; width:var(--p, 0%); transition:width .3s; }
    .time.fc { border-color:rgba(255,212,59,0.5); }
    .keybtn { position:absolute; z-index:500; right:10px; bottom:10px; }
    .key { position:absolute; z-index:600; right:10px; bottom:48px; width:min(300px, calc(100% - 20px)); max-height:calc(100% - 60px); overflow:auto;
      padding:10px 12px; border-radius:14px; font-size:12px; background:rgba(8,12,26,0.9); border:1px solid rgba(255,255,255,0.14); }
    .key[hidden] { display:none; }
    .key h4 { margin:8px 0 4px; font-size:10.5px; letter-spacing:.07em; text-transform:uppercase; color:var(--sk-muted); }
    .key .k { display:grid; grid-template-columns:34px 1fr; gap:8px; align-items:center; margin:3px 0; }
    .key .rbar { height:8px; border-radius:4px; background:linear-gradient(90deg,#04e9e7,#019ff4,#02fd02,#01c501,#fdf802,#e5bc00,#fd9500,#fd0000,#bc0000,#f800fd,#9854c6); }
    .key .rl { display:flex; justify-content:space-between; font-size:10.5px; color:var(--sk-muted); }
    .note { padding:0 18px 14px; font-size:11px; color:var(--sk-muted); }
    .leaflet-container { background:#10131c; font:12px Inter, system-ui, sans-serif; }
    .leaflet-tooltip.sk { background:rgba(8,12,26,0.92); color:#EEF2FF; border:1px solid rgba(255,255,255,0.18); border-radius:10px; box-shadow:none; }
    .leaflet-control-attribution { background:rgba(8,12,26,0.65) !important; color:#9aa7bd !important; font-size:10px; }
    .leaflet-control-attribution a { color:#9aa7bd !important; }
    .rot { display:flex; align-items:center; justify-content:center; font:700 10px Inter, sans-serif; color:#fff; }
  `;

  const ICON = '<svg viewBox="0 0 24 24"><path d="M3 4h18M5 8h14M7 12h10M9 16h6M11 20h2"/></svg>';

  class StormkeepCard extends HTMLElement {
    static getStubConfig() { return { map_style: "esri", height: 420 }; }
    static getConfigForm() {
      return {
        schema: [
          { name: "map_style", selector: { select: { mode: "dropdown", options: Object.entries(STYLES).map(([v, s]) => ({ value: v, label: s.name })) } } },
          { name: "height", selector: { number: { min: 240, max: 1000, step: 20, unit_of_measurement: "px", mode: "slider" } } },
          { name: "zoom", selector: { number: { min: 5, max: 12, step: 1, mode: "slider" } } },
          { name: "loop", selector: { boolean: {} } },
          { name: "radar_refresh", selector: { select: { options: ["1", "2", "3", "4", "5"].map((v) => ({ value: v, label: `${v} minute${v === "1" ? "" : "s"}` })) } } },
        ],
        computeLabel: (s) => ({ map_style: "Map style", height: "Map height", zoom: "Starting zoom", loop: "Play the last hour of radar", radar_refresh: "Refresh radar every" }[s.name]),
      };
    }

    setConfig(config) {
      this._config = { map_style: "esri", height: 420, zoom: 8, loop: true, radar_refresh: "2", ...config };
      if (!STYLES[this._config.map_style]) this._config.map_style = "esri";
      if (this._map) this._applyStyle();
    }
    getCardSize() { return Math.ceil((this._config?.height || 420) / 50) + 2; }
    // "auto" lets the card be as tall as its map height setting, so it never overlaps the cards below it
    getGridOptions() { return { rows: "auto", columns: 12, min_columns: 6 }; }

    set hass(hass) {
      this._hass = hass;
      if (!this._built) this._build();
      this._render();
    }

    /* the Stormkeep entities, found by what they are rather than their names (which you can rename) */
    _ent(key) {
      const reg = this._hass?.entities || {};
      const e = Object.values(reg).find((x) => x.platform === "stormkeep" && x.translation_key === key);
      return e ? this._hass.states[e.entity_id] : undefined;
    }

    _build() {
      this._built = true;
      const root = this.attachShadow({ mode: "open" });
      root.innerHTML = `<style>${CSS}</style><style class="lf"></style>
        <ha-card><div class="card">
          <header>
            <div class="brand"><div class="logo">${ICON}</div><div><h2>Stormkeep</h2><div class="sub"></div></div></div>
            <div class="right"><span class="pill status"><i></i><span></span></span>
              <button class="btn silence red" hidden>Silence</button><button class="btn alarms" title="Turn Stormkeep's speakers, phone alerts and lights on or off"></button></div>
          </header>
          <div class="info"></div>
          <div class="mapwrap"><div class="map"></div>
            <div class="time"><span>Loading radar…</span><div class="bar"><i></i></div></div>
            <button class="btn keybtn" title="What the colors and lines mean">Map key</button>
            <div class="key" hidden></div>
          </div>
          <div class="note"></div>
        </div></ha-card>`;
      this.$ = (s) => root.querySelector(s);
      this.$(".silence").onclick = () => this._hass.callService("stormkeep", "silence", {});
      this.$(".alarms").onclick = () => {
        const sw = Object.values(this._hass.entities || {}).find((x) => x.platform === "stormkeep" && x.translation_key === "alarms");
        if (sw) this._hass.callService("switch", "toggle", { entity_id: sw.entity_id });
      };
      this.$(".keybtn").onclick = () => { const k = this.$(".key"); k.hidden = !k.hidden; if (!k.hidden) this._renderKey(); };
      loadLeaflet().then(() => this._initMap()).catch((e) => { this.$(".time span").textContent = "Map could not load: " + e; });
    }

    connectedCallback() { if (this._map) { this._startTimers(); setTimeout(() => this._goHome(false), 50); } }
    disconnectedCallback() { this._stopTimers(); }

    _render() {
      const st = this._ent("status");
      const a = st?.attributes || {};
      const s = STATUS[st?.state] || STATUS.all_clear;
      const pill = this.$(".status");
      pill.style.background = s.tint; pill.style.borderColor = s.color + "88"; pill.querySelector("i").style.background = s.color;
      // name the worst alert ("Hurricane warning", "Flash flood warning", "Tornado watch") instead of a generic word
      const top = (a.alerts || []).find((x) => x.level === st?.state);
      const named = top && top.event && ["warning", "watch", "tornado_warning"].includes(st.state)
        ? top.event.charAt(0) + top.event.slice(1).toLowerCase() : null;
      pill.querySelector("span").textContent = st ? (named || s.label) : "Stormkeep not set up";
      this.$(".sub").textContent = st ? (a.headline || "") : "Add the Stormkeep integration first.";
      const alarm = st && ["tornado_warning", "tornado_emergency"].includes(st.state);
      this.$(".card").classList.toggle("alarm", !!alarm);
      this.$(".silence").hidden = !(st && ["tornado_warning", "tornado_emergency", "warning", "nearby"].includes(st.state));
      const armed = a.alarms_on !== false;
      const ab = this.$(".alarms"); ab.textContent = armed ? "Alarms on" : "Alarms off"; ab.classList.toggle("off", !armed);
      const arr = this._ent("storm_arrival"), rot = this._ent("nearest_rotation"), data = this._ent("weather_data");
      const bits = [];
      const n = (a.alerts || []).filter((x) => x.level !== "all_clear").length;
      bits.push(`<span><b>${n}</b> active alert${n === 1 ? "" : "s"}</span>`);
      if (arr && arr.state && !["unknown", "unavailable"].includes(arr.state)) bits.push(`<span>Storm may reach home <b>${hm(arr.state)}</b></span>`);
      if (rot && rot.state && !["unknown", "unavailable"].includes(rot.state)) bits.push(`<span>Radar rotation <b>${Math.round(+rot.state)} mi ${esc(rot.attributes.direction || "")}</b></span>`);
      if (data && data.state === "off") bits.push(`<span style="color:#FFB0B0"><b>Weather data not current</b></span>`);
      this.$(".info").innerHTML = bits.join("");
      this.$(".note").textContent = "Not an official warning service. Keep a NOAA Weather Radio or phone emergency alerts as a backup.";
      if (this._map && st && a.radius_mi && (this._radius !== a.radius_mi)) { this._radius = a.radius_mi; this._drawHome(); }
      if (this._map && rot) this._drawRotation(rot.attributes.cells || []);
    }

    /* ---------------------------------------------------------- map */
    _initMap() {
      const L = window.L;
      this.$(".lf").textContent = leafletCss || "";
      const el = this.$(".map");
      el.style.height = `${this._config.height}px`;
      const lat = this._hass.config.latitude, lon = this._hass.config.longitude;
      const map = (this._map = L.map(el, { zoomControl: true, attributionControl: true, worldCopyJump: true }).setView([lat, lon], +this._config.zoom));
      map.attributionControl.setPrefix(false);
      ["base", "labels", "borders", "radar", "warn", "marks"].forEach((p, i) => { map.createPane(p).style.zIndex = 200 + i * 50; });
      ["base", "labels", "borders"].forEach((p) => (map.getPane(p).style.pointerEvents = "none"));
      map.getPane("radar").style.pointerEvents = "none";
      L.tileLayer(`${IEM}/c/tile.py/1.0.0/uscounties/{z}/{x}/{y}.png`, { pane: "borders", opacity: 0.4, maxZoom: 18 }).addTo(map);
      this._states = L.tileLayer(`${IEM}/c/tile.py/1.0.0/usstates/{z}/{x}/{y}.png`, { pane: "borders", opacity: 0.85, maxZoom: 18 });
      const fitStates = () => (map.getZoom() <= 8 ? map.addLayer(this._states) : map.removeLayer(this._states));
      map.on("zoomend", fitStates); fitStates();
      this._warnLayer = L.layerGroup().addTo(map);
      this._homeLayer = L.layerGroup().addTo(map);
      this._rotLayer = L.layerGroup().addTo(map);
      this._applyStyle();
      this._radius = this._ent("status")?.attributes?.radius_mi || 15;
      this._drawHome();
      // The dashboard often sizes the card after the map is made, which used to leave home off in a corner.
      // Until someone moves the map themselves, keep home in the middle whenever the card changes size.
      this._userMoved = false;
      map.on("dragstart", () => { this._userMoved = true; });
      map.on("zoomstart", (e) => { if (!this._autoZoom) this._userMoved = true; });
      this._goHome = (force) => {
        if (force) this._userMoved = false;
        map.invalidateSize({ pan: false });
        if (!this._userMoved) {
          this._autoZoom = true;
          map.setView([this._hass.config.latitude, this._hass.config.longitude], force ? +this._config.zoom : map.getZoom(), { animate: !!force });
          setTimeout(() => { this._autoZoom = false; }, 600);
        }
      };
      new ResizeObserver(() => this._goHome(false)).observe(el);
      const HomeCtl = L.Control.extend({
        options: { position: "topleft" },
        onAdd: () => {
          const b = L.DomUtil.create("a", "leaflet-bar sk-home");
          b.href = "#"; b.title = "Back to home"; b.setAttribute("role", "button"); b.setAttribute("aria-label", "Back to home");
          b.textContent = "⌂";
          b.style.cssText = "display:block;width:30px;height:30px;line-height:30px;text-align:center;font-size:18px;background:#fff;color:#333;text-decoration:none;cursor:pointer";
          L.DomEvent.on(b, "click", (e) => { L.DomEvent.stop(e); this._goHome(true); });
          L.DomEvent.disableClickPropagation(b);
          return b;
        },
      });
      new HomeCtl().addTo(map);
      map.on("movestart zoomstart", () => { this._waiting = true; this._waitStart = Date.now(); });
      map.on("moveend zoomend", () => { this._waitStart = Date.now(); this._schedule(); });
      this._frames = []; this._fi = 0; this._waiting = true; this._waitStart = Date.now();
      this._buildRadar(); this._loadWarnings(); this._startTimers();
      this._render();
    }

    _applyStyle() {
      const L = window.L, map = this._map; if (!map) return;
      (this._baseLayers || []).forEach((l) => map.removeLayer(l));
      const st = STYLES[this._config.map_style] || STYLES.esri;
      map.getPane("base").style.filter = st.filter || "none";
      this._baseLayers = st.base.map((u) => L.tileLayer(u, { pane: "base", maxZoom: 18, maxNativeZoom: 16, attribution: `${st.credit} | Radar: Iowa Environmental Mesonet | Warnings: NWS` }));
      if (st.labels) this._baseLayers.push(L.tileLayer(st.labels, { pane: "labels", maxZoom: 18, maxNativeZoom: 16 }));
      this._baseLayers.forEach((l) => l.addTo(map));
    }

    _drawHome() {
      const L = window.L; if (!this._homeLayer) return;
      const lat = this._hass.config.latitude, lon = this._hass.config.longitude;
      this._homeLayer.clearLayers();
      L.circle([lat, lon], { radius: (this._radius || 15) * 1609.34, color: "#5cc8ff", weight: 1.5, dashArray: "6 6", fill: false, interactive: false, pane: "marks" }).addTo(this._homeLayer);
      L.circleMarker([lat, lon], { radius: 7, color: "#fff", weight: 2, fillColor: "#5cc8ff", fillOpacity: 1, pane: "marks" })
        .bindTooltip(`Home · warning distance ${this._radius || 15} mi`, { className: "sk" }).addTo(this._homeLayer);
    }

    _drawRotation(cells) {
      const L = window.L; if (!this._rotLayer) return;
      const sig = JSON.stringify(cells.map((c) => [c.lat, c.lon, c.tvs, c.meso]));
      if (sig === this._rotSig) return;
      this._rotSig = sig;
      this._rotLayer.clearLayers();
      for (const c of cells) {
        const html = c.tvs
          ? '<svg width="24" height="22" viewBox="0 0 24 22"><path d="M2 20L12 2L22 20Z" fill="#ff2b2b" stroke="#fff" stroke-width="1.5"/></svg>'
          : `<div class="rot" style="width:22px;height:22px;border-radius:50%;border:3px solid #ff9a2e;background:rgba(255,154,46,.3)">${c.meso || ""}</div>`;
        L.marker([c.lat, c.lon], { pane: "marks", icon: L.divIcon({ html, className: "", iconSize: [24, 22], iconAnchor: [12, 11] }) })
          .bindTooltip(`${c.tvs ? "Possible tornado (TVS)" : "Rotating storm, strength " + c.meso} · ${Math.round(c.distance_mi)} mi ${esc(c.direction)} of home · ${c.mph >= 5 ? "moving " + esc(c.to) + " " + c.mph + " mph" : "nearly stationary"}`, { className: "sk" })
          .addTo(this._rotLayer);
      }
    }

    async _loadWarnings() {
      const L = window.L;
      try {
        // exactly the warnings the Stormkeep integration is alarming on, so the map always matches the alarm
        const data = await this._hass.callApi("GET", "stormkeep/warnings");
        this._warnLayer.clearLayers();
        for (const f of data.features || []) {
          const p = f.properties || {};
          if (!f.geometry) continue;
          const col = TYPE_COLOR[p.event] || "#9aa7bd";
          L.geoJSON(f.geometry, { pane: "warn", style: { color: col, weight: 2.5, fillColor: col, fillOpacity: /Watch/.test(p.event) ? 0.06 : 0.18 } })
            .bindTooltip(`<b>${esc(p.event)}</b><br>${esc(p.areaDesc || "").slice(0, 120)}<br>Until ${hm(p.ends || p.expires)}`, { className: "sk", sticky: true })
            .addTo(this._warnLayer);
        }
      } catch (e) { /* the integration still has the warnings; only the drawing is missing */ }
    }

    /* ---------------------------------------------------------- radar loop: plays only once every picture is loaded */
    async _buildRadar() {
      const L = window.L, map = this._map;
      const stamp = Math.floor(Date.now() / 60000);
      let valid = null;
      try { const j = await fetch(`${IEM}/data/gis/images/4326/USCOMP/n0q_0.json?t=${stamp}`).then((r) => r.json()); valid = new Date(j.meta?.valid || j.valid); } catch (e) {}
      const offs = this._config.loop ? [50, 45, 40, 35, 30, 25, 20, 15, 10, 5, 0] : [0];
      const list = offs.map((off) => ({ off, time: valid && !isNaN(valid) ? new Date(valid - off * 60000) : null,
        url: `${IEM}/cache/tile.py/1.0.0/nexrad-n0q-900913${off ? "-m" + String(off).padStart(2, "0") + "m" : ""}/{z}/{x}/{y}.png?t=${stamp}` }));
      const old = this._frames || [];
      const frames = list.map((f) => {
        const fr = { ...f, ready: false, bad: false };
        fr.layer = L.tileLayer(f.url, { pane: "radar", opacity: 0, maxZoom: 18 });
        fr.layer.on("loading", () => (fr.ready = false));
        fr.layer.on("load", () => (fr.ready = true));
        fr.layer.on("tileerror", () => (fr.bad = true));
        fr.layer.addTo(map);
        return fr;
      });
      this._retiring = old;          // the old pictures stay on screen until the new ones are all loaded
      this._frames = frames; this._fi = 0; this._waiting = true; this._waitStart = Date.now(); this._startOver = true;
      this._schedule();
    }

    _show(i) {
      const f = this._frames[i]; if (!f) return;
      this._frames.forEach((g, k) => g.layer.setOpacity(k === i ? 0.62 : 0));
      const t = this.$(".time");
      const newest = this._frames[this._frames.length - 1];
      t.querySelector("span").textContent = this._frames.length > 1
        ? `Radar loop · last ${this._frames.length > 1 ? 50 : 0} min · ${f.time ? hm(f.time) : f.off ? f.off + " min ago" : "now"}${i === this._frames.length - 1 ? " (newest)" : ""}`
        : `Radar ${newest.time ? hm(newest.time) : "now"}`;
      t.style.setProperty("--p", `${((i + 1) / this._frames.length) * 100}%`);
    }

    _schedule() {
      clearTimeout(this._loopTimer);
      if (!this._frames || !this._frames.length) return;
      if (this._waiting) {
        const past = this._frames.filter((g) => !g.bad);
        const done = past.filter((g) => g.ready && !g.layer.isLoading()).length;
        const baseBusy = (this._baseLayers || []).some((l) => l.isLoading && l.isLoading());
        const slow = Date.now() - this._waitStart > 25000;
        if ((done < past.length || baseBusy) && !slow) {
          this.$(".time span").textContent = `Loading radar · ${done} of ${past.length} pictures`;
          this._loopTimer = setTimeout(() => this._schedule(), 300);
          return;
        }
        if (slow) this._frames.forEach((g) => { if (!g.ready) g.bad = true; });
        this._waiting = false;
        (this._retiring || []).forEach((g) => this._map.removeLayer(g.layer));
        this._retiring = [];
        if (this._startOver) { this._fi = 0; this._startOver = false; }
      }
      this._show(this._fi);
      const good = this._frames.filter((g) => !g.bad);
      if (good.length < 2) return;
      const last = this._fi === this._frames.length - 1;
      this._loopTimer = setTimeout(() => {
        let j = this._fi;
        for (let k = 1; k <= this._frames.length; k++) { const n = (this._fi + k) % this._frames.length; if (!this._frames[n].bad) { j = n; break; } }
        this._fi = j; this._schedule();
      }, last ? 2200 : 450);
    }

    _startTimers() {
      this._stopTimers();
      const every = Math.min(5, Math.max(1, +this._config.radar_refresh || 2)) * 60000;
      this._radarTimer = setInterval(() => this._buildRadar(), every);
      this._warnTimer = setInterval(() => this._loadWarnings(), 30000);
      if (this._frames && this._frames.length) this._schedule();
    }
    _stopTimers() { clearInterval(this._radarTimer); clearInterval(this._warnTimer); clearTimeout(this._loopTimer); }

    _renderKey() {
      const box = (c, f = 0.2) => `<svg width="34" height="14"><rect x="2" y="2" width="30" height="10" rx="2" stroke="${c}" stroke-width="2" fill="${c}" fill-opacity="${f}"/></svg>`;
      this.$(".key").innerHTML = `
        <h4>Warnings and watches</h4>
        <div class="k">${box(TYPE_COLOR["Tornado Warning"])}<span><b>Tornado warning</b>: take shelter if you are inside.</span></div>
        <div class="k">${box(TYPE_COLOR["Severe Thunderstorm Warning"])}<span><b>Severe thunderstorm warning</b></span></div>
        <div class="k">${box(TYPE_COLOR["Flash Flood Warning"])}<span><b>Flash flood warning</b></span></div>
        <div class="k">${box(TYPE_COLOR["Tornado Watch"], 0.06)}<span><b>Tornado watch</b>: be ready.</span></div>
        <h4>Radar rotation</h4>
        <div class="k"><svg width="24" height="22" viewBox="0 0 24 22"><path d="M2 20L12 2L22 20Z" fill="#ff2b2b"/></svg><span><b>Red triangle</b>: possible tornado on radar.</span></div>
        <div class="k"><div class="rot" style="width:20px;height:20px;border-radius:50%;border:3px solid #ff9a2e;background:rgba(255,154,46,.3)">7</div><span><b>Orange circle</b>: rotating storm; the number is its strength.</span></div>
        <h4>Home</h4>
        <div class="k"><svg width="34" height="20"><circle cx="17" cy="10" r="8" stroke="#5cc8ff" stroke-dasharray="3 3" fill="none"/><circle cx="17" cy="10" r="3.5" fill="#5cc8ff" stroke="#fff"/></svg><span>Home and your warning distance (${this._radius || 15} mi).</span></div>
        <h4>Radar colors</h4><div class="rbar"></div><div class="rl"><span>Light rain</span><span>Heavy</span><span>Hail</span></div>`;
    }
  }

  if (!customElements.get("stormkeep-card")) {
    customElements.define("stormkeep-card", StormkeepCard);
    window.customCards = window.customCards || [];
    window.customCards.push({
      type: "stormkeep-card",
      name: "Stormkeep",
      description: "Live storm map with radar, warnings for home and an alarm status, in the glass style.",
      preview: false,
      documentationURL: "https://github.com/Degederon/stormkeep-ha",
    });
    console.info(`%c STORMKEEP %c ${VERSION} `, "color:#fff;background:#FF5A5A;font-weight:700", "color:#FF5A5A;background:#0b1020");
  }
})();
