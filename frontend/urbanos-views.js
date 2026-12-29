/* ============================================================================
   MERIDIAN 5.0 — Pictorial Lens Views
   • Labs (54) with official AMRUT 2.0 Labs & Centres + SVG pictorial banners
   • Schools (81) with INLINE course classification, degree pills, mini domain
     bars, domain filters & spring Classification Donut Modal (1,151 courses)
   • Learning (150) with restored Kind chips, 23 Categories, Levels & real
     local planning infographics lightbox gallery
   • Models (12) pictorial interactive planning calculators (3D Isometric FAR,
     Setbacks, Parking icons, Water Tank, Waste Bins, Tree Grid, Street ROW,
     Population Curve, TOD, 15-Min Radar, Heat/CO₂, Stormwater Runoff)
   ============================================================================ */
(() => {
  "use strict";
  const U = () => window.UO;

  const G = {
    orange: "linear-gradient(135deg,#ea580c,#f97316)",
    blue: "linear-gradient(135deg,#0284c7,#38bdf8)",
    purple: "linear-gradient(135deg,#7e22ce,#a855f7)",
    cyan: "linear-gradient(135deg,#0891b2,#22d3ee)",
    gold: "linear-gradient(135deg,#d97706,#eab308)",
    pink: "linear-gradient(135deg,#db2777,#ec4899)",
    indigo: "linear-gradient(135deg,#4f46e5,#818cf8)",
    amrut: "linear-gradient(135deg,#ea580c,#eab308)",
  };

  /* ---------- Course Domain Classification (DB tag + keyword fallback) ---------- */
  const DOM_RULES = [
    ["GIS & RS", "#38bdf8", /\bgis\b|remote sensing|geoinform|geospatial|spatial analys|cartograph|lidar|photogram/i],
    ["Transport", "#f97316", /transport|mobility|traffic|transit|road|street|logistics|highway|metro|pedestrian/i],
    ["Urban Design", "#ec4899", /urban design|morpholog|site plan|landscape|public space|heritage|conservation|form/i],
    ["Housing", "#a855f7", /housing|settlement|slum|communit|equit|gender|affordab/i],
    ["Climate", "#14b8a6", /climate|resilien|disaster|flood|heat|carbon|sustainab/i],
    ["Environment", "#22c55e", /environment|ecolog|water|sanitation|waste|pollution|biodivers|energy/i],
    ["Governance", "#6366f1", /law|govern|policy|legislat|institut|management|municipal|act|ethics/i],
    ["Economics", "#eab308", /econom|financ|valuat|real estate|budget|market|land\s+econom|fiscal/i],
    ["Infra", "#06b6d4", /infrastruct|utilit|drainage|sewer|supply|service|smart city/i],
    ["Studio", "#f43f5e", /studio|thesis|dissertation|practicum|project|workshop|internship/i],
    ["Analytics", "#8b5cf6", /statistic|method|quantitat|model|research|econometric|survey|demograph|population/i],
    ["Planning Core", "#60a5fa", /urban|regional|master plan|local area|development plan|land use|zoning|theory|history|settlement/i],
  ];
  const DOM_COLOR = Object.fromEntries(DOM_RULES.map(([n, c]) => [n, c]));

  function classifyCourseDomain(c) {
    const raw = String(c.domains || "").trim();
    if (raw) {
      const m = DOM_RULES.find(([n]) => raw.toLowerCase().includes(n.split(" ")[0].toLowerCase()));
      if (m) return m[0];
    }
    const text = [c.course_type_original, c.course_title_original, c.syllabus_description_original].join(" ");
    for (const [name, , rx] of DOM_RULES) if (rx.test(text)) return name;
    return "Planning Core";
  }

  function degreeTag(progName) {
    const s = String(progName || "");
    if (/integrated/i.test(s)) return "Int. Plan";
    if (/b\.?\s*plan|bachelor of plan/i.test(s)) return "B.Plan";
    if (/m\.?\s*plan|master of plan/i.test(s)) return "M.Plan";
    if (/murp/i.test(s)) return "MURP";
    if (/m\.?\s*arch/i.test(s)) return "M.Arch";
    if (/b\.?\s*arch/i.test(s)) return "B.Arch";
    if (/ph\.?\s*d|doctor/i.test(s)) return "PhD";
    if (/m\.?\s*sc|master of science/i.test(s)) return "M.Sc";
    if (/m\.?\s*tech/i.test(s)) return "M.Tech";
    return s.split(" ")[0].slice(0, 10) || "Prog";
  }

  /* ---------- Pictorial Mini SVG Art for Lab Cards ---------- */
  function labSvgArt(visual, title) {
    const k = String(visual || title || "").toLowerCase();
    const bg = k.includes("amrut") ? ["#2c1506", "#5a280a", "#f97316"]
      : k.includes("geo") || k.includes("gis") ? ["#061c33", "#0b365a", "#38bdf8"]
      : k.includes("mob") ? ["#1f1333", "#3b1d60", "#a855f7"]
      : k.includes("nat") ? ["#062126", "#0b4246", "#22d3ee"]
      : k.includes("mat") || k.includes("cons") ? ["#291b06", "#4f340a", "#eab308"]
      : k.includes("civic") ? ["#2a0e22", "#521a3f", "#ec4899"]
      : ["#0d1935", "#1c3363", "#6366f1"];
    const motif = k.includes("geo") || k.includes("gis")
      ? `<path d="M20 66 L70 30 L125 50 L185 18 L250 42 L300 22" fill="none" stroke="${bg[2]}" stroke-width="3"/><circle cx="125" cy="50" r="5" fill="#fff"/><circle cx="185" cy="18" r="5" fill="${bg[2]}"/>`
      : k.includes("mob")
      ? `<rect x="42" y="42" width="76" height="22" rx="6" fill="${bg[2]}" opacity=".8"/><circle cx="62" cy="68" r="6" fill="#fff"/><circle cx="98" cy="68" r="6" fill="#fff"/><path d="M135 55 H290" stroke="${bg[2]}" stroke-width="3" stroke-dasharray="8 6"/>`
      : k.includes("nat")
      ? `<path d="M10 66 Q90 36 160 58 T310 42" fill="none" stroke="${bg[2]}" stroke-width="4"/><circle cx="95" cy="30" r="14" fill="${bg[2]}" opacity=".55"/><circle cx="215" cy="26" r="18" fill="${bg[2]}" opacity=".45"/>`
      : k.includes("mat") || k.includes("cons")
      ? `<rect x="122" y="20" width="76" height="44" rx="4" fill="none" stroke="${bg[2]}" stroke-width="3"/><path d="M122 38 H198 M160 20 V64" stroke="${bg[2]}" stroke-width="2" opacity=".7"/>`
      : `<rect x="34" y="40" width="28" height="36" fill="${bg[2]}" opacity=".65"/><rect x="70" y="22" width="32" height="54" fill="${bg[2]}" opacity=".85"/><rect x="112" y="34" width="24" height="42" fill="${bg[2]}" opacity=".5"/><rect x="148" y="16" width="38" height="60" fill="${bg[2]}" opacity=".9"/><rect x="196" y="44" width="26" height="32" fill="${bg[2]}" opacity=".6"/>`;
    return `<svg class="uo-lab-art" viewBox="0 0 320 84" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <defs><linearGradient id="lg${bg[2].slice(1)}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="${bg[0]}"/><stop offset="1" stop-color="${bg[1]}"/></linearGradient></defs>
      <rect width="320" height="84" fill="url(#lg${bg[2].slice(1)})"/>
      <g opacity=".18" stroke="#fff" stroke-width="0.7"><path d="M0 28H320M0 56H320M64 0V84M128 0V84M192 0V84M256 0V84"/></g>
      ${motif}
    </svg>`;
  }

  function tally(arr, fn) {
    const m = {};
    for (const x of arr || []) { const k = fn(x) || "Other"; m[k] = (m[k] || 0) + 1; }
    return Object.entries(m).sort((a, b) => b[1] - a[1]);
  }
  function bars(entries, grad = G.blue, attr = "") {
    const max = Math.max(1, ...entries.map(([, v]) => v));
    return `<div class="uo-bars">${entries.slice(0, 7).map(([lbl, v]) => `
      <button type="button" class="uo-bar" ${attr ? `${attr}="${U().esc(lbl)}"` : ""}>
        <span class="uo-bar-lbl">${U().esc(lbl)}</span>
        <span class="uo-bar-tr"><i class="uo-bar-fl" style="width:${Math.max(4, Math.round(v / max * 100))}%;background:${grad}"></i></span>
        <span class="uo-bar-n">${U().fmtNum(v)}</span>
      </button>`).join("")}</div>`;
  }
  function donut(entries, total, customCols = null) {
    const cols = customCols || ["#38bdf8", "#a855f7", "#f97316", "#22d3ee", "#eab308", "#ec4899"];
    const r = 44, c = 2 * Math.PI * r; let off = 0;
    const arcs = entries.slice(0, 8).map(([l, v], i) => {
      const len = (total ? v / total : 0) * c;
      const col = customCols ? (DOM_COLOR[l] || cols[i % cols.length]) : cols[i % cols.length];
      const s = `<circle cx="58" cy="58" r="${r}" fill="none" stroke="${col}" stroke-width="14" stroke-dasharray="${len.toFixed(1)} ${c.toFixed(1)}" stroke-dashoffset="${(-off).toFixed(1)}" transform="rotate(-90 58 58)"/>`;
      off += len; return s;
    }).join("");
    return `<div style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;">
      <svg width="116" height="116" viewBox="0 0 116 116" style="flex-shrink:0">
        <circle cx="58" cy="58" r="${r}" fill="none" stroke="var(--bg-elev)" stroke-width="14"/>${arcs}
        <text x="58" y="62" text-anchor="middle" fill="var(--ink)" font-family="Space Grotesk,sans-serif" font-size="20" font-weight="700">${total}</text>
      </svg>
      <div style="flex:1;min-width:140px;display:flex;flex-direction:column;gap:5px;">
        ${entries.slice(0, 8).map(([l, v], i) => {
          const col = customCols ? (DOM_COLOR[l] || cols[i % cols.length]) : cols[i % cols.length];
          return `<div style="display:flex;align-items:center;gap:7px;font-size:11.5px;"><i style="width:8px;height:8px;border-radius:3px;background:${col};flex-shrink:0"></i><span style="flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--ink-2)">${U().esc(l)}</span><strong class="uo-mono">${v}</strong></div>`;
        }).join("")}
      </div>
    </div>`;
  }
  function cardHead(photo, grad, glyph, title) {
    const icon = photo
      ? `<img class="uo-card-thumb" src="${U().esc(photo)}" alt="" loading="lazy">`
      : `<div class="uo-card-glyph" style="background:${grad}">${glyph}</div>`;
    return `<div class="uo-card-head-media">${icon}<h3 style="flex:1;min-width:0">${U().esc(title)}</h3></div>`;
  }
  function band(grad) { return `<div class="uo-card-band" style="background:${grad}"></div>`; }
  const uiIc = (d) => `<svg class="uo-tab-ic" viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
  const TAB_IC = {
    news:      uiIc(`<path d="M13 2 3 14h8l-1 8 10-12h-8z"/>`),
    projects:  uiIc(`<polygon points="12 2 21 7 21 17 12 22 3 17 3 7"/><path d="M12 12 21 7M12 12v10M12 12 3 7"/>`),
    research:  uiIc(`<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>`),
    infra:     uiIc(`<rect x="3" y="4" width="18" height="16" rx="1"/><path d="M3 10h18M9 4v16M15 10v10"/>`),
    sync:      uiIc(`<path d="M21 12a9 9 0 1 1-2.64-6.36"/><path d="M21 3v6h-6"/>`),
    centres:   uiIc(`<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3"/>`),
    labs:      uiIc(`<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.7 3h10.6a2 2 0 0 0 1.7-3l-5-9V3"/><path d="M7 15h10"/>`),
    schools:   uiIc(`<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c0 2 3 3 6 3s6-1 6-3v-5"/>`),
    curricula: uiIc(`<path d="M4 6h16M4 12h16M4 18h10"/>`),
    learning:  uiIc(`<rect x="3" y="4" width="18" height="16" rx="2"/><polygon points="10 9 16 12 10 15" fill="currentColor" stroke="none"/>`),
    datasets:  uiIc(`<ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v6c0 1.66 3.58 3 8 3s8-1.34 8-3V6M4 12v6c0 1.66 3.58 3 8 3s8-1.34 8-3v-6"/>`),
    sources:   uiIc(`<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a13 13 0 0 1 0 18M12 3a13 13 0 0 0 0 18"/>`),
    discovery: uiIc(`<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>`),
    pins:      uiIc(`<path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/>`),
    changes:   uiIc(`<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>`),
    reviews:   uiIc(`<path d="M12 9v4M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>`),
  };
  function stab(id, icon, label, count, active, grad, glow, attr, darkText = false) {
    const ic = TAB_IC[id] || icon;
    return `<button type="button" class="uo-stab ${active ? "is-active" : ""} ${darkText ? "t-dark" : ""}" style="--tab-grad:${grad};--tab-glow:${glow}" ${attr}="${id}">${ic}<span>${label}</span>${count !== "" ? `<em>${count}</em>` : ""}</button>`;
  }

  /* ============================================================================
     PULSE — News · Projects · Research · India Infra · Feeds
     ============================================================================ */
  async function renderPulse(host = document.getElementById("module-view")) {
    const { STATE, esc, safeUrl, fmtNum, fmtDate, cityPhoto } = U();
    const tab = STATE.ui.pulseTab || "news";
    const news = STATE.data.news || [], projects = STATE.data.projects || [], research = STATE.data.research || [], rst = STATE.data.refreshStatus || {};
    if (tab === "infra" && !STATE.data.pulse) STATE.data.pulse = await U().api("/atlas/infrastructure-pulse").catch(() => ({ sectors: [] }));

    const strip = `<div class="uo-subtabs">
      ${stab("news", "⚡", "News", news.length, tab === "news", G.orange, "rgba(249,115,22,0.38)", "data-uo-pt")}
      ${stab("projects", "◈", "Projects", projects.length, tab === "projects", G.indigo, "rgba(99,102,241,0.38)", "data-uo-pt")}
      ${stab("research", "✦", "Research", research.length, tab === "research", G.purple, "rgba(168,85,247,0.38)", "data-uo-pt")}
      ${stab("infra", "▤", "Infra", STATE.data.pulse?.project_count_total || "MoSPI", tab === "infra", G.blue, "rgba(56,189,248,0.38)", "data-uo-pt")}
      ${stab("sync", "↻", "Feeds", (rst.history || []).length, tab === "sync", G.cyan, "rgba(34,211,238,0.36)", "data-uo-pt")}
    </div>`;

    let body = "";
    if (tab === "news") {
      const topics = [...new Set(news.map((n) => n.topic).filter(Boolean))].sort();
      const sources = [...new Set(news.map((n) => n.source_name).filter(Boolean))].sort();
      body = `
        <div id="uo-pulse-city-reel"></div>
        <div class="uo-chips">
          <button type="button" class="uo-chip ${!STATE.ui.newsTopic ? "is-active" : ""}" data-uo-nt="">All</button>
          ${topics.map((t) => `<button type="button" class="uo-chip ${STATE.ui.newsTopic === t ? "is-active" : ""}" data-uo-nt="${esc(t)}">${esc(t)}</button>`).join("")}
        </div>
        <div class="uo-filters">
          <input type="search" id="uo-nq" value="${esc(STATE.ui.newsQ)}" placeholder="Search headlines…">
          <select id="uo-ns"><option value="">All ${sources.length} sources</option>${sources.map((s) => `<option ${s === STATE.ui.newsSource ? "selected" : ""}>${esc(s)}</option>`).join("")}</select>
        </div>
        <div class="uo-grid-2 uo-mb">
          <div class="uo-panel"><div class="uo-panel-head"><h3>Topics</h3></div>${bars(tally(news, (x) => x.topic), G.orange, "data-uo-nt")}</div>
          <div class="uo-panel"><div class="uo-panel-head"><h3>Sources (${sources.length})</h3></div>${bars(tally(news, (x) => x.source_name), G.blue, "data-uo-ns-pick")}</div>
        </div>
        <div class="uo-grid-auto" id="uo-news-grid"></div>`;
    } else if (tab === "projects") {
      const sectors = [...new Set(projects.map((p) => p.sector).filter(Boolean))].sort();
      const statuses = [...new Set(projects.map((p) => p.status).filter(Boolean))].sort();
      body = `
        <div class="uo-grid-2 uo-mb">
          <div class="uo-panel"><div class="uo-panel-head"><h3>Status</h3></div>${donut(tally(projects, (p) => p.status), projects.length)}</div>
          <div class="uo-panel"><div class="uo-panel-head"><h3>Sectors</h3><button type="button" class="uo-btn uo-btn-sm" id="uo-proj-csv">↓ CSV</button></div>${bars(tally(projects, (p) => p.sector), G.indigo, "data-uo-ps-pick")}</div>
        </div>
        <div class="uo-filters">
          <input type="search" id="uo-pq" value="${esc(STATE.ui.projQ)}" placeholder="Search projects, cities…">
          <select id="uo-pst"><option value="">Status</option>${statuses.map((s) => `<option ${s === STATE.ui.projStatus ? "selected" : ""}>${esc(s)}</option>`).join("")}</select>
          <select id="uo-psec"><option value="">Sector</option>${sectors.map((s) => `<option ${s === STATE.ui.projSector ? "selected" : ""}>${esc(s)}</option>`).join("")}</select>
          <select id="uo-pc"><option value="">World</option><option value="IN" ${STATE.ui.projCountry === "IN" ? "selected" : ""}>India</option></select>
          <button type="button" class="uo-btn uo-btn-primary uo-btn-sm" data-uo-action="open-add-project">+ Add</button>
        </div>
        <div class="uo-grid-auto" id="uo-proj-grid"></div>`;
    } else if (tab === "research") {
      body = `<div class="uo-filters"><input type="search" id="uo-rq" value="${esc(STATE.ui.resQ)}" placeholder="Search papers…"></div><div class="uo-grid-auto" id="uo-res-grid"></div>`;
    } else if (tab === "infra") {
      const p = STATE.data.pulse || {}, secs = p.sectors || [];
      body = `<div class="uo-kpis">
          <div class="uo-kpi"><span>Projects</span><strong>${fmtNum(p.project_count_total)}</strong></div>
          <div class="uo-kpi"><span>Cost (Cr)</span><strong>₹${fmtNum(Math.round((p.original_cost_total || 0) / 1000))}k</strong></div>
          <div class="uo-kpi"><span>Snapshot</span><strong>${esc(p.latest_month || "—")}</strong></div>
        </div>
        <div class="uo-panel uo-mb">${bars(secs.map((s) => [s.sector_name || s.sector, Number(s.project_count || 0)]), G.blue)}</div>
        <div class="uo-table-wrap"><table class="uo-table"><thead><tr><th>Sector</th><th>Count</th><th>Original Cr</th><th>Revised Cr</th><th>Delayed</th></tr></thead>
        <tbody>${secs.map((s) => `<tr><td><strong>${esc(s.sector_name || s.sector)}</strong></td><td class="uo-mono">${fmtNum(s.project_count)}</td><td class="uo-mono">${fmtNum(s.original_cost_cr ?? s.original_cost)}</td><td class="uo-mono">${fmtNum(s.revised_cost_cr ?? s.revised_cost)}</td><td class="uo-mono">${fmtNum(s.delayed_count ?? s.projects_delayed)}</td></tr>`).join("")}</tbody></table></div>`;
    } else {
      body = `<div class="uo-table-wrap"><table class="uo-table"><thead><tr><th>Time</th><th>Trigger</th><th>Status</th><th>+News</th><th>+Proj</th><th>+Res</th></tr></thead>
      <tbody>${(rst.history || []).map((h) => `<tr><td class="uo-mono">${esc(String(h.started_at || "").slice(0, 16).replace("T", " "))}</td><td><span class="uo-badge">${esc(h.trigger_source)}</span></td><td><span class="uo-badge ${h.status === "ok" ? "b-blue" : "b-orange"}">${esc(h.status)}</span></td><td class="uo-mono">${h.new_news ?? 0}</td><td class="uo-mono">${h.new_projects ?? 0}</td><td class="uo-mono">${h.new_research ?? 0}</td></tr>`).join("")}</tbody></table></div>`;
    }

    const pulseLbl = { news: "Live News", projects: "Projects", research: "Research", infra: "India Infra", sync: "Feed Sync" }[tab] || "";
    U().updateBreadcrumb(pulseLbl);
    host.innerHTML = `<div class="uo-page"><div class="uo-page-head"><div><h1>News &amp; Projects <span class="uo-arch-index">SECTION 02</span></h1><p class="uo-page-sub">Live global urban planning headlines, megaprojects, India infrastructure &amp; research.</p></div><button type="button" class="uo-btn uo-btn-primary uo-btn-sm" data-uo-action="sync-now">↻ Sync</button></div>${strip}${body}${U().renderPager("pulse")}</div>`;
    if (tab === "news") window.UOArch?.mountCityReel("uo-pulse-city-reel");

    const paintNews = () => {
      const g = document.getElementById("uo-news-grid"); if (!g) return;
      const q = (STATE.ui.newsQ || "").toLowerCase();
      g.innerHTML = news.filter((n) => (!STATE.ui.newsTopic || n.topic === STATE.ui.newsTopic) && (!STATE.ui.newsSource || n.source_name === STATE.ui.newsSource) && (!q || (n.title + " " + n.source_name).toLowerCase().includes(q)))
        .slice(0, 72).map((n, i) => {
          const u = safeUrl(n.source_url);
          return `<article class="uo-card" style="--i:${i % 12}">${band(G.orange)}<div class="uo-card-body">
            <div class="uo-card-top"><span class="uo-badge b-orange">${esc(n.topic || "Urban")}</span><span class="uo-mono uo-muted" style="font-size:10px">${esc(fmtDate(n.published_date))}</span></div>
            <h3>${esc(n.title)}</h3>
            <div class="uo-card-foot"><span class="uo-card-meta">${esc(n.source_name)}</span>${u ? `<a class="uo-link" href="${esc(u)}" target="_blank" rel="noopener">Read ↗</a>` : ""}</div>
          </div></article>`;
        }).join("") || `<div class="uo-empty">No matches</div>`;
    };
    const paintProjects = () => {
      const g = document.getElementById("uo-proj-grid"); if (!g) return;
      const q = (STATE.ui.projQ || "").toLowerCase();
      g.innerHTML = projects.filter((p) => (!STATE.ui.projSector || p.sector === STATE.ui.projSector) && (!STATE.ui.projStatus || p.status === STATE.ui.projStatus) && (STATE.ui.projCountry !== "IN" || p.place_country_code === "IN") && (!q || (p.title + " " + (p.place_name || "") + " " + p.sector).toLowerCase().includes(q)))
        .slice(0, 72).map((p, i) => {
          const u = safeUrl(p.source_url), ph = cityPhoto(p.place_id) || cityPhoto(p.place_name);
          return `<article class="uo-card" data-tilt3d data-tilt-deg="4.5" style="--i:${i % 12}">
            ${ph ? `<div class="uo-card-photo-banner"><img src="${esc(ph)}" alt="${esc(p.place_name || p.title)}" loading="lazy"><span class="uo-card-photo-tag">${esc(p.status)}</span></div>` : `<div class="uo-card-photo-banner">${labSvgArt(/transport|metro|rail|corridor/i.test(p.sector) ? "mob" : /water|sanit|flood/i.test(p.sector) ? "nat" : /climate|green|park/i.test(p.sector) ? "nat" : /gis|digital|smart/i.test(p.sector) ? "geo" : /housing|building/i.test(p.sector) ? "mat" : "civic", p.title).replace('class="uo-lab-art"', 'style="width:100%;height:100%;display:block;"')}<span class="uo-card-photo-tag">${esc(p.status)}</span></div>`}
            <div class="uo-card-body">
              <div class="uo-card-top"><span class="uo-badge b-indigo">${esc(p.place_name || "Global")}</span><span class="uo-badge b-blue">${esc(p.verification_status === "Verified Official" ? "Official" : p.verification_status === "Company-Reported" ? "Company" : "Single")}</span></div>
              <h3>${esc(p.title)}</h3>
              <div class="uo-card-meta">${esc(p.sector)}</div>
              <div class="uo-card-foot"><button type="button" class="uo-btn uo-btn-sm uo-btn-ghost" data-uo-detail="project:${esc(p.project_id)}">Open →</button>${u ? `<a class="uo-link" href="${esc(u)}" target="_blank" rel="noopener">Source ↗</a>` : ""}</div>
            </div></article>`;
        }).join("") || `<div class="uo-empty">No matches</div>`;
    };
    const paintRes = () => {
      const g = document.getElementById("uo-res-grid"); if (!g) return;
      const q = (STATE.ui.resQ || "").toLowerCase();
      g.innerHTML = research.filter((r) => !q || (r.title + " " + (r.publisher || "")).toLowerCase().includes(q))
        .slice(0, 72).map((r, i) => {
          const u = safeUrl(r.source_url);
          return `<article class="uo-card" style="--i:${i % 12}">${band(G.purple)}<div class="uo-card-body">
            <div class="uo-card-top"><span class="uo-badge b-purple">${esc(r.open_access_status || "Paper")}</span><span class="uo-mono uo-muted" style="font-size:10px">${esc(fmtDate(r.publication_date))}</span></div>
            <h3>${esc(r.title)}</h3>
            <div class="uo-card-meta">${esc(r.publisher || "Independent")}</div>
            <div class="uo-card-foot"><button type="button" class="uo-btn uo-btn-sm uo-btn-ghost" data-uo-detail="research:${esc(r.research_id)}">Info →</button>${u ? `<a class="uo-link" href="${esc(u)}" target="_blank" rel="noopener">Paper ↗</a>` : ""}</div>
          </div></article>`;
        }).join("") || `<div class="uo-empty">No matches</div>`;
    };
    if (tab === "news") paintNews();
    if (tab === "projects") paintProjects();
    if (tab === "research") paintRes();

    host.querySelectorAll("[data-uo-pt]").forEach((b) => b.onclick = () => { STATE.ui.pulseTab = b.dataset.uoPt; renderPulse(host); });
    host.querySelectorAll("[data-uo-nt]").forEach((b) => b.onclick = () => { STATE.ui.newsTopic = b.dataset.uoNt; renderPulse(host); });
    host.querySelectorAll("[data-uo-ns-pick]").forEach((b) => b.onclick = () => { STATE.ui.newsSource = b.dataset.uoNsPick; renderPulse(host); });
    host.querySelectorAll("[data-uo-ps-pick]").forEach((b) => b.onclick = () => { STATE.ui.projSector = b.dataset.uoPsPick; renderPulse(host); });
    document.getElementById("uo-nq")?.addEventListener("input", (e) => { STATE.ui.newsQ = e.target.value; paintNews(); });
    document.getElementById("uo-ns")?.addEventListener("change", (e) => { STATE.ui.newsSource = e.target.value; paintNews(); });
    document.getElementById("uo-pq")?.addEventListener("input", (e) => { STATE.ui.projQ = e.target.value; paintProjects(); });
    document.getElementById("uo-pst")?.addEventListener("change", (e) => { STATE.ui.projStatus = e.target.value; paintProjects(); });
    document.getElementById("uo-psec")?.addEventListener("change", (e) => { STATE.ui.projSector = e.target.value; paintProjects(); });
    document.getElementById("uo-pc")?.addEventListener("change", (e) => { STATE.ui.projCountry = e.target.value; paintProjects(); });
    document.getElementById("uo-rq")?.addEventListener("input", (e) => { STATE.ui.resQ = e.target.value; paintRes(); });
    document.getElementById("uo-proj-csv")?.addEventListener("click", () => U().exportProjectsCSV(projects));
  }

  /* ============================================================================
     NETWORK — Centres (176) · Labs (54 incl. AMRUT!) · Schools (81 + Course Classifier!)
               · Courses (1,151) · Learning (150 + Category Filters + Infographics!)
     ============================================================================ */
  async function renderNetwork(host = document.getElementById("module-view")) {
    const { STATE, esc, safeUrl, schoolUrl, classifyRegion } = U();
    const tab = STATE.ui.networkTab || "centres";
    const orgs = STATE.data.organizations || [];
    const labs = window.SCHOOL_SHOWCASE?.facilities || [];
    if (!STATE.data.universities) STATE.data.universities = await U().api("/universities").then((r) => r.items || []).catch(() => []);
    if ((tab === "schools" || tab === "curricula") && !STATE.data.courses) STATE.data.courses = await U().api("/courses").then((r) => r.items || []).catch(() => []);
    if (tab === "learning" && !STATE.data.digitalLearning) STATE.data.digitalLearning = await fetch("/frontend/assets/digital-learning.json").then((r) => r.ok ? r.json() : { items: [] }).catch(() => ({ items: [] }));
    const schools = STATE.data.universities || [];
    const courses = STATE.data.courses || [];

    const strip = `<div class="uo-subtabs">
      ${stab("centres", "◎", "Centres", orgs.length, tab === "centres", G.cyan, "rgba(34,211,238,0.38)", "data-uo-net")}
      ${stab("labs", "⬡", "Labs", labs.length, tab === "labs", G.amrut, "rgba(249,115,22,0.38)", "data-uo-net", true)}
      ${stab("schools", "◆", "Schools", schools.length, tab === "schools", G.purple, "rgba(168,85,247,0.38)", "data-uo-net")}
      ${stab("curricula", "≡", "Subjects", courses.length || 1151, tab === "curricula", G.indigo, "rgba(99,102,241,0.38)", "data-uo-net")}
      ${stab("learning", "▶", "Learning", (STATE.data.digitalLearning?.items || []).length || 150, tab === "learning", G.pink, "rgba(236,72,153,0.38)", "data-uo-net")}
    </div>`;

    let body = "";
    if (tab === "centres") {
      const regions = [...new Set(orgs.map((o) => classifyRegion(o.country)))].sort();
      const types = [...new Set(orgs.map((o) => o.organization_type).filter(Boolean))].sort();
      body = `<div class="uo-grid-2 uo-mb">
          <div class="uo-panel"><div class="uo-panel-head"><h3>Regions</h3></div>${bars(tally(orgs, (o) => classifyRegion(o.country)), G.cyan, "data-uo-or")}</div>
          <div class="uo-panel"><div class="uo-panel-head"><h3>Types</h3></div>${bars(tally(orgs, (o) => o.organization_type), G.purple, "data-uo-ot")}</div>
        </div>
        <div class="uo-filters">
          <input type="search" id="uo-oq" value="${esc(STATE.ui.orgQ)}" placeholder="Search centres, AMRUT, authorities…">
          <select id="uo-or"><option value="">Region</option>${regions.map((r) => `<option ${r === STATE.ui.orgRegion ? "selected" : ""}>${esc(r)}</option>`).join("")}</select>
          <select id="uo-ot"><option value="">Type</option>${types.map((t) => `<option ${t === STATE.ui.orgType ? "selected" : ""}>${esc(t)}</option>`).join("")}</select>
        </div>
        <div class="uo-grid-auto" id="uo-org-grid"></div>`;
    } else if (tab === "labs") {
      const amrutCount = labs.filter((l) => /amrut/i.test(l.title + " " + l.type + " " + l.school)).length;
      const labCats = ["All", "AMRUT", "GIS & Geo", "Urban Lab", "Mobility", "Research", "Policy"];
      body = `
        <div class="uo-chips">
          ${labCats.map((cat) => `<button type="button" class="uo-chip ${(STATE.ui.labCat || "All") === cat ? "is-active" : ""}" data-uo-lc="${cat}">${cat === "AMRUT" ? `★ AMRUT (${amrutCount})` : cat}</button>`).join("")}
        </div>
        <div class="uo-filters"><input type="search" id="uo-labq" value="${esc(STATE.ui.labQ || "")}" placeholder="Search ${labs.length} labs (AMRUT, DDHSUD, GIS, MIT, Bartlett…)"></div>
        <div class="uo-grid-auto" id="uo-labs-grid"></div>`;
    } else if (tab === "schools") {
      // Pre-classify every school's courses once
      const byUni = new Map();
      for (const cr of courses) {
        const list = byUni.get(cr.university_id) || [];
        list.push({ ...cr, _dom: classifyCourseDomain(cr), _deg: degreeTag(cr.programme_name_original) });
        byUni.set(cr.university_id, list);
      }
      const countries = [...new Set(schools.map((s) => s.country_original).filter(Boolean))].sort();
      const domChoices = ["All", "GIS & RS", "Transport", "Urban Design", "Housing", "Climate", "Environment", "Governance", "Economics", "Infra", "Studio"];
      const cmp = STATE.ui.compareIds.map((id) => schools.find((s) => s.university_id === id)).filter(Boolean);
      const classifiedCount = [...byUni.values()].filter((v) => v.length > 0).length;
      body = `
        <div class="uo-kpis">
          <div class="uo-kpi"><span>Schools</span><strong>${schools.length}</strong></div>
          <div class="uo-kpi"><span>With Courses</span><strong style="color:var(--c-school)">${classifiedCount}</strong></div>
          <div class="uo-kpi"><span>Classified</span><strong style="color:var(--c-net)">${U().fmtNum(courses.length)}</strong></div>
          <div class="uo-kpi"><span>Countries</span><strong>${countries.length}</strong></div>
        </div>
        <div class="uo-chips">
          ${domChoices.map((d) => `<button type="button" class="uo-chip ${(STATE.ui.schoolDom || "All") === d ? "is-active" : ""}" data-uo-sd="${d}" ${d !== "All" ? `style="border-color:${DOM_COLOR[d]}55"` : ""}>${d !== "All" ? `<i style="display:inline-block;width:7px;height:7px;border-radius:50%;background:${DOM_COLOR[d]};margin-right:4px"></i>` : ""}${d}</button>`).join("")}
        </div>
        <div class="uo-filters">
          <input type="search" id="uo-sq" value="${esc(STATE.ui.schoolQ)}" placeholder="Filter schools or course domain…">
          <select id="uo-sc"><option value="">All countries</option>${countries.map((c) => `<option ${c === STATE.ui.schoolCountry ? "selected" : ""}>${esc(c)}</option>`).join("")}</select>
        </div>
        <div class="uo-table-wrap"><table class="uo-table"><thead><tr><th>Cmp</th><th>School &amp; Degrees</th><th>Country</th><th>Domain Mix</th><th>Courses</th><th>Site</th></tr></thead><tbody id="uo-sc-body"></tbody></table></div>
        ${cmp.length ? `<div class="uo-compare-bar"><strong style="font-size:12.5px">Compare ${cmp.length}/3</strong><div style="display:flex;gap:7px"><button type="button" class="uo-btn uo-btn-primary uo-btn-sm" id="uo-cmp-open">Open</button><button type="button" class="uo-btn uo-btn-ghost uo-btn-sm" id="uo-cmp-clr">Clear</button></div></div>` : ""}`;
      STATE._schoolCoursesMap = byUni;
    } else if (tab === "curricula") {
      // Build school tabs ordered by subject count descending
      const schoolCounts = new Map();
      for (const c of courses) {
        const key = c.university_id || c.university_name || "other";
        const cur = schoolCounts.get(key) || { id: key, name: c.university_name || "Unknown", count: 0 };
        cur.count += 1;
        schoolCounts.set(key, cur);
      }
      const schoolTabs = [...schoolCounts.values()].sort((a, b) => b.count - a.count);
      const activeSchool = STATE.ui.subjectSchool || (schoolTabs[0]?.id || "all");
      STATE.ui.subjectSchool = activeSchool;
      const shortName = (n) => String(n || "").replace("School of Planning and Architecture", "SPA").replace("National Institute of Technology", "NIT").replace("Indian Institute of Technology", "IIT").replace("Department of Urban Studies and Planning", "DUSP").replace(" (Institution Deemed to be) University", "").trim();
      body = `
        <div class="uo-chips" id="uo-subj-school-tabs" role="tablist" aria-label="Schools with subjects">
          <button type="button" class="uo-chip ${activeSchool === "all" ? "is-active" : ""}" data-uo-ss="all">All (${courses.length})</button>
          ${schoolTabs.map((s) => `<button type="button" class="uo-chip ${activeSchool === s.id ? "is-active" : ""}" data-uo-ss="${esc(s.id)}" title="${esc(s.name)}">${esc(shortName(s.name))} <b>(${s.count})</b></button>`).join("")}
        </div>
        <div id="uo-subj-summary" class="uo-mb"></div>
        <div class="uo-filters"><input type="search" id="uo-cq" value="${esc(STATE.ui.courseQ)}" placeholder="Filter subjects, code, semester or domain…"></div>
        <div class="uo-table-wrap"><table class="uo-table"><thead><tr><th>Code</th><th>Subject</th><th>Domain</th><th>Programme · Sem</th><th>Credits</th></tr></thead><tbody id="uo-cr-body"></tbody></table></div>`;
    } else {
      const items = STATE.data.digitalLearning?.items || [];
      const kinds = tally(items, (x) => x.kind);
      const cats = [...new Set(items.map((x) => x.category || "General"))].sort();
      const levels = [...new Set(items.map((x) => x.level).filter((x) => x && x.length < 28))].sort();
      const kindIcon = { course: "🎓", reading: "📖", video: "▶", tool: "🧰", platform: "▦", curriculum: "≡", dashboard: "📊" };
      body = `
        <div id="uo-learning-bento"></div>
        <div id="uo-learning-gallery"></div>
        <div class="uo-chips">
          <button type="button" class="uo-chip ${!STATE.ui.learnKind ? "is-active" : ""}" data-uo-lknd="">All (${items.length})</button>
          ${kinds.map(([k, n]) => `<button type="button" class="uo-chip ${STATE.ui.learnKind === k ? "is-active" : ""}" data-uo-lknd="${esc(k)}">${kindIcon[k] || "◉"} ${esc(k)} (${n})</button>`).join("")}
        </div>
        <div class="uo-filters">
          <input type="search" id="uo-lq" value="${esc(STATE.ui.learnQ)}" placeholder="Search ${items.length} learning sources…">
          <select id="uo-lcat"><option value="">All ${cats.length} categories</option>${cats.map((c) => `<option ${c === STATE.ui.learnCat ? "selected" : ""}>${esc(c)}</option>`).join("")}</select>
          <select id="uo-llvl"><option value="">All levels</option>${levels.map((l) => `<option ${l === STATE.ui.learnLvl ? "selected" : ""}>${esc(l)}</option>`).join("")}</select>
        </div>
        <div class="uo-grid-auto" id="uo-lr-grid"></div>`;
    }

    const netLbl = { centres: "Centres", labs: "Labs & AMRUT", schools: "Schools", curricula: "Subjects", learning: "Theory & Learning" }[tab] || "";
    U().updateBreadcrumb(netLbl);
    host.innerHTML = `<div class="uo-page"><div class="uo-page-head"><div><h1>Schools &amp; Labs <span class="uo-arch-index">SECTION 03</span></h1><p class="uo-page-sub">Planning authorities, AMRUT 2.0 labs, 81 schools, 1,151 subjects &amp; monograph plates.</p></div></div>${strip}${body}${U().renderPager("network")}</div>`;
    if (tab === "learning") {
      window.UOArch?.mountInfographicGallery("uo-learning-bento", "bento", 0);
      window.UOArch?.mountInfographicGallery("uo-learning-gallery", "grid", 6);
    }

    const paintOrgs = () => {
      const g = document.getElementById("uo-org-grid"); if (!g) return;
      const q = (STATE.ui.orgQ || "").toLowerCase();
      g.innerHTML = orgs.filter((o) => (!STATE.ui.orgRegion || classifyRegion(o.country) === STATE.ui.orgRegion) && (!STATE.ui.orgType || o.organization_type === STATE.ui.orgType) && (!q || (o.name + " " + (o.country || "") + " " + o.organization_type).toLowerCase().includes(q)))
        .slice(0, 96).map((o, i) => {
          const u = safeUrl(o.website_url || o.source_url);
          const isAmrut = /amrut/i.test(o.name);
          return `<article class="uo-card" style="--i:${i % 12}">${band(isAmrut ? G.amrut : G.cyan)}<div class="uo-card-body">
            <div class="uo-card-top"><span class="uo-badge ${isAmrut ? "uo-amrut-badge" : "b-blue"}">${isAmrut ? "★ AMRUT" : esc(classifyRegion(o.country))}</span><span class="uo-card-meta">${esc(o.country || "Global")}</span></div>
            <h3>${esc(o.name)}</h3>
            <div class="uo-card-meta">${esc(o.organization_type)}</div>
            <div class="uo-card-foot"><button type="button" class="uo-btn uo-btn-sm uo-btn-ghost" data-uo-detail="organization:${esc(o.organization_id)}">Open →</button>${u ? `<a class="uo-link" href="${esc(u)}" target="_blank" rel="noopener">Site ↗</a>` : ""}</div>
          </div></article>`;
        }).join("") || `<div class="uo-empty">No matches</div>`;
    };
    const paintLabs = () => {
      const g = document.getElementById("uo-labs-grid"); if (!g) return;
      const cat = STATE.ui.labCat || "All", q = (STATE.ui.labQ || "").toLowerCase();
      const rows = labs.filter((l) => {
        const txt = (l.title + " " + l.type + " " + l.school + " " + l.summary).toLowerCase();
        if (q && !txt.includes(q)) return false;
        if (cat === "AMRUT") return txt.includes("amrut");
        if (cat === "GIS & Geo") return /gis|geo|lidar|remote|spatial/.test(txt);
        if (cat === "Urban Lab") return /lab|living|twin|city/.test(txt);
        if (cat === "Mobility") return /mobility|transport|traffic/.test(txt);
        if (cat === "Research") return /research|centre|center|cluster/.test(txt);
        if (cat === "Policy") return /policy|think|governance|housing/.test(txt);
        return true;
      });
      // Always float AMRUT labs first!
      rows.sort((a, b) => (/\bamrut\b/i.test(b.title + b.type) ? 1 : 0) - (/\bamrut\b/i.test(a.title + a.type) ? 1 : 0));
      g.innerHTML = rows.map((l, i) => {
        const u = safeUrl(l.url), isAm = /amrut/i.test(l.title + l.type);
        return `<article class="uo-card" data-tilt3d data-tilt-deg="4.5" style="--i:${i % 12}">${labSvgArt(isAm ? "amrut" : l.visual || l.type, l.title)}<div class="uo-card-body">
          <div class="uo-card-top"><span class="uo-badge ${isAm ? "uo-amrut-badge" : "b-blue"}">${isAm ? "★ " + esc(l.type) : esc(l.country)}</span><span class="uo-card-meta">${esc(l.school)}</span></div>
          <h3>${esc(l.title)}</h3>
          <div class="uo-card-foot"><span class="uo-card-meta">${esc(l.type)}</span>${u ? `<a class="uo-link" href="${esc(u)}" target="_blank" rel="noopener">Lab ↗</a>` : ""}</div>
        </div></article>`;
      }).join("") || `<div class="uo-empty">No labs match</div>`;
    };
    const paintSchools = () => {
      const tb = document.getElementById("uo-sc-body"); if (!tb) return;
      const byUni = STATE._schoolCoursesMap || new Map();
      const q = (STATE.ui.schoolQ || "").toLowerCase(), dom = STATE.ui.schoolDom || "All";
      const rows = schools.filter((s) => {
        const crs = byUni.get(s.university_id) || [];
        if (STATE.ui.schoolCountry && s.country_original !== STATE.ui.schoolCountry) return false;
        if (dom !== "All" && !crs.some((c) => c._dom === dom)) return false;
        if (q && !(s.name_original + " " + (s.country_original || "") + " " + crs.map((c) => c._deg + " " + c._dom).join(" ")).toLowerCase().includes(q)) return false;
        return true;
      });
      // Sort schools with classified courses first!
      rows.sort((a, b) => (byUni.get(b.university_id)?.length || 0) - (byUni.get(a.university_id)?.length || 0));
      tb.innerHTML = rows.map((s) => {
        const u = schoolUrl(s), crs = byUni.get(s.university_id) || [];
        const degs = [...new Set(crs.map((c) => c._deg))].slice(0, 4);
        const dt = tally(crs, (c) => c._dom);
        const barHtml = crs.length ? `<div class="uo-domain-bar" title="${esc(dt.slice(0, 5).map(([k, v]) => `${k}:${v}`).join(' · '))}">${dt.slice(0, 6).map(([k, v]) => `<i style="width:${Math.max(5, Math.round(v / crs.length * 100))}%;background:${DOM_COLOR[k] || '#60a5fa'}"></i>`).join("")}</div>` : `<span class="uo-muted" style="font-size:11px">—</span>`;
        return `<tr>
          <td><input type="checkbox" data-uo-cmp="${esc(s.university_id)}" ${STATE.ui.compareIds.includes(s.university_id) ? "checked" : ""}></td>
          <td><strong>${esc(s.name_original)}</strong>${degs.length ? `<div class="uo-deg-pills">${degs.map((d) => `<span class="uo-deg-pill">${esc(d)}</span>`).join("")}</div>` : ""}</td>
          <td>${esc(s.country_original || "—")}</td>
          <td>${barHtml}</td>
          <td>${crs.length ? `<button type="button" class="uo-btn uo-btn-sm" data-uo-scls="${esc(s.university_id)}">${crs.length} courses ▸</button>` : `<span class="uo-muted uo-mono">0</span>`}</td>
          <td>${u ? `<a class="uo-link" href="${esc(u)}" target="_blank" rel="noopener">Site ↗</a>` : `<span class="uo-muted">—</span>`}</td>
        </tr>`;
      }).join("");
      tb.querySelectorAll("[data-uo-cmp]").forEach((cb) => cb.onchange = () => {
        const id = cb.dataset.uoCmp;
        if (cb.checked) { if (STATE.ui.compareIds.length >= 3) { cb.checked = false; return U().toast("Max 3"); } STATE.ui.compareIds.push(id); }
        else STATE.ui.compareIds = STATE.ui.compareIds.filter((x) => x !== id);
        renderNetwork(host);
      });
      tb.querySelectorAll("[data-uo-scls]").forEach((btn) => btn.onclick = () => {
        const s = schools.find((x) => x.university_id === btn.dataset.uoScls);
        const crs = byUni.get(btn.dataset.uoScls) || [];
        const dt = tally(crs, (c) => c._dom);
        document.getElementById("detail-kicker").textContent = "COURSE CLASSIFICATION · " + (s?.country_original || "");
        document.getElementById("detail-title").textContent = s?.name_original || "School";
        document.getElementById("detail-body").innerHTML = `
          <div class="uo-panel">${donut(dt, crs.length, Object.values(DOM_COLOR))}</div>
          <div class="uo-table-wrap"><table class="uo-table"><thead><tr><th>Deg</th><th>Course</th><th>Domain</th><th>Type</th></tr></thead>
          <tbody>${crs.slice(0, 140).map((c) => `<tr><td><span class="uo-deg-pill">${esc(c._deg)}</span></td><td><strong>${esc(c.course_title_original)}</strong></td><td><span class="uo-badge" style="color:${DOM_COLOR[c._dom] || '#fff'};border-color:${DOM_COLOR[c._dom] || '#666'}55">${esc(c._dom)}</span></td><td class="uo-muted" style="font-size:11px">${esc(c.course_type_original || "—")}</td></tr>`).join("")}</tbody></table></div>`;
        document.getElementById("detail-dialog")?.showModal();
      });
    };
    const paintCourses = () => {
      const tb = document.getElementById("uo-cr-body"); if (!tb) return;
      const sumBox = document.getElementById("uo-subj-summary");
      const q = (STATE.ui.courseQ || "").toLowerCase();
      const sel = STATE.ui.subjectSchool || "all";
      const sDom = STATE.ui.subjectDom || "";
      const scoped = sel === "all" ? courses : courses.filter((c) => (c.university_id || c.university_name || "other") === sel);
      const filtered = scoped.filter((c) => {
        const d = classifyCourseDomain(c);
        if (sDom && d !== sDom) return false;
        return !q || (c.course_title_original + " " + (c.university_name || "") + " " + (c.course_code_original || "") + " " + (c.programme_name_original || "") + " " + (c.semester_label || "") + " " + d).toLowerCase().includes(q);
      });
      if (sumBox) {
        const dt = tally(scoped, (c) => classifyCourseDomain(c));
        const activeTitle = sel === "all" ? "All Planning Schools" : (scoped[0]?.university_name || "Selected School");
        const bar = scoped.length ? `<div class="uo-domain-bar" style="width:100%;height:9px;margin-top:8px;">${dt.map(([k, v]) => `<i title="${esc(k)}: ${v}" style="width:${Math.max(2, Math.round(v / scoped.length * 100))}%;background:${DOM_COLOR[k] || '#60a5fa'}"></i>`).join("")}</div>` : "";
        sumBox.innerHTML = `<div class="uo-panel" style="padding:12px 15px;">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;">
            <strong style="font-family:var(--f-disp);font-size:15px;">${esc(activeTitle)}</strong>
            <span class="uo-badge b-indigo">${filtered.length} / ${scoped.length} subjects${sDom ? ` · ${esc(sDom)}` : ""}</span>
          </div>
          ${bar}
          <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;">
            ${sDom ? `<button type="button" class="uo-chip is-active" data-uo-sdom="" style="height:23px;font-size:10px;">× Clear filter</button>` : ""}
            ${dt.slice(0, 10).map(([k, v]) => `<button type="button" class="uo-badge uo-dom-btn ${sDom === k ? "is-active" : ""}" data-uo-sdom="${esc(k)}" style="cursor:pointer;color:${sDom === k ? '#04111f' : (DOM_COLOR[k] || '#fff')};background:${sDom === k ? (DOM_COLOR[k] || '#38bdf8') : 'var(--bg-elev)'};border-color:${DOM_COLOR[k] || '#666'}66">${esc(k)} · ${v}</button>`).join("")}
          </div>
        </div>`;
        sumBox.querySelectorAll("[data-uo-sdom]").forEach((btn) => btn.onclick = () => {
          const picked = btn.dataset.uoSdom;
          STATE.ui.subjectDom = STATE.ui.subjectDom === picked ? "" : picked;
          paintCourses();
        });
      }
      tb.innerHTML = filtered.slice(0, 250).map((c) => {
        const d = classifyCourseDomain(c);
        const progSem = [degreeTag(c.programme_name_original), c.semester_label].filter(Boolean).join(" · ") || (sel === "all" ? (c.university_name || "—") : "—");
        return `<tr><td class="uo-mono">${esc(c.course_code_original || "—")}</td><td><strong>${esc(c.course_title_original)}</strong>${sel === "all" ? `<div class="uo-muted" style="font-size:11px">${esc(c.university_name || "")}</div>` : ""}</td><td><span class="uo-badge" style="color:${DOM_COLOR[d]};border-color:${DOM_COLOR[d]}55">${esc(d)}</span></td><td class="uo-muted" style="font-size:11.5px">${esc(progSem)}</td><td class="uo-mono">${esc(c.credits_original || "—")}</td></tr>`;
      }).join("") || `<tr><td colspan="5" class="uo-muted" style="text-align:center;padding:18px;">No subjects match.</td></tr>`;
    };
    const paintLearn = () => {
      const g = document.getElementById("uo-lr-grid"); if (!g) return;
      const q = (STATE.ui.learnQ || "").toLowerCase();
      const rows = (STATE.data.digitalLearning?.items || []).filter((it) => {
        if (STATE.ui.learnKind && it.kind !== STATE.ui.learnKind) return false;
        if (STATE.ui.learnCat && (it.category || "General") !== STATE.ui.learnCat) return false;
        if (STATE.ui.learnLvl && it.level !== STATE.ui.learnLvl) return false;
        if (q && !(it.title + " " + (it.subject || "") + " " + (it.category || "") + " " + (it.provider || "")).toLowerCase().includes(q)) return false;
        return true;
      });
      g.innerHTML = rows.slice(0, 96).map((it, i) => {
        const u = safeUrl(it.url);
        return `<article class="uo-card" style="--i:${i % 12}">${band(G.pink)}<div class="uo-card-body">
          <div class="uo-card-top"><span class="uo-badge b-pink">${esc(it.category || it.kind)}</span><span class="uo-badge b-blue">${esc(it.kind)}</span></div>
          <h3>${esc(it.title)}</h3>
          <div class="uo-card-meta">${esc(it.provider || "")} ${it.level && it.level.length < 22 ? `· ${esc(it.level)}` : ""}</div>
          <div class="uo-card-foot"><span class="uo-card-meta">${esc((it.subject || "").slice(0, 24))}</span>${u ? `<a class="uo-link" href="${esc(u)}" target="_blank" rel="noopener">Open ↗</a>` : ""}</div>
        </div></article>`;
      }).join("") || `<div class="uo-empty">No resources match</div>`;
    };

    if (tab === "centres") paintOrgs();
    if (tab === "labs") paintLabs();
    if (tab === "schools") paintSchools();
    if (tab === "curricula") paintCourses();
    if (tab === "learning") paintLearn();

    host.querySelectorAll("[data-uo-net]").forEach((b) => b.onclick = () => { STATE.ui.networkTab = b.dataset.uoNet; renderNetwork(host); });
    host.querySelectorAll("[data-uo-or]").forEach((b) => b.onclick = () => { STATE.ui.orgRegion = b.dataset.uoOr; renderNetwork(host); });
    host.querySelectorAll("[data-uo-ot]").forEach((b) => b.onclick = () => { STATE.ui.orgType = b.dataset.uoOt; renderNetwork(host); });
    host.querySelectorAll("[data-uo-lc]").forEach((b) => b.onclick = () => { STATE.ui.labCat = b.dataset.uoLc; renderNetwork(host); });
    host.querySelectorAll("[data-uo-sd]").forEach((b) => b.onclick = () => { STATE.ui.schoolDom = b.dataset.uoSd; renderNetwork(host); });
    host.querySelectorAll("[data-uo-lknd]").forEach((b) => b.onclick = () => { STATE.ui.learnKind = b.dataset.uoLknd; renderNetwork(host); });
    host.querySelectorAll("[data-uo-ss]").forEach((b) => b.onclick = () => {
      STATE.ui.subjectSchool = b.dataset.uoSs;
      STATE.ui.subjectDom = "";
      host.querySelectorAll("[data-uo-ss]").forEach((x) => x.classList.toggle("is-active", x.dataset.uoSs === STATE.ui.subjectSchool));
      paintCourses();
    });
    document.getElementById("uo-oq")?.addEventListener("input", (e) => { STATE.ui.orgQ = e.target.value; paintOrgs(); });
    document.getElementById("uo-or")?.addEventListener("change", (e) => { STATE.ui.orgRegion = e.target.value; paintOrgs(); });
    document.getElementById("uo-ot")?.addEventListener("change", (e) => { STATE.ui.orgType = e.target.value; paintOrgs(); });
    document.getElementById("uo-labq")?.addEventListener("input", (e) => { STATE.ui.labQ = e.target.value; paintLabs(); });
    document.getElementById("uo-sq")?.addEventListener("input", (e) => { STATE.ui.schoolQ = e.target.value; paintSchools(); });
    document.getElementById("uo-sc")?.addEventListener("change", (e) => { STATE.ui.schoolCountry = e.target.value; paintSchools(); });
    document.getElementById("uo-cq")?.addEventListener("input", (e) => { STATE.ui.courseQ = e.target.value; paintCourses(); });
    document.getElementById("uo-lq")?.addEventListener("input", (e) => { STATE.ui.learnQ = e.target.value; paintLearn(); });
    document.getElementById("uo-lcat")?.addEventListener("change", (e) => { STATE.ui.learnCat = e.target.value; paintLearn(); });
    document.getElementById("uo-llvl")?.addEventListener("change", (e) => { STATE.ui.learnLvl = e.target.value; paintLearn(); });
    document.getElementById("uo-cmp-clr")?.addEventListener("click", () => { STATE.ui.compareIds = []; renderNetwork(host); });
    document.getElementById("uo-cmp-open")?.addEventListener("click", () => {
      const cmp = STATE.ui.compareIds.map((id) => schools.find((s) => s.university_id === id)).filter(Boolean);
      const byUni = STATE._schoolCoursesMap || new Map();
      document.getElementById("detail-kicker").textContent = "COMPARE";
      document.getElementById("detail-title").textContent = "Schools Matrix";
      document.getElementById("detail-body").innerHTML = `<div class="uo-table-wrap"><table class="uo-table"><thead><tr><th></th>${cmp.map((s) => `<th>${esc(s.name_original)}</th>`).join("")}</tr></thead><tbody>
        <tr><td>Country</td>${cmp.map((s) => `<td>${esc(s.country_original || "—")}</td>`).join("")}</tr>
        <tr><td>Courses</td>${cmp.map((s) => `<td class="uo-mono">${byUni.get(s.university_id)?.length || 0}</td>`).join("")}</tr>
        <tr><td>Complete</td>${cmp.map((s) => `<td class="uo-mono">${Math.round(Number(s.completeness_score || 0))}%</td>`).join("")}</tr>
        <tr><td>Site</td>${cmp.map((s) => { const u = schoolUrl(s); return `<td>${u ? `<a class="uo-link" href="${esc(u)}" target="_blank" rel="noopener">Open ↗</a>` : "—"}</td>`; }).join("")}</tr>
      </tbody></table></div>`;
      document.getElementById("detail-dialog")?.showModal();
    });
  }

  /* ============================================================================
     VAULT — Datasets · Portals · Discovery
     ============================================================================ */
  async function renderVault(host = document.getElementById("module-view")) {
    const { STATE, esc, safeUrl, fmtNum } = U();
    const tab = STATE.ui.vaultTab || "datasets";
    if (!STATE.data.sources) STATE.data.sources = await U().api("/planning-sources").then((r) => r.items || []).catch(() => []);
    const sources = STATE.data.sources || [];
    const strip = `<div class="uo-subtabs">
      ${stab("datasets", "▦", "Datasets", fmtNum(STATE.data.summary?.datasets || 1652), tab === "datasets", G.gold, "rgba(234,179,8,0.34)", "data-uo-vt", true)}
      ${stab("sources", "◉", "Portals", sources.length, tab === "sources", G.cyan, "rgba(34,211,238,0.34)", "data-uo-vt")}
      ${stab("discovery", "⌕", "Search", "FTS", tab === "discovery", G.indigo, "rgba(99,102,241,0.34)", "data-uo-vt")}
    </div>`;
    let body = "";
    if (tab === "datasets") {
      const p = new URLSearchParams({ page: String(STATE.ui.dsPage || 1), page_size: "24" });
      if (STATE.ui.dsQ) p.set("q", STATE.ui.dsQ);
      if (STATE.ui.dsCat) p.set("category", STATE.ui.dsCat);
      const data = await U().api("/datasets?" + p).catch(() => ({ total: 0, items: [], categories: [], page: 1, pages: 1 }));
      body = `<div class="uo-filters"><input type="search" id="uo-dq" value="${esc(STATE.ui.dsQ)}" placeholder="Search datasets (Enter)…"><select id="uo-dc"><option value="">Category</option>${(data.categories || []).slice(0, 40).map((c) => `<option ${c === STATE.ui.dsCat ? "selected" : ""}>${esc(c)}</option>`).join("")}</select><a class="uo-btn uo-btn-sm" href="/api/export.csv" download>↓ CSV</a></div>
        <div class="uo-grid-auto">${(data.items || []).map((d, i) => `<article class="uo-card" data-tilt3d data-tilt-deg="4" style="--i:${i % 12}">${band(G.gold)}<div class="uo-card-body">
          <div class="uo-card-top"><span class="uo-badge b-gold">${esc(String(d.format_original || "Data").split(";")[0].slice(0, 22))}</span><span class="uo-mono uo-muted" style="font-size:10px">${Math.round(Number(d.completeness_score || 0))}%</span></div>
          <h3>${esc(d.title_original)}</h3>
          <div class="uo-card-meta">${esc(d.organisation_name_original || "Global")}</div>
          <div class="uo-card-foot"><span class="uo-card-meta">${esc((d.category_original || "").replace(/^\d+\s+/, "").slice(0, 22))}</span><button type="button" class="uo-btn uo-btn-sm uo-btn-ghost" data-uo-detail="dataset:${esc(d.dataset_id)}">Open →</button></div>
        </div></article>`).join("")}</div>
        <div style="display:flex;justify-content:center;align-items:center;gap:10px;margin-top:16px;"><button type="button" class="uo-btn uo-btn-sm" id="uo-dp" ${data.page <= 1 ? "disabled" : ""}>←</button><span class="uo-mono uo-muted">${data.page} / ${data.pages}</span><button type="button" class="uo-btn uo-btn-sm" id="uo-dn" ${data.page >= data.pages ? "disabled" : ""}>→</button></div>`;
    } else if (tab === "sources") {
      body = `<div class="uo-filters"><input type="search" id="uo-srq" value="${esc(STATE.ui.srcQ)}" placeholder="Search portals…"></div><div class="uo-grid-auto" id="uo-src-grid"></div>`;
    } else {
      const q = STATE.ui.discQ || "";
      const hits = q.length >= 2 ? await U().api("/search?q=" + encodeURIComponent(q)).then((r) => r.items || r.results || []).catch(() => []) : [];
      body = `<div class="uo-filters"><input type="search" id="uo-diq" value="${esc(q)}" placeholder="Full-text search (Enter)…"></div>
        ${q.length < 2 ? `<div class="uo-empty">300k+ indexed SQLite tokens</div>` : `<div class="uo-grid-auto">${hits.slice(0, 48).map((it, i) => `<article class="uo-card" style="--i:${i % 12}">${band(G.indigo)}<div class="uo-card-body"><div class="uo-card-top"><span class="uo-badge b-indigo">${esc(it.entity_type || it.type)}</span></div><h3>${esc(it.title || it.name || it.entity_id)}</h3><div class="uo-card-foot"><span></span><button type="button" class="uo-btn uo-btn-sm uo-btn-ghost" data-uo-detail="${esc(it.entity_type || it.type)}:${esc(it.entity_id || it.id)}">Open →</button></div></div></article>`).join("") || `<div class="uo-empty">No matches</div>`}</div>`}`;
    }
    const vLbl = { datasets: "Datasets", sources: "Open Portals", discovery: "Global Search" }[tab] || "";
    U().updateBreadcrumb(vLbl);
    host.innerHTML = `<div class="uo-page"><div class="uo-page-head"><div><h1>Data Library <span class="uo-arch-index">SECTION 04</span></h1><p class="uo-page-sub">Search 1,652 spatial datasets, 74 open-data portals &amp; full-text indexed records.</p></div></div>${strip}${body}${U().renderPager("vault")}</div>`;
    const paintSrc = () => {
      const g = document.getElementById("uo-src-grid"); if (!g) return;
      const q = (STATE.ui.srcQ || "").toLowerCase();
      g.innerHTML = sources.filter((s) => !q || (s.title + " " + (s.publisher || "") + " " + (s.category || "")).toLowerCase().includes(q)).map((s, i) => {
        const u = safeUrl(s.landing_url);
        return `<article class="uo-card" style="--i:${i % 12}">${band(G.cyan)}<div class="uo-card-body"><div class="uo-card-top"><span class="uo-badge b-blue">${esc(s.category || "Portal")}</span></div><h3>${esc(s.title)}</h3><div class="uo-card-meta">${esc(s.publisher || "")}</div><div class="uo-card-foot"><span></span>${u ? `<a class="uo-link" href="${esc(u)}" target="_blank" rel="noopener">Open ↗</a>` : ""}</div></div></article>`;
      }).join("");
    };
    if (tab === "sources") paintSrc();
    host.querySelectorAll("[data-uo-vt]").forEach((b) => b.onclick = () => { STATE.ui.vaultTab = b.dataset.uoVt; renderVault(host); });
    document.getElementById("uo-dq")?.addEventListener("change", (e) => { STATE.ui.dsQ = e.target.value; STATE.ui.dsPage = 1; renderVault(host); });
    document.getElementById("uo-dc")?.addEventListener("change", (e) => { STATE.ui.dsCat = e.target.value; STATE.ui.dsPage = 1; renderVault(host); });
    document.getElementById("uo-dp")?.addEventListener("click", () => { STATE.ui.dsPage = Math.max(1, STATE.ui.dsPage - 1); renderVault(host); });
    document.getElementById("uo-dn")?.addEventListener("click", () => { STATE.ui.dsPage += 1; renderVault(host); });
    document.getElementById("uo-srq")?.addEventListener("input", (e) => { STATE.ui.srcQ = e.target.value; paintSrc(); });
    document.getElementById("uo-diq")?.addEventListener("change", (e) => { STATE.ui.discQ = e.target.value; renderVault(host); });
  }

  /* ============================================================================
     MODELS — Delegated to dedicated studio module urbanos-models.js
     ============================================================================ */
  function renderLab(host = document.getElementById("module-view")) {
    if (window.UOModels && typeof window.UOModels.renderLab === "function") {
      return window.UOModels.renderLab(host);
    }
    host.innerHTML = `<div class="uo-page"><div class="uo-empty">Models module loading…</div></div>`;
  }

  /* ============================================================================
     DESK — Pins · Collections · Timeline · Queue · Backups
     ============================================================================ */
  async function renderDesk(host = document.getElementById("module-view")) {
    const { STATE, esc, fmtDate } = U();
    const tab = STATE.ui.deskTab || "pins";
    if (!STATE.data.changes) STATE.data.changes = await U().api("/atlas/changes").then((r) => r.items || []).catch(() => []);
    if (!STATE.data.reviews) STATE.data.reviews = await U().api("/atlas/review?status=OPEN").then((r) => r.items || []).catch(() => []);
    const p = STATE.data.personal || { bookmarks: [], collections: [] };
    const strip = `<div class="uo-subtabs">
      ${stab("pins", "★", "Pins", p.bookmarks?.length || 0, tab === "pins", G.indigo, "rgba(99,102,241,0.38)", "data-uo-dt")}
      ${stab("changes", "◷", "Timeline", STATE.data.changes?.length || 0, tab === "changes", G.blue, "rgba(56,189,248,0.38)", "data-uo-dt")}
      ${stab("reviews", "!", "Queue", STATE.data.reviews?.length || 0, tab === "reviews", G.orange, "rgba(249,115,22,0.38)", "data-uo-dt")}
    </div>`;
    let body = "";
    if (tab === "pins") {
      body = `<div class="uo-grid-2 uo-mb">
        <div class="uo-panel"><div class="uo-panel-head"><h3>Pinned</h3></div>${(p.bookmarks || []).map((b) => `<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:9px 0;border-bottom:1px solid var(--line);"><div style="min-width:0"><span class="uo-badge b-blue">${esc(b.type)}</span> <strong style="font-size:12.5px">${esc(b.label || b.id)}</strong></div><div style="display:flex;gap:5px"><button type="button" class="uo-btn uo-btn-sm uo-btn-ghost" data-uo-detail="${esc(b.type)}:${esc(b.id)}">Open</button><button type="button" class="uo-btn uo-btn-sm uo-btn-danger" data-uo-pin="${esc(b.type)}:${esc(b.id)}" data-uo-pin-lbl="${esc(b.label || b.id)}">×</button></div></div>`).join("") || `<div class="uo-empty">No pins</div>`}</div>
        <div class="uo-panel"><div class="uo-panel-head"><h3>Collections</h3></div><form id="uo-cf" style="display:flex;gap:7px;margin-bottom:10px;"><input name="name" required placeholder="New collection…" style="flex:1;height:34px;padding:0 10px;border-radius:9px;border:1px solid var(--line-hi);background:var(--bg-elev);color:var(--ink);"><button type="submit" class="uo-btn uo-btn-primary uo-btn-sm">＋</button></form>${(p.collections || []).map((c) => `<div style="display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px solid var(--line);"><strong>${esc(c.name)}</strong><button type="button" class="uo-btn uo-btn-sm uo-btn-danger" data-uo-del="${esc(c.id)}">×</button></div>`).join("")}</div>
      </div><div style="display:flex;gap:8px;flex-wrap:wrap;"><a class="uo-btn uo-btn-sm" href="/api/personal/export.json" download>↓ JSON</a><a class="uo-btn uo-btn-sm" href="/api/export.csv" download>↓ CSV</a><a class="uo-btn uo-btn-primary uo-btn-sm" href="/api/backup.sqlite" download>↓ SQLite Backup</a></div>`;
    } else if (tab === "changes") {
      body = `<div class="uo-table-wrap"><table class="uo-table"><thead><tr><th>Date</th><th>Type</th><th>Title</th></tr></thead><tbody>${STATE.data.changes.slice(0, 80).map((c) => `<tr><td class="uo-mono">${esc(fmtDate(c.reported_date || c.created_at))}</td><td><span class="uo-badge b-indigo">${esc(c.entity_type)}</span></td><td><strong>${esc(c.title || c.entity_title || c.entity_id)}</strong></td></tr>`).join("")}</tbody></table></div>`;
    } else {
      body = `<div class="uo-grid-auto">${STATE.data.reviews.map((r, i) => `<article class="uo-card" style="--i:${i % 12}">${band(G.orange)}<div class="uo-card-body"><div class="uo-card-top"><span class="uo-badge b-orange">${esc(r.priority || "MED")}</span></div><h3>${esc(r.title)}</h3><div class="uo-card-foot"><span></span><button type="button" class="uo-btn uo-btn-primary uo-btn-sm" data-uo-res="${esc(r.review_id)}">Resolve</button></div></div></article>`).join("") || `<div class="uo-empty">Queue clear</div>`}</div>`;
    }
    const dLbl = { pins: "Saved Pins", changes: "Timeline", reviews: "Review Queue" }[tab] || "";
    U().updateBreadcrumb(dLbl);
    host.innerHTML = `<div class="uo-page"><div class="uo-page-head"><div><h1>My Workspace <span class="uo-arch-index">SECTION 06</span></h1><p class="uo-page-sub">Your pinned cities &amp; records, custom collections, change timeline &amp; backups.</p></div></div>${strip}${body}${U().renderPager("desk")}</div>`;
    host.querySelectorAll("[data-uo-dt]").forEach((b) => b.onclick = () => { STATE.ui.deskTab = b.dataset.uoDt; renderDesk(host); });
    document.getElementById("uo-cf")?.addEventListener("submit", async (e) => { e.preventDefault(); try { STATE.data.personal = await U().api("/personal/collections", { method: "POST", body: JSON.stringify({ name: new FormData(e.target).get("name"), items: [] }) }); renderDesk(host); } catch (er) { U().toast(er.message); } });
    host.querySelectorAll("[data-uo-del]").forEach((b) => b.onclick = async () => { try { STATE.data.personal = await U().api(`/personal/collections/${b.dataset.uoDel}`, { method: "DELETE" }); renderDesk(host); } catch (er) { U().toast(er.message); } });
    host.querySelectorAll("[data-uo-res]").forEach((b) => b.onclick = async () => { try { await U().api(`/atlas/review/${b.dataset.uoRes}`, { method: "POST", body: JSON.stringify({ status: "RESOLVED", note: "Resolved in Desk" }) }); STATE.data.reviews = await U().api("/atlas/review?status=OPEN").then((r) => r.items || []); U().toast("Resolved"); renderDesk(host); } catch (er) { U().toast(er.message); } });
  }

  window.UOViews = { renderPulse, renderNetwork, renderVault, renderLab, renderDesk };
})();
