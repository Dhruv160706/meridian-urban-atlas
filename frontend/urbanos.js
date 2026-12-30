/* ============================================================================
   MERIDIAN 4.0 — Core Engine
   Direct GeoJSON continents (zero blank-map race) · Collision-free clusters
   All 27 local city photos (media.src) · Clean text & school URL helpers
   Arc/Linear/Felt minimum-word UI · ⌘K Spotlight Palette · Live Sync
   ============================================================================ */
(() => {
  "use strict";

  const STATE = {
    lens: "command",
    theme: localStorage.getItem("uo_theme_v7") || "light",
    data: {
      summary: null,
      atlasSummary: null,
      map: null,
      projects: [],
      organizations: [],
      research: [],
      places: [],
      news: [],
      refreshStatus: null,
      personal: { bookmarks: [], collections: [], activity: [] },
      universities: null,
      courses: null,
      sources: null,
      changes: null,
      reviews: null,
      pulse: null,
      cityMedia: {},
      digitalLearning: null,
      worldGeo: null,
      indiaGeo: null,
      worldPathCache: null,
      indiaPathCache: null,
    },
    map: {
      mode: "map",
      zoom: 1.08,
      cx: 500,
      cy: 245,
      rotLon: 20,
      rotLat: 16,
      wheelZoom: false,
      region: "world",
      layers: { projects: true, organizations: true, research: true, datasets: true, routes: true },
      raf: 0,
      drag: null,
    },
    ui: {
      pulseTab: "news",
      networkTab: "centres",
      vaultTab: "datasets",
      deskTab: "pins",
      labTool: "far",
      newsQ: "",
      newsTopic: "",
      newsSource: "",
      projQ: "",
      projStatus: "",
      projSector: "",
      projCountry: "",
      orgQ: "",
      orgType: "",
      orgRegion: "",
      schoolQ: "",
      schoolCountry: "",
      compareIds: [],
      courseQ: "",
      learnQ: "",
      dsQ: "",
      dsCat: "",
      dsPage: 1,
      srcQ: "",
      discQ: "",
      resQ: "",
      paletteIdx: 0,
      paletteItems: [],
      syncTimer: null,
    },
  };

  function esc(v) {
    return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function safeUrl(u) {
    try {
      const p = new URL(String(u || ""));
      if (!["http:", "https:"].includes(p.protocol)) return null;
      const h = p.hostname.toLowerCase();
      if (h.endsWith("openstreetmap.org") || h.endsWith("osm.org")) return null;
      return p.href;
    } catch { return null; }
  }

  function cleanText(raw, limit = 110) {
    let s = String(raw || "")
      .replace(/Catalog WGS84 bounding box\(es\):[^.]*\.?/gi, "")
      .replace(/Bounding boxes may overstate[^.]*\.?/gi, "")
      .replace(/https?:\/\/\S+/g, "")
      .replace(/\s+/g, " ")
      .replace(/^[·,;:\-\s]+|[·,;:\-\s]+$/g, "")
      .trim();
    if (!s) return "";
    return s.length > limit ? s.slice(0, limit).replace(/\s+\S*$/, "") + "…" : s;
  }

  function schoolUrl(s) {
    const direct = safeUrl(s?.website_url_original);
    if (direct) return direct;
    try {
      const extra = JSON.parse(s?.additional_verified_attributes_json || "{}");
      for (const k of ["programme_url", "curriculum_source_url", "official_url", "url"]) {
        const u = safeUrl(extra[k]);
        if (u) return u;
      }
      if (Array.isArray(extra.source_urls)) {
        for (const cand of extra.source_urls) {
          const u = safeUrl(cand);
          if (u) return u;
        }
      }
    } catch {}
    return null;
  }

  function cityPhoto(placeIdOrName) {
    const media = STATE.data.cityMedia || {};
    if (!placeIdOrName) return null;
    const raw = String(placeIdOrName).toLowerCase().trim();
    if (media[raw]?.src) return media[raw].src;
    const base = raw.split(",")[0].split(" ")[0].replace(/[^a-z-]/g, "");
    for (const [k, v] of Object.entries(media)) {
      if (v?.src && (k === raw || k.startsWith(base) || base.startsWith(k.split("-")[0]))) return v.src;
    }
    return null;
  }

  function fmtNum(n) {
    const v = Number(n);
    return Number.isFinite(v) ? v.toLocaleString("en-US") : "—";
  }
  function fmtDate(d) { return d ? String(d).slice(0, 10) : "—"; }

  function classifyRegion(c) {
    const s = String(c || "").trim().toLowerCase();
    if (!s) return "Global";
    if (["in", "india"].includes(s)) return "India";
    if (["us", "ca", "mx", "united states", "canada", "mexico", "usa"].includes(s)) return "North America";
    if (["br", "co", "cl", "ar", "pe", "brazil", "colombia", "chile", "argentina", "peru"].includes(s)) return "LATAM";
    if (["gb", "uk", "fr", "de", "nl", "it", "es", "ch", "se", "dk", "at", "be", "tr", "united kingdom", "france", "germany", "netherlands", "italy", "spain", "switzerland", "sweden", "denmark", "austria", "belgium", "turkey"].includes(s)) return "Europe";
    if (["ng", "ke", "za", "gh", "eg", "tz", "ci", "sn", "et", "rw", "nigeria", "kenya", "south africa", "ghana", "egypt", "tanzania", "ethiopia", "rwanda", "senegal", "côte d'ivoire"].includes(s)) return "Africa";
    if (["ae", "sa", "united arab emirates", "saudi arabia"].includes(s)) return "MENA";
    if (["sg", "jp", "kr", "cn", "hk", "tw", "ph", "my", "id", "th", "vn", "au", "nz", "bt", "uz", "pk", "np", "singapore", "japan", "south korea", "china", "hong kong", "taiwan", "philippines", "malaysia", "indonesia", "thailand", "vietnam", "australia", "bhutan"].includes(s)) return "Asia-Pac";
    return "Global";
  }

  async function api(path, opts = {}) {
    const r = await fetch("/api" + path, { headers: { "Content-Type": "application/json", ...(opts.headers || {}) }, ...opts });
    if (!r.ok) {
      let msg = "HTTP " + r.status;
      try { msg = (await r.json()).error || msg; } catch {}
      throw new Error(msg);
    }
    return r.json();
  }

  let toastT = null;
  function toast(msg) {
    const el = document.getElementById("toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("is-show");
    clearTimeout(toastT);
    toastT = setTimeout(() => el.classList.remove("is-show"), 2800);
  }

  function applyTheme(t) {
    STATE.theme = t === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", STATE.theme);
    localStorage.setItem("uo_theme_v7", STATE.theme);
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", STATE.theme === "dark" ? "#0e0e0d" : "#f4f1ea");
    const btn = document.getElementById("theme-toggle");
    const ico = document.getElementById("uo-theme-icon");
    if (btn) btn.setAttribute("aria-label", STATE.theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
    if (ico) ico.textContent = STATE.theme === "dark" ? "☀" : "☾";
  }

  const LOCAL_PINS_KEY = "atlas_local_pins_v1";
  function readLocalPins() {
    try { return JSON.parse(localStorage.getItem(LOCAL_PINS_KEY) || "[]"); } catch { return []; }
  }
  function writeLocalPins(list) {
    try { localStorage.setItem(LOCAL_PINS_KEY, JSON.stringify(list)); } catch {}
  }

  function isPinned(type, id) {
    return (STATE.data.personal?.bookmarks || []).some((b) => b.type === type && b.id === id);
  }

  async function togglePin(type, id, label) {
    const pinned = isPinned(type, id);
    try {
      const res = await api("/personal/favourites", { method: pinned ? "DELETE" : "POST", body: JSON.stringify({ type, id, label }) });
      STATE.data.personal = res?.bookmarks ? res : await api("/personal");
      toast(pinned ? "Unpinned" : "Pinned to Workspace");
      if (STATE.lens === "desk") window.UOViews?.renderDesk();
    } catch {
      const cur = Array.isArray(STATE.data.personal?.bookmarks) ? [...STATE.data.personal.bookmarks] : readLocalPins();
      const next = pinned
        ? cur.filter((b) => !(b.type === type && b.id === id))
        : [{ type, id, label: label || id, at: new Date().toISOString() }, ...cur];
      writeLocalPins(next);
      STATE.data.personal = { ...(STATE.data.personal || { collections: [], activity: [] }), bookmarks: next };
      toast(pinned ? "Unpinned (this device)" : "Saved to this device");
      if (STATE.lens === "desk") window.UOViews?.renderDesk();
    }
  }

  const NAV_ORDER = [
    ["command", "01", "World Map"],
    ["pulse",   "02", "News & Projects"],
    ["network", "03", "Schools & Labs"],
    ["vault",   "04", "Data Library"],
    ["lab",     "05", "Planning Tools"],
    ["desk",    "06", "My Workspace"],
  ];
  function updateBreadcrumb(subLabel = "") {
    const el = document.getElementById("mo-crumb");
    if (!el) return;
    const cur = NAV_ORDER.find(([id]) => id === STATE.lens) || NAV_ORDER[0];
    const parts = [`<button type="button" class="mo-crumb-btn" data-uo-lens="command">Meridian</button>`];
    if (cur[0] !== "command") {
      parts.push(`<span aria-hidden="true">/</span>`);
      parts.push(subLabel
        ? `<button type="button" class="mo-crumb-btn" data-uo-lens="${cur[0]}">${cur[1]} ${esc(cur[2])}</button><span aria-hidden="true">/</span><b>${esc(subLabel)}</b>`
        : `<b>${cur[1]} ${esc(cur[2])}</b>`);
    } else {
      parts.push(`<span aria-hidden="true">/</span><b>01 World Map</b>`);
    }
    el.innerHTML = parts.join("");
  }
  function renderPager(lens) {
    const i = NAV_ORDER.findIndex(([id]) => id === lens);
    if (i < 0) return "";
    const prev = NAV_ORDER[i - 1], next = NAV_ORDER[i + 1];
    return `<nav class="mo-pager" aria-label="Section pagination">
      ${prev ? `<button type="button" class="mo-pager-btn" data-uo-lens="${prev[0]}"><span>← Previous</span><strong>${prev[1]} ${esc(prev[2])}</strong></button>` : `<span></span>`}
      ${next ? `<button type="button" class="mo-pager-btn is-next" data-uo-lens="${next[0]}"><span>Next →</span><strong>${next[1]} ${esc(next[2])}</strong></button>` : `<span></span>`}
    </nav>`;
  }

  window.UO = {
    STATE, api, esc, safeUrl, cleanText, schoolUrl, cityPhoto, fmtNum, fmtDate,
    classifyRegion, toast, openDetail, openPlaceInspector, togglePin, isPinned,
    setLens, syncNow, exportGeoJSON, exportProjectsCSV, updateBreadcrumb, renderPager,
  };

  /* ---- ROUTING ---- */
  const LEGACY = { L: "command", G: "pulse", M: "pulse", I: "pulse", H: "network", B: "network", C: "network", R: "network", A: "vault", D: "vault", Q: "lab", E: "desk", F: "desk", J: "desk", K: "desk" };
  function readRoute() {
    const hp = new URLSearchParams((location.hash || "").replace(/^#/, ""));
    const sp = new URLSearchParams(location.search);
    const lens = hp.get("lens") || sp.get("lens");
    if (lens && ["command", "pulse", "network", "vault", "lab", "desk"].includes(lens)) return lens;
    const mod = (hp.get("module") || sp.get("module") || "").toUpperCase();
    if (mod === "G") STATE.ui.pulseTab = "projects";
    if (mod === "M") STATE.ui.pulseTab = "infra";
    if (mod === "I") STATE.ui.pulseTab = "research";
    if (mod === "B") STATE.ui.networkTab = "schools";
    if (mod === "C") STATE.ui.networkTab = "curricula";
    if (mod === "R") STATE.ui.networkTab = "learning";
    if (mod === "D") STATE.ui.vaultTab = "discovery";
    if (mod === "J") STATE.ui.deskTab = "changes";
    if (mod === "K") STATE.ui.deskTab = "reviews";
    return LEGACY[mod] || "command";
  }

  let popT = null;
  function showTabPop(lens) {
    const el = document.getElementById("uo-tab-pop");
    if (!el) return;
    const as = STATE.data.atlasSummary || {}, s = STATE.data.summary || {};
    const meta = {
      command: ["🌐", "#38bdf8", "Atlas", `${fmtNum(as.projects || 253)} projects · ${fmtNum(as.places || 131)} cities`],
      pulse: ["⚡", "#f97316", "Pulse", `${fmtNum(STATE.data.news.length)} live news · ${fmtNum(as.projects || 253)} projects`],
      network: ["◈", "#a855f7", "Network", `${fmtNum(as.organizations || 176)} orgs · 54 labs · 81 schools`],
      vault: ["▦", "#eab308", "Vault", `${fmtNum(s.datasets || 1652)} datasets · ${fmtNum(s.planning_sources || 74)} portals`],
      lab: ["⬡", "#ec4899", "Models", "12 visual planning calculators"],
      desk: ["★", "#6366f1", "Desk", `${(STATE.data.personal?.bookmarks || []).length} pins · backups`],
    }[lens];
    if (!meta) return;
    el.style.setProperty("--pop-c", meta[1]);
    el.innerHTML = `<i>${meta[0]}</i><strong>${meta[2]}</strong><span>${esc(meta[3])}</span>`;
    el.hidden = false;
    el.style.animation = "none";
    void el.offsetWidth;
    el.style.animation = "";
    clearTimeout(popT);
    popT = setTimeout(() => { el.hidden = true; }, 2400);
  }

  function openLightbox(src, title) {
    const dlg = document.getElementById("uo-lightbox");
    if (!dlg) return;
    document.getElementById("uo-lb-img").src = src;
    document.getElementById("uo-lb-img").alt = title || "Infographic";
    document.getElementById("uo-lb-title").textContent = title || "Diagram";
    if (!dlg.open) dlg.showModal();
  }

  function setLens(lens, push = true) {
    const changed = STATE.lens !== lens;
    STATE.lens = lens;
    if (push) history.replaceState(null, "", "#lens=" + lens);
    document.querySelectorAll(".uo-ptab[data-uo-lens]").forEach((b) => {
      const active = b.dataset.uoLens === lens;
      b.classList.toggle("is-active", active);
      if (active) b.setAttribute("aria-current", "page");
      else b.removeAttribute("aria-current");
    });
    updateBreadcrumb("");
    closeInspector();
    renderLens();
    if (changed) showTabPop(lens);
  }

  function renderLens() {
    const host = document.getElementById("module-view");
    if (!host) return;
    if (STATE.lens === "command") return renderCommand();
    if (STATE.lens === "pulse") return window.UOViews?.renderPulse(host);
    if (STATE.lens === "network") return window.UOViews?.renderNetwork(host);
    if (STATE.lens === "vault") return window.UOViews?.renderVault(host);
    if (STATE.lens === "lab") return window.UOViews?.renderLab(host);
    if (STATE.lens === "desk") return window.UOViews?.renderDesk(host);
  }

  /* ---- DIRECT GEOJSON VECTOR MAP (ZERO BLANK OCEAN RACE!) ---- */
  const REGIONS = {
    world: { label: "World", zoom: 1.08, cx: 500, cy: 245, rotLon: 20, rotLat: 16 },
    india: { label: "India", zoom: 4.5, cx: 718, cy: 215, rotLon: 79, rotLat: 22 },
    europe: { label: "Europe", zoom: 4.0, cx: 530, cy: 118, rotLon: 12, rotLat: 50 },
    africa: { label: "Africa", zoom: 2.8, cx: 550, cy: 295, rotLon: 20, rotLat: 4 },
    asia: { label: "Asia-Pac", zoom: 2.3, cx: 810, cy: 255, rotLon: 115, rotLat: 15 },
    americas: { label: "Americas", zoom: 2.0, cx: 250, cy: 225, rotLon: -78, rotLat: 16 },
    mena: { label: "MENA", zoom: 4.2, cx: 615, cy: 205, rotLon: 44, rotLat: 25 },
  };

  function mapViewport() {
    const W = 1000, H = 500;
    const z = Math.max(1, Math.min(12, STATE.map.zoom || 1));
    const vw = W / z, vh = H / z;
    STATE.map.cx = Math.max(vw / 2, Math.min(W - vw / 2, STATE.map.cx ?? W / 2));
    STATE.map.cy = Math.max(vh / 2, Math.min(H - vh / 2, STATE.map.cy ?? H / 2));
    return { x: STATE.map.cx - vw / 2, y: STATE.map.cy - vh / 2, w: vw, h: vh, zoom: z };
  }
  const mapXY = (lon, lat) => [(lon + 180) / 360 * 1000, (84 - lat) / (84 + 58) * 500];
  function globeXY(lon, lat) {
    const rad = Math.PI / 180;
    const L = (lon - STATE.map.rotLon) * rad, P = lat * rad, P0 = STATE.map.rotLat * rad;
    if (Math.sin(P0) * Math.sin(P) + Math.cos(P0) * Math.cos(P) * Math.cos(L) < -0.02) return null;
    const r = 215;
    return [500 + r * Math.cos(P) * Math.sin(L), 250 - r * (Math.cos(P0) * Math.sin(P) - Math.sin(P0) * Math.cos(P) * Math.cos(L))];
  }
  function rings(g) {
    if (!g) return [];
    if (g.type === "Polygon") return g.coordinates || [];
    if (g.type === "MultiPolygon") return (g.coordinates || []).flat();
    if (g.type === "LineString") return [g.coordinates || []];
    if (g.type === "MultiLineString") return g.coordinates || [];
    return [];
  }
  function flatD(ring) {
    const parts = []; let cur = [];
    for (const pt of ring || []) {
      if (cur.length && Math.abs(pt[0] - cur[cur.length - 1][0]) > 180) { if (cur.length > 1) parts.push(cur); cur = []; }
      cur.push(pt);
    }
    if (cur.length > 1) parts.push(cur);
    return parts.map((p) => p.map((pt, i) => { const xy = mapXY(pt[0], pt[1]); return (i ? "L" : "M") + xy[0].toFixed(1) + "," + xy[1].toFixed(1); }).join("")).join(" ");
  }
  function globeD(ring) {
    const segs = []; let cur = [];
    for (let i = 1; i < (ring || []).length; i++) {
      const a = ring[i - 1], b = ring[i];
      const st = Math.max(1, Math.ceil(Math.max(Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1])) / 4));
      for (let j = 0; j <= st; j++) {
        if (i > 1 && j === 0) continue;
        const t = j / st, xy = globeXY(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t);
        if (xy) cur.push(xy); else { if (cur.length > 1) segs.push(cur); cur = []; }
      }
    }
    if (cur.length > 1) segs.push(cur);
    return segs.map((s) => s.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + "," + p[1].toFixed(1)).join("")).join(" ");
  }

  function buildFlatCaches() {
    if (!STATE.data.worldPathCache && STATE.data.worldGeo) {
      STATE.data.worldPathCache = (STATE.data.worldGeo.features || [])
        .filter((f) => !["Antarctica", "India"].includes(f.properties?.ADMIN))
        .map((f) => {
          const d = rings(f.geometry).map(flatD).filter(Boolean).join(" ");
          return d ? `<path class="uo-country" d="${d}" vector-effect="non-scaling-stroke"><title>${esc(f.properties?.ADMIN || "")}</title></path>` : "";
        }).join("");
    }
    if (!STATE.data.indiaPathCache && STATE.data.indiaGeo) {
      const d = (STATE.data.indiaGeo.features || []).flatMap((f) => rings(f.geometry)).map(flatD).filter(Boolean).join(" ");
      STATE.data.indiaPathCache = d ? `<path class="uo-india-fill" d="${d}"/><path class="uo-india-outline" d="${d}" vector-effect="non-scaling-stroke"><title>India (Survey of India 1:16m)</title></path>` : "";
    }
  }

  function buildGlobePaths() {
    const w = (STATE.data.worldGeo?.features || [])
      .filter((f) => !["Antarctica", "India"].includes(f.properties?.ADMIN))
      .map((f) => {
        const d = rings(f.geometry).map(globeD).filter(Boolean).join(" ");
        return d ? `<path class="uo-country" d="${d}" vector-effect="non-scaling-stroke"/>` : "";
      }).join("");
    const id = (STATE.data.indiaGeo?.features || []).flatMap((f) => rings(f.geometry)).map(globeD).filter(Boolean).join(" ");
    const ind = id ? `<path class="uo-india-fill" d="${id}"/><path class="uo-india-outline" d="${id}" vector-effect="non-scaling-stroke"/>` : "";
    return w + ind;
  }

  function isCountryRef(f) {
    return f?.type === "place" && (String(f.id || "").toLowerCase() === "india" || /country|national\s+centroid/i.test(String(f.precision || "")));
  }

  function clusterPoints(pts, zoom) {
    if (zoom >= 3.8) return pts.map((p) => ({ cluster: false, ...p }));
    const th = 48 / zoom;
    const used = new Uint8Array(pts.length);
    const out = [];
    for (let i = 0; i < pts.length; i++) {
      if (used[i]) continue;
      used[i] = 1;
      const g = [pts[i]];
      let sx = pts[i].px, sy = pts[i].py;
      for (let j = i + 1; j < pts.length; j++) {
        if (used[j]) continue;
        const dx = pts[j].px - pts[i].px, dy = pts[j].py - pts[i].py;
        if (dx * dx + dy * dy <= th * th) { used[j] = 1; g.push(pts[j]); sx += pts[j].px; sy += pts[j].py; }
      }
      out.push(g.length === 1 ? { cluster: false, ...g[0] } : { cluster: true, px: sx / g.length, py: sy / g.length, items: g });
    }
    return out;
  }

  function buildMapSvg() {
    const globe = STATE.map.mode === "globe";
    const v = mapViewport();
    const vb = globe ? `${500 - v.w / 2} ${250 - v.h / 2} ${v.w} ${v.h}` : `${v.x} ${v.y} ${v.w} ${v.h}`;
    buildFlatCaches();
    const land = globe ? buildGlobePaths() : (STATE.data.worldPathCache || "") + (STATE.data.indiaPathCache || "");

    let routesSvg = "";
    if (STATE.map.layers.routes) {
      routesSvg = (STATE.data.map?.routes || []).map((r) => {
        const d = rings(r.geometry).map((rg) => globe ? globeD(rg) : flatD(rg)).filter(Boolean).join(" ");
        return d ? `<path class="uo-route" d="${d}" vector-effect="non-scaling-stroke" data-uo-route="${esc(r.id)}" tabindex="0" role="button" aria-label="${esc(r.name)}"/>` : "";
      }).join("");
    }

    const enabled = Object.entries(STATE.map.layers).filter(([k, on]) => on && k !== "routes").map(([k]) => k);
    const pts = [];
    for (const f of STATE.data.map?.items || []) {
      if (isCountryRef(f) || !f.layers?.some((l) => enabled.includes(l))) continue;
      const lon = +f.longitude, lat = +f.latitude;
      if (!Number.isFinite(lon) || !Number.isFinite(lat)) continue;
      const pos = globe ? globeXY(lon, lat) : mapXY(lon, lat);
      if (!pos) continue;
      const kind = f.type === "dataset_cluster" ? "datasets" : f.counts?.projects ? "projects" : f.counts?.organizations ? "orgs" : "research";
      pts.push({ f, px: pos[0], py: pos[1], kind });
    }

    const mobScale = window.innerWidth <= 860 ? 2.15 : 1;
    const inv = (1 / v.zoom) * mobScale;
    const markers = clusterPoints(pts, v.zoom).map((n, i) => {
      if (n.cluster) {
        const r = Math.min(19, 10 + Math.sqrt(n.items.length) * 2);
        return `<g class="uo-cluster" data-uo-cluster="${i}" data-cx="${n.px.toFixed(1)}" data-cy="${n.py.toFixed(1)}" transform="translate(${n.px} ${n.py}) scale(${inv}) translate(${-n.px} ${-n.py})" tabindex="0" role="button" aria-label="${n.items.length} places">
          <circle class="uo-cluster-halo" cx="${n.px}" cy="${n.py}" r="${(r + 5).toFixed(1)}"/>
          <circle class="uo-cluster-core" cx="${n.px}" cy="${n.py}" r="${r.toFixed(1)}"/>
          <text class="uo-cluster-txt" x="${n.px}" y="${n.py}">${n.items.length}</text>
        </g>`;
      }
      const { f, px, py, kind } = n;
      const showLbl = (v.zoom >= (window.innerWidth <= 860 ? 4.4 : 3.8)) && f.type !== "dataset_cluster";
      return `<g class="uo-marker k-${kind}" data-uo-marker="${esc(f.id)}" transform="translate(${px} ${py}) scale(${inv}) translate(${-px} ${-py})" tabindex="0" role="button" aria-label="${esc(f.name)}">
        <circle cx="${px}" cy="${py}" r="18" fill="transparent"/>
        <circle class="uo-marker-ring" cx="${px}" cy="${py}" r="9.5"/>
        <circle class="uo-marker-dot" cx="${px}" cy="${py}" r="${kind === "datasets" ? 4.8 : 5.8}"/>
        ${showLbl ? `<text class="uo-marker-lbl" x="${px + 10}" y="${py + 3.5}">${esc(f.name)}</text>` : ""}
      </g>`;
    }).join("");

    const body = globe
      ? `<defs><clipPath id="uoG"><circle cx="500" cy="250" r="215"/></clipPath><radialGradient id="uoGlobeGrad" cx="38%" cy="32%"><stop offset="0%" stop-color="#17345e"/><stop offset="100%" stop-color="#040b18"/></radialGradient></defs>
         <circle class="uo-globe-ocean" cx="500" cy="250" r="215"/>
         <g clip-path="url(#uoG)">${land}${routesSvg}${markers}</g>
         <circle class="uo-globe-rim" cx="500" cy="250" r="215" vector-effect="non-scaling-stroke"/>`
      : `<path class="uo-graticule" d="M0 105 H1000 M0 295 H1000 M0 400 H1000 M250 0 V500 M500 0 V500 M750 0 V500"/>${land}${routesSvg}${markers}`;

    return `<svg class="uo-map-svg" viewBox="${vb}" role="img" aria-label="Interactive global map">${body}</svg>`;
  }

  function redrawMap() {
    if (STATE.map.raf) return;
    STATE.map.raf = requestAnimationFrame(() => {
      STATE.map.raf = 0;
      const c = document.getElementById("uo-map-canvas");
      if (c && STATE.lens === "command") c.innerHTML = buildMapSvg();
    });
  }

  function renderCommand() {
    const host = document.getElementById("module-view");
    const as = STATE.data.atlasSummary || {};
    const s = STATE.data.summary || {};
    const news = (STATE.data.news || []).slice(0, 14);
    const layers = [
      ["projects", "Projects", "#c8321a", as.projects ?? "—"],
      ["organizations", "Centres", "#111110", as.organizations ?? "—"],
      ["research", "Papers", "#8a5a00", as.research ?? "—"],
      ["datasets", "Data", "#1d4ed8", s.datasets ?? "—"],
      ["routes", "Routes", "#1d4ed8", (STATE.data.map?.routes || []).length || 22],
    ];
    host.innerHTML = `
      <div class="uo-map-stage">
        <div class="uo-map-canvas" id="uo-map-canvas">${buildMapSvg()}</div>

        <div class="uo-hud-stats">
          <button type="button" class="uo-stat-pill sp-blue" data-uo-jump="pulse:projects"><strong>${fmtNum(as.projects)}</strong><span>Projects</span></button>
          <button type="button" class="uo-stat-pill sp-purple" data-uo-jump="network:centres"><strong>${fmtNum(as.organizations)}</strong><span>Centres</span></button>
          <button type="button" class="uo-stat-pill sp-gold" data-uo-jump="network:schools"><strong>${fmtNum(s.universities || 81)}</strong><span>Schools</span></button>
          <button type="button" class="uo-stat-pill sp-orange" data-uo-jump="pulse:news"><strong>${fmtNum(STATE.data.news.length)}</strong><span>News</span></button>
        </div>

        <div class="uo-hud-ctrl">
          <div style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end;">
            <div class="uo-seg">
              <button type="button" data-uo-map="mode:map" class="${STATE.map.mode === "map" ? "is-active" : ""}">2D</button>
              <button type="button" data-uo-map="mode:globe" class="${STATE.map.mode === "globe" ? "is-active" : ""}">Globe</button>
            </div>
            <div class="uo-seg">
              <button type="button" data-uo-map="out" aria-label="Zoom out">−</button>
              <button type="button" data-uo-map="reset">1×</button>
              <button type="button" data-uo-map="in" aria-label="Zoom in">＋</button>
              <button type="button" data-uo-map="wheel" aria-pressed="${STATE.map.wheelZoom}">Wheel</button>
            </div>
            <button type="button" class="uo-btn uo-btn-sm" data-uo-action="export-geojson">↓ GIS</button>
          </div>
          <div class="uo-region-pills">
            ${Object.entries(REGIONS).map(([k, r]) => `<button type="button" class="uo-chip ${STATE.map.region === k ? "is-active" : ""}" data-uo-region="${k}">${esc(r.label)}</button>`).join("")}
          </div>
        </div>

        <div class="uo-hud-dock">
          <div class="uo-layer-row">
            <div class="uo-layer-pills">
              ${layers.map(([k, lbl, col, cnt]) => `<button type="button" class="uo-lpill ${STATE.map.layers[k] ? "is-on" : ""}" data-uo-layer="${k}"><i style="background:${col}"></i>${lbl}<span class="uo-mono uo-muted" style="font-size:10px">${cnt}</span></button>`).join("")}
            </div>
          </div>
          <div class="uo-ticker">
            <span class="uo-live-badge">LIVE</span>
            <div class="uo-ticker-track">
              ${news.map((n) => {
                const u = safeUrl(n.source_url);
                return u ? `<a class="uo-ticker-item" href="${esc(u)}" target="_blank" rel="noopener">${esc(n.title)} ↗</a>` : `<span class="uo-ticker-item">${esc(n.title)}</span>`;
              }).join("")}
            </div>
            <button type="button" class="uo-btn uo-btn-sm uo-btn-ghost" data-uo-jump="pulse:news">More →</button>
          </div>
        </div>
      </div>`;
    bindMap();
  }

  function bindMap() {
    const cv = document.getElementById("uo-map-canvas");
    if (!cv) return;
    cv.style.touchAction = "none";
    const ptrs = new Map();
    let pinch = null;
    const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
    let lastTap = 0;

    cv.onpointerdown = (e) => {
      if (e.target.closest("[data-uo-marker],[data-uo-cluster],[data-uo-route]")) return;
      ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
      cv.setPointerCapture?.(e.pointerId);
      if (ptrs.size === 2) {
        const [a, b] = [...ptrs.values()];
        pinch = { d: Math.max(10, dist(a, b)), zoom: STATE.map.zoom };
        STATE.map.drag = null;
      } else if (ptrs.size === 1) {
        const nowTs = Date.now();
        if (e.pointerType === "touch" && nowTs - lastTap < 280) {
          STATE.map.zoom = Math.min(12, STATE.map.zoom * 1.65);
          redrawMap();
        }
        lastTap = nowTs;
        STATE.map.drag = { x: e.clientX, y: e.clientY, cx: STATE.map.cx, cy: STATE.map.cy, rLon: STATE.map.rotLon, rLat: STATE.map.rotLat };
      }
    };
    cv.onpointermove = (e) => {
      if (ptrs.has(e.pointerId)) ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (ptrs.size === 2 && pinch) {
        const [a, b] = [...ptrs.values()];
        const ratio = dist(a, b) / pinch.d;
        STATE.map.zoom = Math.max(1, Math.min(12, pinch.zoom * ratio));
        redrawMap();
        return;
      }
      const m = e.target.closest?.("[data-uo-marker]");
      if (m && !STATE.map.drag) showHover(m.dataset.uoMarker, e.clientX, e.clientY);
      else hideHover();
      if (!STATE.map.drag) return;
      const dx = e.clientX - STATE.map.drag.x, dy = e.clientY - STATE.map.drag.y;
      if (STATE.map.mode === "globe") {
        STATE.map.rotLon = STATE.map.drag.rLon - dx * 0.28;
        STATE.map.rotLat = Math.max(-75, Math.min(75, STATE.map.drag.rLat + dy * 0.28));
      } else {
        const rc = cv.getBoundingClientRect(), v = mapViewport();
        STATE.map.cx = STATE.map.drag.cx - (dx / Math.max(1, rc.width)) * v.w;
        STATE.map.cy = STATE.map.drag.cy - (dy / Math.max(1, rc.height)) * v.h;
      }
      redrawMap();
    };
    const endPtr = (e) => {
      ptrs.delete(e.pointerId);
      if (ptrs.size < 2) pinch = null;
      if (ptrs.size === 0) STATE.map.drag = null;
    };
    cv.onpointerup = endPtr;
    cv.onpointercancel = endPtr;
    cv.onpointerleave = (e) => { if (!ptrs.has(e.pointerId)) hideHover(); };
    cv.ondblclick = () => { STATE.map.zoom = Math.min(12, STATE.map.zoom * 1.55); redrawMap(); };
    cv.addEventListener("wheel", (e) => {
      if (!STATE.map.wheelZoom && !e.ctrlKey && !e.metaKey) return;
      e.preventDefault();
      STATE.map.zoom = Math.max(1, Math.min(12, STATE.map.zoom * (e.deltaY < 0 ? 1.2 : 0.84)));
      redrawMap();
    }, { passive: false });
  }

  /* Android Back gesture support — closes open modal/inspector instead of exiting app */
  window.addEventListener("popstate", () => {
    const dlg = document.getElementById("detail-dialog");
    if (dlg?.open) { dlg.close(); return; }
    const pal = document.getElementById("uo-palette");
    if (pal?.open) { pal.close(); return; }
    const insp = document.getElementById("uo-inspector");
    if (insp && !insp.hidden) { insp.hidden = true; return; }
  });

  let hoverEl = null;
  function showHover(id, x, y) {
    const f = (STATE.data.map?.items || []).find((i) => String(i.id) === String(id));
    if (!f) return;
    if (!hoverEl) { hoverEl = document.createElement("div"); hoverEl.className = "uo-hover-card"; document.body.appendChild(hoverEl); }
    const c = f.counts || {};
    hoverEl.innerHTML = `<strong>${esc(f.name)}</strong><span>${c.projects || 0} proj · ${c.organizations || 0} org · ${c.research || 0} res</span>`;
    hoverEl.style.left = Math.min(window.innerWidth - 220, x + 14) + "px";
    hoverEl.style.top = Math.min(window.innerHeight - 60, y + 14) + "px";
  }
  function hideHover() { hoverEl?.remove(); hoverEl = null; }

  /* ---- INSPECTOR & DETAIL DIALOG ---- */
  function closeInspector() { const el = document.getElementById("uo-inspector"); if (el) el.hidden = true; }

  function openPlaceInspector(id) {
    const f = (STATE.data.map?.items || []).find((i) => String(i.id) === String(id));
    if (!f) return;
    const panel = document.getElementById("uo-inspector");
    panel.hidden = false;
    try { if (!history.state?.atlasSheet) history.pushState({ atlasSheet: true }, ""); } catch {}
    document.getElementById("uo-inspector-kicker").textContent = f.type === "dataset_cluster" ? "DATA CLUSTER" : "CITY · APPROX.";
    document.getElementById("uo-inspector-title").textContent = f.name;
    const photo = cityPhoto(f.id) || cityPhoto(f.name);
    const c = f.counts || {};
    const projs = (f.project_items || []).slice(0, 6);
    const ext = safeUrl(f.source_url);
    const isCluster = f.type === "dataset_cluster";
    const dsIds = f.dataset_ids || [];
    const dsTitles = f.dataset_titles || [];
    const clusterDatasets = isCluster
      ? dsIds.map((did, idx) => ({ id: did, title: dsTitles[idx] || did })).slice(0, 12)
      : [];
    const firstDatasetId = isCluster && dsIds.length ? dsIds[0] : "";
    const fullTarget = isCluster && firstDatasetId ? `dataset:${firstDatasetId}` : `place:${f.id}`;
    document.getElementById("uo-inspector-body").innerHTML = `
      ${photo ? `<img class="uo-insp-photo" src="${esc(photo)}" alt="${esc(f.name)}">` : ""}
      <div class="uo-kpis" style="grid-template-columns:repeat(4,1fr);margin:0;">
        <div class="uo-kpi" style="padding:8px"><span>Proj</span><strong style="font-size:18px;color:var(--c-atlas)">${c.projects || 0}</strong></div>
        <div class="uo-kpi" style="padding:8px"><span>Org</span><strong style="font-size:18px;color:var(--c-school)">${c.organizations || 0}</strong></div>
        <div class="uo-kpi" style="padding:8px"><span>Res</span><strong style="font-size:18px;color:var(--c-pulse)">${c.research || 0}</strong></div>
        <div class="uo-kpi" style="padding:8px"><span>Data</span><strong style="font-size:18px;color:var(--c-vault)">${c.datasets || 0}</strong></div>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        <button type="button" class="uo-btn uo-btn-sm ${isPinned(isCluster ? "dataset" : "place", isCluster && firstDatasetId ? firstDatasetId : f.id) ? "uo-btn-primary" : ""}" data-uo-pin="${esc(isCluster ? "dataset" : "place")}:${esc(isCluster && firstDatasetId ? firstDatasetId : f.id)}" data-uo-pin-lbl="${esc(isCluster && dsTitles[0] ? dsTitles[0] : f.name)}">${isPinned(isCluster ? "dataset" : "place", isCluster && firstDatasetId ? firstDatasetId : f.id) ? "★ Pinned" : "☆ Pin"}</button>
        ${ext ? `<a class="uo-btn uo-btn-sm" href="${esc(ext)}" target="_blank" rel="noopener">Source ↗</a>` : ""}
        ${(!isCluster || firstDatasetId) ? `<button type="button" class="uo-btn uo-btn-sm" data-uo-detail="${esc(fullTarget)}">Full</button>` : ""}
      </div>
      ${isCluster && clusterDatasets.length ? clusterDatasets.map((ds) => `<div class="uo-card"><div class="uo-card-body" style="padding:10px 12px;gap:5px;">
        <div class="uo-card-top"><span class="uo-badge b-blue">DATASET</span></div>
        <h3 style="font-size:13px">${esc(ds.title)}</h3>
        <button type="button" class="uo-btn uo-btn-sm uo-btn-ghost" data-uo-detail="dataset:${esc(ds.id)}">Inspect →</button>
      </div></div>`).join("") : ""}
      ${projs.map((p) => `<div class="uo-card"><div class="uo-card-body" style="padding:10px 12px;gap:5px;">
        <div class="uo-card-top"><span class="uo-badge b-blue">${esc(p.status || "—")}</span></div>
        <h3 style="font-size:13px">${esc(p.title)}</h3>
        <button type="button" class="uo-btn uo-btn-sm uo-btn-ghost" data-uo-detail="project:${esc(p.project_id)}">Inspect →</button>
      </div></div>`).join("")}`;
  }

  function openRouteInspector(id) {
    const r = (STATE.data.map?.routes || []).find((x) => String(x.id) === String(id));
    if (!r) return;
    document.getElementById("uo-inspector").hidden = false;
    document.getElementById("uo-inspector-kicker").textContent = "CORRIDOR · WGS84";
    document.getElementById("uo-inspector-title").textContent = r.name;
    const u = safeUrl(r.source_url);
    document.getElementById("uo-inspector-body").innerHTML = `
      <span class="uo-badge b-blue">${esc(r.verification_status || "Sourced")}</span>
      <p class="uo-muted" style="font-size:12.5px;margin:0">${esc(cleanText(r.evidence_summary, 220))}</p>
      <div style="display:flex;gap:8px;">
        ${r.project_id ? `<button type="button" class="uo-btn uo-btn-sm uo-btn-primary" data-uo-detail="project:${esc(r.project_id)}">Project</button>` : ""}
        ${u ? `<a class="uo-btn uo-btn-sm" href="${esc(u)}" target="_blank" rel="noopener">Source ↗</a>` : ""}
      </div>`;
  }

  async function openDetail(type, id) {
    const dlg = document.getElementById("detail-dialog");
    document.getElementById("detail-kicker").textContent = String(type).toUpperCase();
    document.getElementById("detail-title").textContent = "Loading…";
    document.getElementById("detail-body").innerHTML = "";
    if (!dlg.open) dlg.showModal();
    try {
      const path = ["project", "organization", "research", "place", "dataset-cluster"].includes(type)
        ? `/atlas/detail?type=${encodeURIComponent(type)}&id=${encodeURIComponent(id)}`
        : `/detail?type=${encodeURIComponent(type)}&id=${encodeURIComponent(id)}`;
      const d = await api(path);
      const ttl = d.title || d.name || d.title_original || d.name_original || id;
      document.getElementById("detail-title").textContent = ttl;
      const firstLink = (d.links || []).find((l) => safeUrl(l.url || l.href))?.url || "";
      const srcUrl = safeUrl(d.source_url || d.website_url || d.landing_url || d.website_url_original || d.access_url_original || firstLink);
      const photo = cityPhoto(d.place_id || d.place_name || d.name || "");
      const desc = cleanText(d.evidence_summary || d.description || d.description_original || d.syllabus_description_original || "", 420);
      const kv = [
        ["Sector", d.sector],
        ["Status", d.status],
        ["Category", d.category_original || d.subcategory_original],
        ["Provider", d.provider_original || d.publisher],
        ["Geography", d.geography_original],
        ["Resolution", d.spatial_resolution_original],
        ["Access", d.accessibility_original],
        ["Type", d.organization_type],
        ["Country", d.country || d.country_original],
        ["Date", fmtDate(d.publication_date || d.source_reported_date || d.temporal_coverage_original)],
        ["Format", d.format_original],
        ["Licence", d.licence_original],
      ].filter(([, v]) => v && v !== "—");
      const rels = (d.relations || []).slice(0, 12);
      document.getElementById("detail-body").innerHTML = `
        ${photo ? `<img class="uo-insp-photo" src="${esc(photo)}" alt="${esc(ttl)}">` : ""}
        <div style="display:flex;gap:7px;flex-wrap:wrap;">
          ${d.verification_status ? `<span class="uo-badge b-blue">${esc(d.verification_status)}</span>` : ""}
          <button type="button" class="uo-btn uo-btn-sm ${isPinned(type, id) ? "uo-btn-primary" : ""}" data-uo-pin="${esc(type)}:${esc(id)}" data-uo-pin-lbl="${esc(ttl)}">${isPinned(type, id) ? "★ Pinned" : "☆ Pin"}</button>
          ${srcUrl ? `<a class="uo-btn uo-btn-sm" href="${esc(srcUrl)}" target="_blank" rel="noopener">Source ↗</a>` : ""}
        </div>
        ${desc ? `<p style="margin:0;color:var(--ink-2);font-size:13px">${esc(desc)}</p>` : ""}
        ${kv.length ? `<div class="uo-panel" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:9px;">${kv.map(([k, v]) => `<div><span class="uo-tag" style="font-size:9px">${esc(k)}</span><div style="font-size:12.5px">${esc(v)}</div></div>`).join("")}</div>` : ""}
        ${rels.length ? `<div style="display:flex;flex-wrap:wrap;gap:5px;">${rels.map((r) => `<button type="button" class="uo-chip" data-uo-detail="${esc(r.other_type)}:${esc(r.other_id)}">${esc(r.other_name || r.other_id)}</button>`).join("")}</div>` : ""}`;
    } catch (e) {
      document.getElementById("detail-title").textContent = "Unavailable";
      document.getElementById("detail-body").innerHTML = `<p class="uo-muted">${esc(e.message)}</p>`;
    }
  }

  /* ---- SPOTLIGHT ⌘K PALETTE ---- */
  function openPalette(prefill = "") {
    const dlg = document.getElementById("uo-palette"), inp = document.getElementById("uo-palette-input");
    if (!dlg || !inp) return;
    if (!dlg.open) dlg.showModal();
    inp.value = prefill;
    STATE.ui.paletteIdx = 0;
    renderPalette(prefill);
    setTimeout(() => inp.focus(), 10);
  }
  function renderPalette(qRaw) {
    const q = String(qRaw || "").trim().toLowerCase();
    const out = [
      { k: "CMD", g: "Commands", t: "Sync Live Feeds", s: "RSS + World Bank + OpenAlex", run: () => syncNow(false) },
      { k: "CMD", g: "Commands", t: "Toggle Theme", s: STATE.theme === "dark" ? "Switch to light mode" : "Switch to dark mode", run: () => applyTheme(STATE.theme === "dark" ? "light" : "dark") },
      { k: "CMD", g: "Commands", t: "Fly to India", s: "Survey of India 1:16m", run: () => { setLens("command"); fly("india"); } },
      { k: "CMD", g: "Commands", t: "3D Globe", s: "Interactive orthographic", run: () => { setLens("command"); STATE.map.mode = "globe"; redrawMap(); } },
      { k: "TAB", g: "Navigation", t: "01 World Map", s: "Global projects, cities & layers", run: () => setLens("command") },
      { k: "TAB", g: "Navigation", t: "02 News & Projects", s: "Live feeds, megaprojects & research", run: () => setLens("pulse") },
      { k: "TAB", g: "Navigation", t: "03 Schools & Labs", s: "Centres, AMRUT labs, schools & subjects", run: () => setLens("network") },
      { k: "TAB", g: "Navigation", t: "04 Data Library", s: "1,652 spatial datasets & 74 portals", run: () => setLens("vault") },
      { k: "TAB", g: "Navigation", t: "05 Planning Tools", s: "16 URDPFI, NBC & NACTO calculators", run: () => setLens("lab") },
      { k: "TAB", g: "Navigation", t: "06 My Workspace", s: "Saved pins, collections & backups", run: () => setLens("desk") },
    ].filter((x) => !q || (x.t + " " + x.s + " " + x.g).toLowerCase().includes(q));
    if (q) {
      for (const [id, lbl] of [["far","FAR / FSI"],["setback","Setbacks"],["parking","Parking"],["water","Water LPCD"],["waste","Solid Waste"],["green","Open Space"],["row","Road ROW"],["pop","Population"],["tod","TOD Hub"],["city15","15-Min City"],["climate","Heat & CO2"],["storm","Runoff"],["shadow","Solar Shadow"],["corridor","Lane PHPDT"],["landuse","Land-Use Mix"],["rwh","Rain Harvest"]]) {
        if ((id + " " + lbl + " model calculator").toLowerCase().includes(q)) {
          out.push({ k: "MODEL", g: "Models", t: lbl, s: "Open interactive model", run: () => { STATE.ui.labTool = id; setLens("lab"); } });
        }
      }
      for (const pl of STATE.data.places) if (pl.name.toLowerCase().includes(q)) out.push({ k: "CITY", g: "Cities", t: pl.name, s: pl.country_code, run: () => { setLens("command"); const xy = mapXY(pl.longitude, pl.latitude); STATE.map.mode = "map"; STATE.map.zoom = 5; STATE.map.cx = xy[0]; STATE.map.cy = xy[1]; redrawMap(); openPlaceInspector(pl.place_id); } });
      for (const p of STATE.data.projects) if ((p.title + " " + (p.place_name || "")).toLowerCase().includes(q)) out.push({ k: "PROJ", g: "Projects", t: p.title, s: p.place_name || p.status, run: () => openDetail("project", p.project_id) });
      for (const o of STATE.data.organizations) if ((o.name + " " + (o.country || "")).toLowerCase().includes(q)) out.push({ k: "ORG", g: "Centres & Labs", t: o.name, s: o.country || o.organization_type, run: () => openDetail("organization", o.organization_id) });
      for (const n of STATE.data.news) if (n.title.toLowerCase().includes(q)) out.push({ k: "NEWS", g: "Pulse News", t: n.title, s: n.source_name, run: () => { const u = safeUrl(n.source_url); if (u) window.open(u, "_blank", "noopener"); } });
    }
    STATE.ui.paletteItems = out.slice(0, 18);
    const box = document.getElementById("uo-palette-results");
    if (!box) return;
    if (!STATE.ui.paletteItems.length) { box.innerHTML = `<div class="uo-empty">No matches for “${esc(qRaw)}”</div>`; return; }
    let lastGroup = "", html = "";
    STATE.ui.paletteItems.forEach((it, i) => {
      if (it.g !== lastGroup) { html += `<div class="uo-pal-group">${esc(it.g)}</div>`; lastGroup = it.g; }
      const sel = i === STATE.ui.paletteIdx;
      html += `<button type="button" role="option" aria-selected="${sel}" class="uo-pal-item ${sel ? "is-sel" : ""}" data-uo-pal-i="${i}"><div><strong>${esc(it.t)}</strong><small>${esc(it.s)}</small></div><span class="uo-pal-meta"><span class="uo-badge b-blue">${it.k}</span>${sel ? `<kbd class="uo-pal-enter">↵</kbd>` : ""}</span></button>`;
    });
    box.innerHTML = html;
  }

  /* ---- SYNC & EXPORTS ---- */
  async function syncNow(auto = false) {
    const btn = document.getElementById("uo-sync-btn"), lbl = document.getElementById("uo-sync-label");
    try {
      if (!auto) { btn?.classList.add("is-syncing"); if (lbl) lbl.textContent = "Syncing"; }
      const r = await api("/atlas/refresh", { method: "POST", body: JSON.stringify({ auto, trigger: auto ? "app-open" : "manual-ui" }) });
      if (r.skipped) { if (!auto) toast("Up to date"); btn?.classList.remove("is-syncing"); if (lbl) lbl.textContent = "Sync"; return; }
      clearInterval(STATE.ui.syncTimer);
      STATE.ui.syncTimer = setInterval(async () => {
        try {
          const st = await api("/atlas/refresh/status");
          STATE.data.refreshStatus = st;
          if (!st.running) {
            clearInterval(STATE.ui.syncTimer);
            btn?.classList.remove("is-syncing");
            if (lbl) lbl.textContent = "Synced";
            await hydrateCore();
            renderLens();
            if (!auto) toast("Synced · " + (st.latest?.summary || "Done"));
          }
        } catch { clearInterval(STATE.ui.syncTimer); btn?.classList.remove("is-syncing"); }
      }, 2200);
    } catch (e) { btn?.classList.remove("is-syncing"); if (!auto) toast(e.message); }
  }

  function fly(k) {
    const r = REGIONS[k] || REGIONS.world;
    Object.assign(STATE.map, { region: k, zoom: r.zoom, cx: r.cx, cy: r.cy, rotLon: r.rotLon, rotLat: r.rotLat });
    document.querySelectorAll("[data-uo-region]").forEach((b) => b.classList.toggle("is-active", b.dataset.uoRegion === k));
    redrawMap();
  }

  function exportGeoJSON() {
    const enabled = Object.entries(STATE.map.layers).filter(([k, v]) => v && k !== "routes").map(([k]) => k);
    const features = [];
    for (const f of STATE.data.map?.items || []) {
      if (isCountryRef(f) || !f.layers?.some((l) => enabled.includes(l))) continue;
      if (!Number.isFinite(+f.longitude) || !Number.isFinite(+f.latitude)) continue;
      features.push({ type: "Feature", id: f.id, geometry: { type: "Point", coordinates: [+f.longitude, +f.latitude] }, properties: { name: f.name, counts: f.counts } });
    }
    if (STATE.map.layers.routes) for (const r of STATE.data.map?.routes || []) features.push({ type: "Feature", id: r.id, geometry: r.geometry, properties: { name: r.name } });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify({ type: "FeatureCollection", features })], { type: "application/geo+json" }));
    a.download = `meridian-${new Date().toISOString().slice(0, 10)}.geojson`;
    a.click();
    toast(`Exported ${features.length} features`);
  }

  function exportProjectsCSV(items) {
    const cols = ["title", "sector", "status", "place_name", "verification_status", "source_url"];
    const csv = [cols.join(","), ...items.map((p) => cols.map((c) => `"${String(p[c] ?? "").replace(/"/g, '""')}"`).join(","))].join("\r\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob(["\uFEFF" + csv], { type: "text/csv;charset=utf-8" }));
    a.download = `meridian-projects-${new Date().toISOString().slice(0, 10)}.csv`;
    a.click();
    toast(`CSV ready (${items.length})`);
  }

  async function hydrateCore() {
    const [sum, asum, map, projs, orgs, res, news, rst, personal, places, media, world, india] = await Promise.all([
      api("/summary").catch(() => null),
      api("/atlas/summary").catch(() => null),
      api("/atlas/map").catch(() => null),
      api("/atlas/projects").catch(() => ({ items: [] })),
      api("/atlas/organizations").catch(() => ({ items: [] })),
      api("/atlas/research").catch(() => ({ items: [] })),
      api("/atlas/news?limit=250").catch(() => ({ items: [] })),
      api("/atlas/refresh/status").catch(() => null),
      api("/personal").catch(() => ({ bookmarks: [], collections: [], activity: [] })),
      api("/atlas/places").catch(() => ({ items: [] })),
      Object.keys(STATE.data.cityMedia || {}).length ? null : fetch("/frontend/assets/city-media.json").then((r) => r.ok ? r.json() : {}).catch(() => ({})),
      STATE.data.worldGeo ? null : fetch("/frontend/assets/natural-earth-admin0-countries.geojson").then((r) => r.ok ? r.json() : null).catch(() => null),
      STATE.data.indiaGeo ? null : fetch("/frontend/assets/india-outline-survey-of-india.geojson").then((r) => r.ok ? r.json() : null).catch(() => null),
    ]);
    if (sum) STATE.data.summary = sum;
    if (asum) STATE.data.atlasSummary = asum;
    if (map) STATE.data.map = map;
    STATE.data.projects = projs?.items || [];
    STATE.data.organizations = orgs?.items || [];
    STATE.data.research = res?.items || [];
    STATE.data.news = news?.items || [];
    if (rst) STATE.data.refreshStatus = rst;
    const localPins = readLocalPins();
    const serverPins = personal?.bookmarks || [];
    const mergedPins = localPins.length ? localPins : serverPins;
    STATE.data.personal = { ...(personal || { collections: [], activity: [] }), bookmarks: mergedPins };
    STATE.data.places = places?.items || [];
    if (media && Object.keys(media).length) STATE.data.cityMedia = media;
    if (world) { STATE.data.worldGeo = world; STATE.data.worldPathCache = null; }
    if (india) { STATE.data.indiaGeo = india; STATE.data.indiaPathCache = null; }
  }

  /* ---- EVENTS ---- */
  document.addEventListener("click", (e) => {
    const t = e.target;
    const lb = t.closest("[data-uo-lens]");
    if (lb) return setLens(lb.dataset.uoLens);
    const jb = t.closest("[data-uo-jump]");
    if (jb) {
      const [l, tab] = jb.dataset.uoJump.split(":");
      if (l === "pulse" && tab) STATE.ui.pulseTab = tab;
      if (l === "network" && tab) STATE.ui.networkTab = tab;
      return setLens(l);
    }
    const act = t.closest("[data-uo-action]")?.dataset.uoAction;
    if (act === "open-palette") return openPalette();
    if (act === "close-palette") return document.getElementById("uo-palette")?.close();
    if (act === "close-dialog") return document.getElementById("detail-dialog")?.close();
    if (act === "close-inspector") return closeInspector();
    if (act === "close-add-project") return document.getElementById("uo-add-project")?.close();
    if (act === "close-lightbox") return document.getElementById("uo-lightbox")?.close();
    if (act === "open-add-project") return document.getElementById("uo-add-project")?.showModal();
    if (act === "sync-now") return syncNow(false);
    if (act === "export-geojson") return exportGeoJSON();
    const mb = t.closest("[data-uo-map]");
    if (mb) {
      const v = mb.dataset.uoMap;
      if (v === "mode:map") { STATE.map.mode = "map"; STATE.map.zoom = 1.08; return renderCommand(); }
      if (v === "mode:globe") { STATE.map.mode = "globe"; STATE.map.zoom = 1.05; return renderCommand(); }
      if (v === "in") STATE.map.zoom = Math.min(12, STATE.map.zoom * 1.45);
      if (v === "out") STATE.map.zoom = Math.max(1, STATE.map.zoom / 1.45);
      if (v === "reset") return fly("world");
      if (v === "wheel") { STATE.map.wheelZoom = !STATE.map.wheelZoom; mb.setAttribute("aria-pressed", String(STATE.map.wheelZoom)); return; }
      return redrawMap();
    }
    const rg = t.closest("[data-uo-region]");
    if (rg) return fly(rg.dataset.uoRegion);
    const ly = t.closest("[data-uo-layer]");
    if (ly) { STATE.map.layers[ly.dataset.uoLayer] = !STATE.map.layers[ly.dataset.uoLayer]; ly.classList.toggle("is-on", STATE.map.layers[ly.dataset.uoLayer]); return redrawMap(); }
    const cl = t.closest("[data-uo-cluster]");
    if (cl) { STATE.map.cx = +cl.dataset.cx; STATE.map.cy = +cl.dataset.cy; STATE.map.zoom = Math.min(8, Math.max(STATE.map.zoom * 2.2, 4.3)); return redrawMap(); }
    const mk = t.closest("[data-uo-marker]");
    if (mk) return openPlaceInspector(mk.dataset.uoMarker);
    const rt = t.closest("[data-uo-route]");
    if (rt) return openRouteInspector(rt.dataset.uoRoute);
    const lbImg = t.closest("[data-uo-lightbox]");
    if (lbImg) return openLightbox(lbImg.dataset.uoLightbox, lbImg.dataset.uoLbTitle);
    const tabPop = t.closest("#uo-tab-pop");
    if (tabPop) { tabPop.hidden = true; return; }
    const dt = t.closest("[data-uo-detail]");
    if (dt) { const [ty, ...rest] = dt.dataset.uoDetail.split(":"); return openDetail(ty, rest.join(":")); }
    const pn = t.closest("[data-uo-pin]");
    if (pn) { const [ty, ...rest] = pn.dataset.uoPin.split(":"); return togglePin(ty, rest.join(":"), pn.dataset.uoPinLbl || ""); }
    const pi = t.closest("[data-uo-pal-i]");
    if (pi) { const it = STATE.ui.paletteItems[+pi.dataset.uoPalI]; document.getElementById("uo-palette")?.close(); it?.run?.(); }
  });

  // Mouse-tracked spotlight border glow (Linear/Vercel sheen)
  document.addEventListener("pointermove", (e) => {
    const card = e.target.closest?.(".uo-card");
    if (!card) return;
    const rc = card.getBoundingClientRect();
    card.style.setProperty("--mx", (e.clientX - rc.left) + "px");
    card.style.setProperty("--my", (e.clientY - rc.top) + "px");
  }, { passive: true });

  document.addEventListener("keydown", (e) => {
    const tag = (e.target?.tagName || "").toLowerCase();
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); return openPalette(); }
    if (e.key === "/" && !["input", "textarea", "select"].includes(tag)) { e.preventDefault(); return openPalette(); }
    const pd = document.getElementById("uo-palette");
    if (pd?.open) {
      if (e.key === "ArrowDown") { e.preventDefault(); STATE.ui.paletteIdx = Math.min(STATE.ui.paletteItems.length - 1, STATE.ui.paletteIdx + 1); renderPalette(document.getElementById("uo-palette-input").value); }
      else if (e.key === "ArrowUp") { e.preventDefault(); STATE.ui.paletteIdx = Math.max(0, STATE.ui.paletteIdx - 1); renderPalette(document.getElementById("uo-palette-input").value); }
      else if (e.key === "Enter" && STATE.ui.paletteItems[STATE.ui.paletteIdx]) { e.preventDefault(); const it = STATE.ui.paletteItems[STATE.ui.paletteIdx]; pd.close(); it.run?.(); }
      return;
    }
    if (e.key === "Escape") closeInspector();
  });

  document.addEventListener("DOMContentLoaded", async () => {
    const spTheme = new URLSearchParams(location.search).get("theme");
    applyTheme(spTheme === "light" || spTheme === "dark" ? spTheme : STATE.theme);
    document.getElementById("theme-toggle")?.addEventListener("click", () => applyTheme(STATE.theme === "dark" ? "light" : "dark"));
    document.getElementById("global-search")?.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); openPalette(e.target.value); e.target.value = ""; } });
    document.getElementById("uo-palette-input")?.addEventListener("input", (e) => { STATE.ui.paletteIdx = 0; renderPalette(e.target.value); });
    document.getElementById("uo-add-project-form")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        await api("/atlas/projects", { method: "POST", body: JSON.stringify(Object.fromEntries(new FormData(e.target).entries())) });
        document.getElementById("uo-add-project")?.close(); e.target.reset(); toast("Project added");
        await hydrateCore(); renderLens();
      } catch (err) { toast(err.message); }
    });
    // State-aware topbar scroll elevation (primer/css + Chrome Modern Web Guidance)
    window.addEventListener("scroll", () => {
      document.querySelector(".uo-topbar")?.classList.toggle("is-scrolled", window.scrollY > 12);
    }, { passive: true });
    // Quick keyboard shortcuts: keys 1-6 switch primary sections when not typing
    document.addEventListener("keydown", (e) => {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      const tag = (e.target?.tagName || "").toLowerCase();
      if (["input", "textarea", "select"].includes(tag) || e.target?.isContentEditable) return;
      if (document.querySelector("dialog[open]")) return;
      const idx = Number(e.key) - 1;
      if (idx >= 0 && idx < NAV_ORDER.length) {
        e.preventDefault();
        setLens(NAV_ORDER[idx][0]);
      }
    });
    STATE.lens = readRoute();
    setLens(STATE.lens, false);
    await hydrateCore();
    renderLens();
    setTimeout(() => syncNow(true), 1200);
  });
})();
