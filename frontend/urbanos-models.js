/* ============================================================================
   MERIDIAN 5.0 · Dynamic Urban Planning Models Studio (urbanos-models.js)
   12 reverse-engineered architectural, zoning, mobility, infrastructure,
   demographic & climate infographics grounded in published planning standards:
     • URDPFI 2014 (MoHUA India)     • NBC 2016 (BIS India)
     • NACTO Urban Street Design     • CPHEEO Water & SWM Manuals
     • ITDP TOD Standard             • Rational Method (Q = CIA / 360)
   Heuristic studio calculators — always verify local DCR / statutory norms.
   ============================================================================ */
(() => {
  "use strict";
  const U = () => window.UO;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const f1 = (n) => (Number.isFinite(n) ? n.toFixed(1) : "0.0");
  const f2 = (n) => (Number.isFinite(n) ? n.toFixed(2) : "0.00");

  /* ---------- Defaults & Studio Presets ---------- */
  const DEFAULTS = {
    far:     { plot: 1200, far: 2.5,  cov: 45, floorH: 3.3, roadW: 18, unitSqm: 90 },
    setback: { width: 22,  depth: 32, front: 6, rear: 3.5, side: 3.5, corner: 0 },
    parking: { bua: 8000,  ecsPer100: 1.5, evPct: 25, cyclePer100: 2.5, mode: 28 },
    water:   { pop: 10000, lpcd: 135, flushPct: 33, lossPct: 15, reusePct: 60 },
    waste:   { pop: 10000, kgCap: 0.45, wetPct: 55, dryPct: 30 },
    green:   { pop: 15000, sqmPerCap: 10, existingHa: 8.5 },
    row:     { foot: 3.0,  cycle: 2.0, green: 1.8, lane: 6.4, median: 1.8, park: 0 },
    pop:     { p0: 250000, rate: 2.2, years: 20 },
    tod:     { radius: 800, density: 280, far: 3.5, share: 45 },
    city15:  { transit: 6, school: 9, park: 7, clinic: 12, market: 5, jobs: 16 },
    climate: { canopy: 32, coolRoof: 45, modeShift: 26, solar: 40 },
    storm:   { areaHa: 15, rainMmHr: 65, impervious: 72, mitigation: 40 },
    shadow:  { height: 24, lat: 23, season: 0, gap: 18 },
    corridor:{ widthM: 12, carOcc: 1.3, busHeadway: 2, busCap: 80, lrtCars: 4 },
    landuse: { areaHa: 100, netDens: 280, resPct: 38, mixPct: 8, greenPct: 18, roadPct: 14 },
    rwh:     { roofSqm: 1200, rainMm: 950, coeff: 0.90, pop: 60 },
  };
  const STATE_M = JSON.parse(JSON.stringify(DEFAULTS));
  const PIN_A = {};
  const CATS = [
    ["all", "All (16)"],
    ["built", "Built Form"],
    ["mobility", "Mobility"],
    ["infra", "Infra & Water"],
    ["climate", "Climate"],
    ["plan", "Planning"],
  ];
  const MODEL_CAT = {
    far: "built", setback: "built", shadow: "built", parking: "built",
    row: "mobility", corridor: "mobility", tod: "mobility", city15: "mobility",
    water: "infra", waste: "infra", rwh: "infra", storm: "infra",
    green: "climate", climate: "climate",
    pop: "plan", landuse: "plan",
  };

  const svgIc = (d) => `<svg class="uo-m-ic" viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
  const MODEL_SVG = {
    far:     svgIc(`<path d="M12 2 20 6.5v11L12 22 4 17.5v-11z"/><path d="M12 11v11M20 6.5l-8 4.5-8-4.5M4 12l8 4.5 8-4.5"/>`),
    setback: svgIc(`<rect x="3" y="3" width="18" height="18" rx="1" stroke-dasharray="3 2"/><rect x="7" y="7" width="10" height="8"/><path d="M7 18h10M12 3v4"/>`),
    parking: svgIc(`<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M9 17V7h4a3 3 0 0 1 0 6H9"/>`),
    water:   svgIc(`<path d="M12 2.5C12 2.5 5 10.4 5 15a7 7 0 0 0 14 0c0-4.6-7-12.5-7-12.5z"/><path d="M9 15.5a3 3 0 0 0 3 2.5"/>`),
    waste:   svgIc(`<path d="M7 19H4.8a1.8 1.8 0 0 1-1.5-2.8L6 12m11 7h2.2a1.8 1.8 0 0 0 1.5-2.8L18 12M9 7l3-4 3 4M8.5 19h7M12 3v6"/>`),
    green:   svgIc(`<path d="M12 21v-7"/><circle cx="12" cy="9" r="5"/><path d="M8 12a4 4 0 0 1-2-3.5M16 12a4 4 0 0 0 2-3.5M6 21h12"/>`),
    row:     svgIc(`<path d="M4 20 8 4M20 20 16 4M12 5v2M12 11v2M12 17v2"/>`),
    pop:     svgIc(`<path d="M3 20h18M4 16l5-5 4 3 7-8"/><path d="M16 6h4v4"/>`),
    tod:     svgIc(`<circle cx="12" cy="12" r="9" stroke-dasharray="3 2"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.8" fill="currentColor" stroke="none"/>`),
    city15:  svgIc(`<polygon points="12 2 20.7 7 20.7 17 12 22 3.3 17 3.3 7"/><polygon points="12 7 16.5 9.6 16.5 14.4 12 17 7.5 14.4 7.5 9.6"/>`),
    climate: svgIc(`<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M2 12h3M19 12h3M4.9 19.1 7 17M17 7l2.1-2.1"/>`),
    storm:   svgIc(`<path d="M7 14a4 4 0 0 1-.4-8A5.5 5.5 0 0 1 17 7a3.5 3.5 0 0 1 .5 7z"/><path d="M8 18l-1 3M12 17l-1 4M16 18l-1 3"/>`),
    shadow:  svgIc(`<circle cx="7" cy="6" r="2.5"/><rect x="8" y="10" width="5" height="10"/><path d="M13 10l8 10H3M8.5 7.5l4.5 2.5" stroke-dasharray="2 2"/>`),
    corridor:svgIc(`<rect x="5" y="4" width="14" height="13" rx="2"/><path d="M5 11h14M8 20l1.5-3M16 20l-1.5-3M8.5 14h.01M15.5 14h.01"/>`),
    landuse: svgIc(`<rect x="3" y="3" width="18" height="18" rx="1"/><path d="M3 12h18M12 3v18M12 16h9"/>`),
    rwh:     svgIc(`<path d="M3 10 12 4l9 6M6 10v9a1 1 0 0 0 1 1h10a1 1 0 0 0 1-1v-9"/><path d="M12 12v5M9.5 15 12 17.5 14.5 15"/>`),
  };

  const META = {
    far:     { ic: "🏢", name: "FAR / FSI",    std: "URDPFI · DCR",       title: "FAR Volumetric Massing",        formula: "BUA = Plot × FAR  ·  Floors = ⌈BUA / Footprint⌉", note: "Axonometric massing with daylight angle check (1:1.5 vs road width)." },
    setback: { ic: "📐", name: "Setbacks",     std: "NBC 2016 · DCR",     title: "Plot Envelope & Fire Access",   formula: "Buildable = (W − 2·Side) × (D − Front − Rear)", note: "Checks minimum open space & NBC fire-tender side clearance (≥ 3.6 m)." },
    parking: { ic: "🚗", name: "Parking",      std: "NBC · URDPFI",       title: "ECS Bay Plan & EV Grid",        formula: "ECS = ⌈BUA/100 × Rate⌉  ·  Area = ECS × m²/ECS", note: "Surface (28 m²), Open (23 m²), or Basement (32 m²) incl. 6 m aisle." },
    water:   { ic: "💧", name: "Water LPCD",   std: "CPHEEO 135 LPCD",    title: "Water Balance & OHT Storage",   formula: "Gross = (Pop × LPCD / 10⁶) ÷ (1 − UFW%)", note: "Includes 80% STP return, greywater flushing loop & 10-hr OHT sizing." },
    waste:   { ic: "♻",  name: "Solid Waste",  std: "CPHEEO SWM 2016",    title: "Circular Waste Material Flow",  formula: "TPD = Pop × kg/cap/day ÷ 1000", note: "Auto-normalizes Wet / Dry / Inert shares and sizes 3T auto-tippers." },
    green:   { ic: "🌳", name: "Open Space",   std: "URDPFI · WHO",       title: "Open Space Hierarchy & Canopy", formula: "Req Ha = Pop × Norm(m²) ÷ 10,000", note: "Benchmarks WHO (9 m²/p) & URDPFI (10–12 m²/p) across park tiers." },
    row:     { ic: "🛣",  name: "Road ROW",     std: "NACTO · IRC:86",     title: "Complete Street Cross-Section", formula: "ROW = 2·(Foot+Cycle+Verge+Park) + Lanes + Median", note: "NACTO: 3.0 m (10 ft) urban lanes calm speeds; >3.3 m raises risk." },
    pop:     { ic: "📈", name: "Population",   std: "URDPFI · Census",    title: "Demographic Projection Fan",    formula: "Geo: P₀(1+r)ᵗ  ·  Exp: P₀e^(rt)  ·  Arith: P₀(1+rt)", note: "Compares 3 growth methods with doubling time & housing demand (HH 4.5)." },
    tod:     { ic: "🚇", name: "TOD Hub",      std: "ITDP TOD Standard",  title: "800 m Station Catchment",       formula: "Area = πR²  ·  Trips = Res × Share × 1.45", note: "Concentric 400 m (5 min) / 800 m (10 min) rings with FAR taper." },
    city15:  { ic: "⬟",  name: "15-Min City",  std: "Chrono-Urbanism",    title: "6-Axis Access Radar",           formula: "Index = avg(clamp(100 − (min−3)×3.7))", note: "Plots 6 daily amenities against 5, 10, 15 & 20-minute walk rings." },
    climate: { ic: "☀",  name: "Heat & CO₂",   std: "UHI · Net Zero",     title: "Thermal Mitigation & Decarb",   formula: "−ΔT = 0.045·Canopy + 0.018·CoolRoof", note: "Compares urban asphalt heat dome vs canopy & high-albedo retrofit." },
    storm:   { ic: "🌧",  name: "Runoff",       std: "Rational Q=CIA/360", title: "Hydrograph & Sponge Retrofit",  formula: "Q = (C × I × A) ÷ 360  [m³/s]", note: "Attenuates peak flash flow via bioswales & permeable detention." },
    shadow:  { ic: "◐",  name: "Solar Shadow", std: "Solar Geometry",     title: "Noon Shadow & Daylight Check",  formula: "α = 90° − |Lat − δ|  ·  L = H ÷ tan(α)", note: "Season δ: −23.4° Winter, 0° Equinox, +23.4° Summer solstice." },
    corridor:{ ic: "🚌", name: "Lane PHPDT",   std: "NACTO Transit Guide",title: "Corridor Person Throughput",    formula: "PHPDT = Veh/hr × Occupancy × (Width / 3.0 m)", note: "Reverse-engineered from NACTO 'Designing to Move People' (10 ft lane)." },
    landuse: { ic: "◩",  name: "Land-Use Mix", std: "URDPFI 2014",        title: "Proposed Land-Use Allocation",  formula: "Pop = AreaHa × (Res% / 100) × Net Density", note: "Benchmarks URDPFI residential, green & circulation shares." },
    rwh:     { ic: "⛆",  name: "Rain Harvest", std: "CGWB · NBC 2016",    title: "Roof Harvesting & Recharge Pit",formula: "Yield = Roof(m²) × Rain(m) × C × 0.85", note: "Includes 15% first-flush & filter loss; RCC C = 0.90 (TxDOT/CGWB)." },
  };

  const PRESETS = {
    far:     [["Low-Rise", { plot: 600, far: 1.25, cov: 55, floorH: 3.1, roadW: 9, unitSqm: 110 }],
              ["Mid-Rise", { plot: 1200, far: 2.5, cov: 45, floorH: 3.3, roadW: 18, unitSqm: 90 }],
              ["TOD Tower",{ plot: 2500, far: 4.5, cov: 35, floorH: 3.4, roadW: 30, unitSqm: 85 }],
              ["Super-Core",{ plot: 4000, far: 6.0, cov: 30, floorH: 3.6, roadW: 45, unitSqm: 80 }]],
    setback: [["Row Plot", { width: 12, depth: 20, front: 3, rear: 2, side: 1.5, corner: 0 }],
              ["Standard", { width: 22, depth: 32, front: 6, rear: 3.5, side: 3.5, corner: 0 }],
              ["High-Rise",{ width: 40, depth: 50, front: 9, rear: 6, side: 6, corner: 1 }],
              ["Campus",   { width: 55, depth: 70, front: 12, rear: 8, side: 7, corner: 1 }]],
    parking: [["Open Lot", { bua: 3000, ecsPer100: 1.0, evPct: 15, cyclePer100: 2, mode: 23 }],
              ["Office",   { bua: 8000, ecsPer100: 1.5, evPct: 25, cyclePer100: 2.5, mode: 28 }],
              ["Mall / TOD",{ bua: 20000, ecsPer100: 2.0, evPct: 35, cyclePer100: 3, mode: 32 }],
              ["Low-Car",  { bua: 10000, ecsPer100: 0.75, evPct: 50, cyclePer100: 5, mode: 28 }]],
    water:   [["Small Town",{ pop: 5000, lpcd: 70, flushPct: 28, lossPct: 20, reusePct: 20 }],
              ["URDPFI 135",{ pop: 10000, lpcd: 135, flushPct: 33, lossPct: 15, reusePct: 60 }],
              ["Metro 150", { pop: 50000, lpcd: 150, flushPct: 33, lossPct: 12, reusePct: 80 }],
              ["Water-Smart",{ pop: 25000, lpcd: 110, flushPct: 35, lossPct: 8, reusePct: 95 }]],
    waste:   [["Town",     { pop: 5000, kgCap: 0.35, wetPct: 60, dryPct: 25 }],
              ["Tier-2",   { pop: 15000, kgCap: 0.45, wetPct: 55, dryPct: 30 }],
              ["Metro",    { pop: 50000, kgCap: 0.65, wetPct: 48, dryPct: 36 }],
              ["Zero-W",   { pop: 20000, kgCap: 0.4, wetPct: 58, dryPct: 37 }]],
    green:   [["Dense Ward",{ pop: 25000, sqmPerCap: 10, existingHa: 5.5 }],
              ["WHO Min",   { pop: 15000, sqmPerCap: 9, existingHa: 13.5 }],
              ["URDPFI 12", { pop: 15000, sqmPerCap: 12, existingHa: 18 }],
              ["Garden City",{ pop: 15000, sqmPerCap: 15, existingHa: 28 }]],
    row:     [["Local 12m",    { foot: 2.0, cycle: 0,   green: 0.9, lane: 6.0, median: 0,   park: 0 }],
              ["Collector 18m",{ foot: 2.5, cycle: 1.5, green: 1.2, lane: 6.0, median: 1.2, park: 0 }],
              ["Arterial 30m", { foot: 3.0, cycle: 2.0, green: 1.8, lane: 12.0, median: 3.2, park: 0 }],
              ["BRT 42m",      { foot: 3.5, cycle: 2.5, green: 2.0, lane: 12.0, median: 7.0, park: 2.0 }]],
    pop:     [["Stable",   { p0: 250000, rate: 0.8, years: 20 }],
              ["Tier-2",   { p0: 250000, rate: 2.2, years: 20 }],
              ["Boomtown", { p0: 250000, rate: 4.1, years: 20 }],
              ["Mega 30y", { p0: 800000, rate: 2.8, years: 30 }]],
    tod:     [["Bus Stop",  { radius: 400, density: 160, far: 2.0, share: 28 }],
              ["Metro Core",{ radius: 800, density: 280, far: 3.5, share: 45 }],
              ["Mega Hub",  { radius: 800, density: 480, far: 5.5, share: 62 }],
              ["1.2km Bike",{ radius: 1200, density: 220, far: 3.0, share: 40 }]],
    city15:  [["Sprawl",   { transit: 22, school: 20, park: 18, clinic: 25, market: 16, jobs: 28 }],
              ["Mixed",    { transit: 8,  school: 11, park: 9,  clinic: 14, market: 6,  jobs: 19 }],
              ["Paris-15", { transit: 5,  school: 7,  park: 6,  clinic: 10, market: 4,  jobs: 14 }],
              ["Ideal 10", { transit: 4,  school: 6,  park: 5,  clinic: 8,  market: 4,  jobs: 10 }]],
    climate: [["Baseline", { canopy: 10, coolRoof: 10, modeShift: 6,  solar: 8 }],
              ["Retrofit", { canopy: 32, coolRoof: 45, modeShift: 26, solar: 40 }],
              ["Cool City",{ canopy: 48, coolRoof: 80, modeShift: 38, solar: 70 }],
              ["Net-Zero", { canopy: 55, coolRoof: 95, modeShift: 50, solar: 90 }]],
    storm:   [["Cloudburst",{ areaHa: 20, rainMmHr: 110, impervious: 85, mitigation: 10 }],
              ["Monsoon",   { areaHa: 15, rainMmHr: 65,  impervious: 72, mitigation: 40 }],
              ["Sponge",    { areaHa: 15, rainMmHr: 65,  impervious: 48, mitigation: 70 }],
              ["Park Basin",{ areaHa: 25, rainMmHr: 50,  impervious: 35, mitigation: 75 }]],
    shadow:  [["Bhopal Win",{ height: 24, lat: 23, season: -23.4, gap: 18 }],
              ["Delhi Win", { height: 30, lat: 29, season: -23.4, gap: 22 }],
              ["Equinox",   { height: 24, lat: 23, season: 0,     gap: 18 }],
              ["London Win",{ height: 24, lat: 51, season: -23.4, gap: 36 }]],
    corridor:[["12m Street",{ widthM: 12, carOcc: 1.3, busHeadway: 2, busCap: 80, lrtCars: 4 }],
              ["20m Ave",   { widthM: 20, carOcc: 1.3, busHeadway: 1.5, busCap: 100, lrtCars: 4 }],
              ["30m Spine", { widthM: 30, carOcc: 1.5, busHeadway: 1, busCap: 100, lrtCars: 6 }],
              ["3m Single", { widthM: 3,  carOcc: 1.2, busHeadway: 2, busCap: 60, lrtCars: 4 }]],
    landuse: [["Small Town",{ areaHa: 60,  netDens: 180, resPct: 48, mixPct: 6, greenPct: 16, roadPct: 12 }],
              ["Medium",    { areaHa: 100, netDens: 280, resPct: 38, mixPct: 8, greenPct: 18, roadPct: 14 }],
              ["Metro",     { areaHa: 250, netDens: 420, resPct: 34, mixPct: 12, greenPct: 20, roadPct: 15 }],
              ["Hill Town", { areaHa: 50,  netDens: 150, resPct: 45, mixPct: 5, greenPct: 18, roadPct: 10 }]],
    rwh:     [["Home RCC",  { roofSqm: 200,  rainMm: 950,  coeff: 0.90, pop: 6 }],
              ["Apartment", { roofSqm: 1200, rainMm: 950,  coeff: 0.90, pop: 60 }],
              ["Campus",    { roofSqm: 5000, rainMm: 1150, coeff: 0.85, pop: 350 }],
              ["Arid Zone", { roofSqm: 2000, rainMm: 450,  coeff: 0.90, pop: 80 }]],
  };

  const SLIDERS = {
    far:     [["plot", "Plot Area", 200, 10000, 100, " m²"], ["far", "Allowed FAR / FSI", 0.5, 6.5, 0.25, "×"], ["cov", "Ground Coverage", 20, 80, 5, "%"], ["floorH", "Floor-to-Floor", 2.8, 4.5, 0.1, " m"], ["roadW", "Abutting Road", 6, 45, 3, " m"], ["unitSqm", "Avg Unit Size", 50, 180, 5, " m²"]],
    setback: [["width", "Plot Width", 8, 65, 1, " m"], ["depth", "Plot Depth", 12, 85, 1, " m"], ["front", "Front Setback", 1.5, 15, 0.5, " m"], ["rear", "Rear Setback", 1.5, 12, 0.5, " m"], ["side", "Side Setback (ea)", 1, 10, 0.5, " m"], ["corner", "Corner Plot (0/1)", 0, 1, 1, ""]],
    parking: [["bua", "Built-Up Area", 1000, 40000, 500, " m²"], ["ecsPer100", "ECS / 100 m²", 0.5, 3.5, 0.25, ""], ["evPct", "EV Ready Share", 0, 70, 5, "%"], ["cyclePer100", "Cycles / 100 m²", 0, 6, 0.5, ""], ["mode", "m² / ECS (23/28/32)", 23, 32, 1, " m²"]],
    water:   [["pop", "Population", 1000, 100000, 1000, ""], ["lpcd", "Demand (LPCD)", 70, 200, 5, " L"], ["flushPct", "Flushing Share", 15, 45, 1, "%"], ["lossPct", "UFW Loss", 5, 35, 1, "%"], ["reusePct", "STP Flush Reuse", 0, 100, 5, "%"]],
    waste:   [["pop", "Population", 1000, 100000, 1000, ""], ["kgCap", "kg / Person / Day", 0.2, 1.0, 0.05, " kg"], ["wetPct", "Wet Organic", 25, 75, 1, "%"], ["dryPct", "Dry Recyclable", 10, 50, 1, "%"]],
    green:   [["pop", "Population", 1000, 100000, 1000, ""], ["sqmPerCap", "Target Norm", 4, 20, 1, " m²"], ["existingHa", "Existing Parks", 0, 120, 0.5, " ha"]],
    row:     [["foot", "Sidewalk Zone (ea)", 1.5, 5.0, 0.5, " m"], ["cycle", "Cycle Track (ea)", 0, 3.5, 0.5, " m"], ["green", "Tree/Bioswale (ea)", 0, 3.0, 0.2, " m"], ["lane", "Carriageway Total", 5.5, 18.0, 0.2, " m"], ["median", "Median / BRT", 0, 7.0, 0.2, " m"], ["park", "Parking Bay (ea)", 0, 2.5, 0.5, " m"]],
    pop:     [["p0", "Base Population", 10000, 1000000, 10000, ""], ["rate", "Annual Growth", 0.4, 6.0, 0.1, "%"], ["years", "Horizon", 5, 40, 5, " yr"]],
    tod:     [["radius", "Catchment Radius", 300, 1200, 50, " m"], ["density", "Base Density", 80, 650, 10, " p/ha"], ["far", "Corridor FAR", 1, 8, 0.2, "×"], ["share", "Transit Mode Share", 10, 75, 1, "%"]],
    city15:  [["transit", "Transit Stop", 3, 30, 1, " min"], ["school", "Primary School", 3, 30, 1, " min"], ["park", "Public Park", 3, 30, 1, " min"], ["clinic", "Health Clinic", 3, 30, 1, " min"], ["market", "Fresh Market", 3, 30, 1, " min"], ["jobs", "Job Cluster", 3, 30, 1, " min"]],
    climate: [["canopy", "Tree Canopy", 5, 65, 1, "%"], ["coolRoof", "Cool Roof Area", 0, 100, 5, "%"], ["modeShift", "EV / Transit Shift", 0, 55, 2, "%"], ["solar", "Rooftop Solar", 0, 95, 5, "%"]],
    storm:   [["areaHa", "Catchment Area", 1, 100, 1, " ha"], ["rainMmHr", "Storm Intensity", 15, 150, 5, " mm/h"], ["impervious", "Impervious Cover", 15, 98, 1, "%"], ["mitigation", "Bioswale Capture", 0, 80, 5, "%"]],
    shadow:  [["height", "Building Height", 6, 90, 2, " m"], ["lat", "Latitude (°N/S)", 8, 55, 1, "°"], ["season", "Solar Declination", -23.4, 23.4, 2.6, "°"], ["gap", "Block Spacing", 6, 60, 2, " m"]],
    corridor:[["widthM", "Corridor Width", 3, 36, 3, " m"], ["carOcc", "Car Occupancy", 1.0, 2.5, 0.1, " pax"], ["busHeadway", "Bus Headway", 0.75, 10, 0.25, " min"], ["busCap", "Bus Capacity", 40, 120, 10, " pax"], ["lrtCars", "LRT Cars / Train", 2, 6, 1, ""]],
    landuse: [["areaHa", "Total Site Area", 20, 500, 10, " ha"], ["netDens", "Net Res. Density", 80, 600, 10, " p/ha"], ["resPct", "Residential % (Yellow)", 25, 55, 1, "%"], ["mixPct", "Mixed Use % (Orange)", 0, 22, 1, "%"], ["greenPct", "Open Space % (Green)", 10, 30, 1, "%"], ["roadPct", "Circulation % (Grey)", 8, 22, 1, "%"]],
    rwh:     [["roofSqm", "Roof Catchment", 100, 10000, 100, " m²"], ["rainMm", "Annual Rainfall", 250, 2500, 50, " mm"], ["coeff", "Runoff Coeff C", 0.50, 0.95, 0.05, ""], ["pop", "Users / Residents", 5, 600, 5, ""]],
  };

  /* ---------- Shared Blueprint SVG Chrome ---------- */
  function svgWrap(id, inner, vb = "0 0 680 390") {
    return `<svg class="uo-cad-svg" viewBox="${vb}" role="img" aria-label="${id}">
      <defs>
        <pattern id="cadGrid-${id}" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1.5" cy="1.5" r="0.95" fill="var(--cad-dot)"/>
        </pattern>
        <pattern id="hatch-${id}" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="8" stroke="#22c55e" stroke-width="1.4" opacity="0.4"/>
        </pattern>
        <pattern id="hatchRed-${id}" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
          <line x1="0" y1="0" x2="0" y2="8" stroke="#f43f5e" stroke-width="1.3" opacity="0.35"/>
        </pattern>
        <linearGradient id="skyGrad-${id}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="rgba(56,189,248,0.16)"/>
          <stop offset="100%" stop-color="rgba(15,23,42,0)"/>
        </linearGradient>
        <linearGradient id="waterGrad-${id}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.92"/>
          <stop offset="100%" stop-color="#0284c7" stop-opacity="0.72"/>
        </linearGradient>
        <linearGradient id="heatGrad-${id}" x1="0" y1="1" x2="0" y2="0">
          <stop offset="0%" stop-color="#f43f5e" stop-opacity="0.05"/>
          <stop offset="100%" stop-color="#f97316" stop-opacity="0.58"/>
        </linearGradient>
        <linearGradient id="coolGrad-${id}" x1="0" y1="1" x2="0" y2="0">
          <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.05"/>
          <stop offset="100%" stop-color="#22c55e" stop-opacity="0.5"/>
        </linearGradient>
        <marker id="arr-${id}" viewBox="0 0 8 8" refX="4" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
          <path d="M 0 1 L 8 4 L 0 7 z" fill="var(--cad-dim)"/>
        </marker>
      </defs>
      <rect width="100%" height="100%" rx="12" fill="url(#cadGrid-${id})"/>
      ${inner}
    </svg>`;
  }

  function dimLine(x1, y1, x2, y2, label, id, offsetY = -6) {
    const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
    return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="var(--cad-dim)" stroke-width="1.2" marker-start="url(#arr-${id})" marker-end="url(#arr-${id})"/>
      <text x="${mx}" y="${my + offsetY}" text-anchor="middle" fill="var(--ink)" font-family="JetBrains Mono" font-size="10.5" font-weight="600">${label}</text>`;
  }

  function kpiRow(items) {
    return `<div class="uo-kpis uo-model-kpis">${items.map(([lbl, val, sub, col]) =>
      `<div class="uo-kpi" style="${col ? `--kpi-accent:${col}` : ""}"><span>${lbl}</span><strong${col ? ` style="color:${col}"` : ""}>${val}</strong>${sub ? `<small>${sub}</small>` : ""}</div>`
    ).join("")}</div>`;
  }

  function badgeHtml(level, text) {
    const cls = level === "ok" ? "st-ok" : level === "warn" ? "st-warn" : "st-bad";
    const ic = level === "ok" ? "●" : level === "warn" ? "▲" : "■";
    return `<span class="uo-status-pill ${cls}">${ic} ${text}</span>`;
  }

  /* ---------- 12 Reverse-Engineered Studio Renderers ---------- */
  function buildModel(tool, F) {
    const v = STATE_M[tool];

    if (tool === "far") {
      const bua = Math.round(v.plot * v.far);
      const fp = Math.round(v.plot * v.cov / 100);
      const floors = Math.max(1, Math.ceil(bua / Math.max(1, fp)));
      const h = floors * v.floorH;
      const openPct = 100 - v.cov;
      const units = Math.max(1, Math.round((bua * 0.78) / v.unitSqm)); // 78% carpet/saleable efficiency
      const pop = Math.round(units * 4.5);
      const pph = Math.round(pop / (v.plot / 10000));
      const maxDaylightH = v.roadW * 1.5;
      const ok = h <= maxDaylightH;

      // True axonometric plot + extruded massing tower
      const cx = 310, baseY = 305;
      const pHalfW = 155, pHalfH = 74;
      const sc = Math.sqrt(v.cov / 100);
      const bW = Math.max(38, pHalfW * sc * 0.88), bH = Math.max(18, pHalfH * sc * 0.88);
      const fShow = Math.min(18, floors);
      const slabH = clamp(210 / Math.max(fShow, 4), 8, 22);
      const totPx = fShow * slabH;
      const topY = baseY - totPx;

      let slabs = "";
      for (let i = 0; i < fShow; i++) {
        const y = baseY - i * slabH;
        const leftFace = `<polygon points="${cx - bW},${y} ${cx},${y + bH} ${cx},${y + bH - slabH} ${cx - bW},${y - slabH}" fill="#3730a3" opacity="${(0.86 + (i / fShow) * 0.14).toFixed(2)}" stroke="rgba(255,255,255,0.12)" stroke-width="0.6"/>`;
        const rightFace = `<polygon points="${cx},${y + bH} ${cx + bW},${y} ${cx + bW},${y - slabH} ${cx},${y + bH - slabH}" fill="#0284c7" opacity="${(0.82 + (i / fShow) * 0.18).toFixed(2)}" stroke="rgba(255,255,255,0.15)" stroke-width="0.6"/>`;
        // tiny mullions
        const mulL = `<line x1="${cx - bW * 0.5}" y1="${y + bH * 0.5 - 1}" x2="${cx - bW * 0.5}" y2="${y + bH * 0.5 - slabH + 1}" stroke="rgba(224,242,254,0.35)" stroke-width="0.8"/>`;
        const mulR = `<line x1="${cx + bW * 0.5}" y1="${y + bH * 0.5 - 1}" x2="${cx + bW * 0.5}" y2="${y + bH * 0.5 - slabH + 1}" stroke="rgba(224,242,254,0.45)" stroke-width="0.8"/>`;
        slabs += leftFace + rightFace + (slabH > 9 ? mulL + mulR : "");
      }
      const roof = `<polygon points="${cx - bW},${topY} ${cx},${topY - bH} ${cx + bW},${topY} ${cx},${topY + bH}" fill="#38bdf8" stroke="#e0f2fe" stroke-width="1.2"/>`;
      // Adjacent road ribbon along bottom-right
      const road = `<polygon points="${cx},${baseY + pHalfH} ${cx + pHalfW + 58},${baseY + 22} ${cx + pHalfW + 86},${baseY + 38} ${cx + 28},${baseY + pHalfH + 18}" fill="rgba(148,163,184,0.22)" stroke="var(--line-hi)" stroke-width="1"/>
        <text x="${cx + pHalfW + 40}" y="${baseY + 62}" fill="var(--muted)" font-family="JetBrains Mono" font-size="10" text-anchor="middle">${v.roadW}m ROAD</text>`;
      // Height dimension line
      const dimX = cx + bW + 42;
      const hDim = `<line x1="${cx + bW + 8}" y1="${topY}" x2="${dimX + 8}" y2="${topY}" stroke="var(--cad-dim)" stroke-dasharray="3 3"/>
        <line x1="${cx + bW + 8}" y1="${baseY}" x2="${dimX + 8}" y2="${baseY}" stroke="var(--cad-dim)" stroke-dasharray="3 3"/>
        <line x1="${dimX}" y1="${topY}" x2="${dimX}" y2="${baseY}" stroke="#38bdf8" stroke-width="1.5" marker-start="url(#arr-far)" marker-end="url(#arr-far)"/>
        <text x="${dimX + 12}" y="${(topY + baseY) / 2 + 4}" fill="#38bdf8" font-family="JetBrains Mono" font-size="11.5" font-weight="700">${f1(h)} m</text>
        <text x="${dimX + 12}" y="${(topY + baseY) / 2 + 19}" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">${floors} floors</text>`;
      // Daylight cone line
      const dlY = clamp(baseY - maxDaylightH * 3.1, 44, baseY - 25);
      const dlNote = `<line x1="65" y1="${dlY}" x2="${cx + bW + 100}" y2="${dlY}" stroke="${ok ? "#22c55e" : "#f43f5e"}" stroke-width="1.3" stroke-dasharray="6 4"/>
        <text x="68" y="${dlY - 6}" fill="${ok ? "#22c55e" : "#f43f5e"}" font-family="JetBrains Mono" font-size="9.5" font-weight="700">1:1.5 ROAD ENVELOPE MAX ≈ ${f1(maxDaylightH)} m</text>`;

      // Ground plot polygon + green shadow
      const plotPoly = `<polygon points="${cx - pHalfW},${baseY} ${cx},${baseY - pHalfH} ${cx + pHalfW},${baseY} ${cx},${baseY + pHalfH}" fill="url(#hatch-far)" stroke="#22c55e" stroke-width="1.8"/>`;
      // Annotation panel left-top
      const info = `<text x="26" y="34" fill="var(--muted)" font-family="JetBrains Mono" font-size="10" letter-spacing="0.08em">AXONOMETRIC MASSING · FAR ${v.far}× · COV ${v.cov}%</text>
        <text x="26" y="54" fill="var(--ink)" font-family="Space Grotesk" font-size="16" font-weight="700">${F(bua)} m² BUA</text>
        <text x="26" y="72" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">Open plot: ${openPct}% · Est. ${units} dwelling units</text>`;

      return {
        status: ok ? badgeHtml("ok", `Daylight Envelope OK (${f1(h)} / ${f1(maxDaylightH)} m)`) : badgeHtml("warn", `Exceeds 1:1.5 Envelope (+${f1(h - maxDaylightH)} m)`),
        svg: svgWrap("far", `${plotPoly}${road}${slabs}${roof}${dlNote}${hDim}${info}`),
        kpis: kpiRow([
          ["Total BUA", `${F(bua)} m²`, `${v.far}× on ${F(v.plot)} m²`, "#38bdf8"],
          ["Footprint", `${F(fp)} m²`, `${openPct}% open plot`, "#22c55e"],
          ["Height", `${f1(h)} m`, `${floors} fl × ${v.floorH} m`, ok ? "#818cf8" : "#f97316"],
          ["Est. Units", `${F(units)}`, `~${F(pop)} residents`, "#ec4899"],
          ["Net Density", `${F(pph)}`, "persons / ha", "#eab308"],
        ]),
        summary: `FAR Model | Plot ${v.plot} m2 | FAR ${v.far} | Coverage ${v.cov}% | BUA ${bua} m2 | ${floors} floors (${f1(h)} m) | Est ${units} units (~${pop} pop, ${pph} pph)`,
      };
    }

    if (tool === "setback") {
      const bw = Math.max(0, v.width - v.side * (v.corner ? 1 : 2) - (v.corner ? v.front * 0.65 : 0));
      const bd = Math.max(0, v.depth - v.front - v.rear);
      const area = Math.round(bw * bd);
      const plot = v.width * v.depth;
      const pct = plot ? Math.round(area / plot * 100) : 0;
      const osr = 100 - pct;
      const fireOk = v.side >= 3.6 && v.rear >= 3.6;
      const invalid = bw <= 0 || bd <= 0;

      const sc = Math.min(340 / v.width, 235 / v.depth);
      const pw = v.width * sc, pd = v.depth * sc;
      const ox = (680 - pw) / 2, oy = 68;
      const leftSb = v.side * sc;
      const rightSb = (v.corner ? v.front * 0.65 : v.side) * sc;
      const rearSb = v.rear * sc, frontSb = v.front * sc;
      const bpx = Math.max(0, pw - leftSb - rightSb), bpy = Math.max(0, pd - rearSb - frontSb);

      const road = `<rect x="${ox - 55}" y="${oy + pd}" width="${pw + 110}" height="46" fill="rgba(148,163,184,0.18)" stroke="var(--line-hi)"/>
        <line x1="${ox - 55}" y1="${oy + pd + 23}" x2="${ox + pw + 55}" y2="${oy + pd + 23}" stroke="var(--cad-dim)" stroke-dasharray="10 8" stroke-width="1.3"/>
        <text x="340" y="${oy + pd + 38}" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">ACCESS ROAD · FRONTAGE ${v.width} m</text>`;
      const plotRect = `<rect x="${ox}" y="${oy}" width="${pw}" height="${pd}" fill="url(#hatch-setback)" stroke="#22c55e" stroke-width="2"/>`;
      const buildRect = invalid ? `<text x="340" y="${oy + pd / 2}" text-anchor="middle" fill="#f43f5e" font-family="Space Grotesk" font-size="16" font-weight="700">NO BUILDABLE CORE</text>`
        : `<rect x="${ox + leftSb}" y="${oy + rearSb}" width="${bpx}" height="${bpy}" rx="3" fill="rgba(56,189,248,0.28)" stroke="#38bdf8" stroke-width="2.2"/>
           <line x1="${ox + leftSb}" y1="${oy + rearSb}" x2="${ox + leftSb + bpx}" y2="${oy + rearSb + bpy}" stroke="rgba(56,189,248,0.35)" stroke-dasharray="4 4"/>
           <line x1="${ox + leftSb + bpx}" y1="${oy + rearSb}" x2="${ox + leftSb}" y2="${oy + rearSb + bpy}" stroke="rgba(56,189,248,0.35)" stroke-dasharray="4 4"/>
           <text x="${ox + leftSb + bpx / 2}" y="${oy + rearSb + bpy / 2 - 4}" text-anchor="middle" fill="var(--ink)" font-family="Space Grotesk" font-size="15" font-weight="700">${F(area)} m²</text>
           <text x="${ox + leftSb + bpx / 2}" y="${oy + rearSb + bpy / 2 + 14}" text-anchor="middle" fill="#38bdf8" font-family="JetBrains Mono" font-size="10.5">${f1(bw)} m × ${f1(bd)} m</text>`;
      const dims = `${dimLine(ox, oy - 18, ox + pw, oy - 18, `W = ${v.width} m`, "setback")}
        ${dimLine(ox - 24, oy, ox - 24, oy + pd, `${v.depth} m`, "setback", 4)}
        <text x="${ox + pw / 2}" y="${oy + rearSb / 2 + 4}" text-anchor="middle" fill="#22c55e" font-family="JetBrains Mono" font-size="9.5">REAR ${v.rear}m</text>
        <text x="${ox + pw / 2}" y="${oy + pd - frontSb / 2 + 4}" text-anchor="middle" fill="#22c55e" font-family="JetBrains Mono" font-size="9.5">FRONT ${v.front}m</text>
        <text x="${ox + leftSb / 2}" y="${oy + pd / 2}" text-anchor="middle" fill="#22c55e" font-family="JetBrains Mono" font-size="8.5" transform="rotate(-90 ${ox + leftSb / 2} ${oy + pd / 2})">SIDE ${v.side}m</text>`;
      const north = `<g transform="translate(626 42)"><circle r="18" fill="var(--card)" stroke="var(--line-hi)"/><path d="M0 -11 L5 7 L0 3 L-5 7 Z" fill="#38bdf8"/><text y="-14" text-anchor="middle" fill="var(--muted)" font-size="7" font-family="JetBrains Mono">N</text></g>`;
      const cornerRoad = v.corner ? `<rect x="${ox + pw}" y="${oy - 20}" width="32" height="${pd + 66}" fill="rgba(148,163,184,0.18)" stroke="var(--line-hi)"/><text x="${ox + pw + 16}" y="${oy + pd / 2}" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="8.5" transform="rotate(90 ${ox + pw + 16} ${oy + pd / 2})">SIDE ROAD</text>` : "";

      return {
        status: invalid ? badgeHtml("bad", "Setbacks Exceed Plot Dimensions") : fireOk ? badgeHtml("ok", "NBC Fire Tender Margin Met (≥ 3.6 m)") : badgeHtml("warn", "Narrow Side/Rear for Fire Access (< 3.6 m)"),
        svg: svgWrap("setback", `<text x="26" y="30" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">ARCHITECTURAL SITE PLAN · ${v.corner ? "CORNER PLOT" : "INTERIOR PLOT"}</text>${road}${cornerRoad}${plotRect}${buildRect}${dims}${north}`),
        kpis: kpiRow([
          ["Buildable", `${F(area)} m²`, `${f1(bw)} × ${f1(bd)} m`, "#38bdf8"],
          ["Ground Cov.", `${pct}%`, `Plot ${F(plot)} m²`, pct <= 55 ? "#22c55e" : "#f97316"],
          ["Open Ratio", `${osr}%`, "Setback margin", "#22d3ee"],
          ["Fire Access", fireOk ? "PASS" : "CHECK", `Side ${v.side} · Rear ${v.rear} m`, fireOk ? "#22c55e" : "#f43f5e"],
        ]),
        summary: `Setback Plan | ${v.width}x${v.depth}m (${plot} m2) | Buildable ${area} m2 (${pct}% cov, ${osr}% open) | Fire access ${fireOk ? "PASS" : "CHECK"}`,
      };
    }

    if (tool === "parking") {
      const ecs = Math.ceil((v.bua / 100) * v.ecsPer100);
      const ev = Math.ceil(ecs * v.evPct / 100);
      const ada = Math.max(1, Math.ceil(ecs * 0.05));
      const cyc = Math.ceil((v.bua / 100) * v.cyclePer100);
      const area = Math.round(ecs * v.mode);
      const levelLabel = v.mode <= 24 ? "Open Lot (23 m²/ECS)" : v.mode <= 29 ? "Surface Bay (28 m²/ECS)" : "Basement / Stilt (32 m²/ECS)";

      // Architectural bay layout: 2 opposing rows of 14 bays + 6 m aisle
      const showCols = 14, totalShown = 28;
      const evShown = Math.round((totalShown * v.evPct) / 100);
      let bays = "";
      for (let i = 0; i < totalShown; i++) {
        const row = i < showCols ? 0 : 1;
        const col = i % showCols;
        const x = 58 + col * 40, y = row === 0 ? 78 : 226;
        const isAda = i === 0 || i === showCols;
        const isEv = !isAda && i < evShown + 1;
        const fill = isAda ? "rgba(234,179,8,0.28)" : isEv ? "rgba(34,211,238,0.26)" : "rgba(99,102,241,0.20)";
        const stroke = isAda ? "#eab308" : isEv ? "#22d3ee" : "#818cf8";
        bays += `<rect x="${x}" y="${y}" width="35" height="68" rx="3" fill="${fill}" stroke="${stroke}" stroke-width="1.3"/>
          <text x="${x + 17.5}" y="${y + 39}" text-anchor="middle" fill="${stroke}" font-family="JetBrains Mono" font-size="11" font-weight="700">${isAda ? "♿" : isEv ? "⚡" : "P"}</text>`;
      }
      const aisle = `<rect x="50" y="150" width="576" height="72" fill="rgba(148,163,184,0.10)" stroke="var(--line-hi)" stroke-dasharray="6 5"/>
        <text x="340" y="190" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="11">6.0 m TWO-WAY DRIVE AISLE (2.5 × 5.0 m BAYS)  →  ←</text>`;
      const cycZone = `<rect x="58" y="316" width="560" height="44" rx="8" fill="rgba(34,197,94,0.12)" stroke="#22c55e" stroke-dasharray="4 3"/>
        <text x="338" y="342" text-anchor="middle" fill="#22c55e" font-family="JetBrains Mono" font-size="11" font-weight="600">COVERED CYCLE ZONE · ${F(cyc)} BICYCLE RACKS (~${Math.round(cyc * 1.4)} m²)  ·  ${ev} EV CHARGERS</text>`;

      return {
        status: v.evPct >= 20 ? badgeHtml("ok", `EV Mandate Met (${v.evPct}% ≥ 20% MoHUA norm)`) : badgeHtml("warn", `Low EV Readiness (${v.evPct}% < 20% target)`),
        svg: svgWrap("parking", `<text x="26" y="32" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">PROPORTIONAL BAY LAYOUT · ${levelLabel.toUpperCase()}</text><text x="26" y="54" fill="var(--ink)" font-family="Space Grotesk" font-size="16" font-weight="700">${F(ecs)} Total ECS · ${F(area)} m² Footprint</text>${bays}${aisle}${cycZone}`),
        kpis: kpiRow([
          ["Total ECS", F(ecs), `${v.ecsPer100} / 100 m²`, "#818cf8"],
          ["EV Bays", F(ev), `${v.evPct}% share`, "#22d3ee"],
          ["Accessible", F(ada), "~5% NBC norm", "#eab308"],
          ["Cycle Racks", F(cyc), `${Math.round(cyc * 1.4)} m²`, "#22c55e"],
          ["Gross Area", `${F(area)} m²`, `${v.mode} m² / ECS`, "#38bdf8"],
        ]),
        summary: `Parking | BUA ${v.bua} m2 | ${ecs} ECS (${area} m2) | ${ev} EV | ${ada} ADA | ${cyc} Cycles`,
      };
    }

    if (tool === "water") {
      const net = (v.pop * v.lpcd) / 1e6;
      const gross = net / (1 - v.lossPct / 100);
      const loss = gross - net;
      const flush = net * (v.flushPct / 100);
      const dom = net - flush;
      const stp = net * 0.80;
      const recycled = Math.min(flush, stp * (v.reusePct / 100));
      const freshSaved = recycled;
      const netFresh = Math.max(0, gross - freshSaved);
      const ohtKL = Math.round(net * 1000 * (10 / 24)); // 10-hr storage
      const ok = v.lpcd >= 135 && v.lossPct <= 15;

      // Sankey-style horizontal flow diagram + OHT tank gauge
      const hGross = 150, hLoss = Math.max(14, (loss / gross) * hGross), hNet = hGross - hLoss;
      const hFlush = Math.max(16, (flush / net) * hNet), hDom = hNet - hFlush;
      const y0 = 100;
      const tankFill = clamp((ohtKL / Math.max(ohtKL, 1500)) * 124 + 28, 28, 152);

      const flow = `
        <rect x="44" y="${y0}" width="110" height="${hGross}" rx="8" fill="rgba(56,189,248,0.22)" stroke="#38bdf8" stroke-width="1.8"/>
        <text x="99" y="${y0 + hGross / 2 - 4}" text-anchor="middle" fill="var(--ink)" font-family="Space Grotesk" font-size="14" font-weight="700">${f2(gross)}</text>
        <text x="99" y="${y0 + hGross / 2 + 12}" text-anchor="middle" fill="#38bdf8" font-family="JetBrains Mono" font-size="9.5">WTP GROSS MLD</text>
        <!-- Loss branch -->
        <path class="uo-flow-anim" d="M 154 ${y0 + hLoss / 2} C 215 ${y0 + hLoss / 2}, 215 ${y0 - 20}, 280 ${y0 - 20}" fill="none" stroke="#f43f5e" stroke-width="${Math.max(4, hLoss * 0.55)}" opacity="0.6"/>
        <rect x="280" y="${y0 - 44}" width="150" height="44" rx="8" fill="rgba(244,63,94,0.16)" stroke="#f43f5e"/>
        <text x="355" y="${y0 - 24}" text-anchor="middle" fill="#f43f5e" font-family="JetBrains Mono" font-size="11" font-weight="700">UFW LOSS: ${f2(loss)} MLD</text>
        <text x="355" y="${y0 - 10}" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="9">${v.lossPct}% leakage</text>
        <!-- Domestic branch -->
        <path class="uo-flow-anim" d="M 154 ${y0 + hLoss + hDom / 2} L 280 ${y0 + hLoss + hDom / 2}" fill="none" stroke="#38bdf8" stroke-width="${Math.max(6, hDom * 0.72)}" opacity="0.72"/>
        <rect x="280" y="${y0 + hLoss}" width="150" height="${Math.max(38, hDom)}" rx="8" fill="rgba(56,189,248,0.18)" stroke="#38bdf8"/>
        <text x="355" y="${y0 + hLoss + Math.max(38, hDom) / 2 + 4}" text-anchor="middle" fill="var(--ink)" font-family="JetBrains Mono" font-size="10.5" font-weight="700">DOM ${f2(dom)} MLD</text>
        <!-- Flushing / Recycle branch -->
        <path class="uo-flow-anim" d="M 154 ${y0 + hGross - hFlush / 2} C 215 ${y0 + hGross - hFlush / 2}, 215 ${y0 + hGross + 36}, 280 ${y0 + hGross + 36}" fill="none" stroke="#22c55e" stroke-width="${Math.max(5, hFlush * 0.68)}" opacity="0.65"/>
        <rect x="280" y="${y0 + hGross + 12}" width="150" height="48" rx="8" fill="rgba(34,197,94,0.16)" stroke="#22c55e"/>
        <text x="355" y="${y0 + hGross + 32}" text-anchor="middle" fill="#22c55e" font-family="JetBrains Mono" font-size="10.5" font-weight="700">FLUSH ${f2(flush)} MLD</text>
        <text x="355" y="${y0 + hGross + 48}" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="9">STP covers ${f2(recycled)} MLD</text>
        <!-- OHT Tank -->
        <rect x="498" y="88" width="136" height="168" rx="14" fill="var(--bg-elev)" stroke="#38bdf8" stroke-width="2.2"/>
        <rect x="502" y="${252 - tankFill}" width="128" height="${tankFill}" rx="10" fill="url(#waterGrad-water)"/>
        <text x="566" y="168" text-anchor="middle" fill="#fff" font-family="Space Grotesk" font-size="18" font-weight="700">${F(ohtKL)} KL</text>
        <text x="566" y="186" text-anchor="middle" fill="rgba(255,255,255,0.85)" font-family="JetBrains Mono" font-size="9.5">10-HR OHT TANK</text>
        <text x="566" y="280" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">STP RETURN: ${f2(stp)} MLD</text>`;

      return {
        status: ok ? badgeHtml("ok", "CPHEEO 135 LPCD & ≤15% UFW Met") : badgeHtml("warn", v.lpcd < 135 ? "Below 135 LPCD urban norm" : `High UFW Loss (${v.lossPct}% > 15%)`),
        svg: svgWrap("water", `<text x="26" y="30" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">WATER BALANCE SANKEY · ${F(v.pop)} POP @ ${v.lpcd} LPCD</text>${flow}`),
        kpis: kpiRow([
          ["Gross WTP", `${f2(gross)} MLD`, "Incl. UFW loss", "#38bdf8"],
          ["Net Fresh", `${f2(netFresh)} MLD`, `−${f2(freshSaved)} recycled`, "#22c55e"],
          ["STP Return", `${f2(stp)} MLD`, "80% sewage rule", "#818cf8"],
          ["UFW Loss", `${f2(loss)} MLD`, `${v.lossPct}% target ≤15%`, v.lossPct <= 15 ? "#22c55e" : "#f43f5e"],
          ["OHT Storage", `${F(ohtKL)} KL`, "10-hr reserve", "#22d3ee"],
        ]),
        summary: `Water | Pop ${v.pop} | ${v.lpcd} LPCD | Gross ${f2(gross)} MLD | Fresh Saved via STP ${f2(freshSaved)} MLD | OHT ${ohtKL} KL`,
      };
    }

    if (tool === "waste") {
      const tpd = (v.pop * v.kgCap) / 1000;
      const wetPct = v.wetPct;
      const dryPct = Math.min(v.dryPct, 100 - wetPct);
      const inertPct = Math.max(0, 100 - wetPct - dryPct);
      const wet = tpd * wetPct / 100, dry = tpd * dryPct / 100, inert = tpd * inertPct / 100;
      const divert = wetPct + dryPct;
      const compost = wet * 0.25;
      const landfillYr = Math.round(inert * 365);
      const tippers = Math.max(1, Math.ceil(tpd / 3)); // 3T auto-tipper trips

      const barW = 540, x0 = 68;
      const ww = barW * wetPct / 100, dw = barW * dryPct / 100, iw = Math.max(6, barW - ww - dw);
      const arcR = 46, circ = Math.PI * arcR, dash = (divert / 100) * circ;

      const svg = `
        <text x="26" y="32" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">CIRCULAR SOLID WASTE MATERIAL FLOW · ${F(v.pop)} POP</text>
        <rect x="${x0}" y="76" width="${ww}" height="64" rx="8" fill="#22c55e"/>
        <rect x="${x0 + ww}" y="76" width="${dw}" height="64" rx="6" fill="#38bdf8"/>
        <rect x="${x0 + ww + dw}" y="76" width="${iw}" height="64" rx="8" fill="#64748b"/>
        ${ww > 65 ? `<text x="${x0 + ww / 2}" y="106" text-anchor="middle" fill="#04111f" font-family="Space Grotesk" font-size="14" font-weight="700">${wetPct}%</text><text x="${x0 + ww / 2}" y="124" text-anchor="middle" fill="#04111f" font-family="JetBrains Mono" font-size="9.5">WET ORGANIC</text>` : ""}
        ${dw > 65 ? `<text x="${x0 + ww + dw / 2}" y="106" text-anchor="middle" fill="#04111f" font-family="Space Grotesk" font-size="14" font-weight="700">${dryPct}%</text><text x="${x0 + ww + dw / 2}" y="124" text-anchor="middle" fill="#04111f" font-family="JetBrains Mono" font-size="9.5">DRY MRF</text>` : ""}
        ${iw > 44 ? `<text x="${x0 + ww + dw + iw / 2}" y="106" text-anchor="middle" fill="#fff" font-family="Space Grotesk" font-size="12" font-weight="700">${inertPct}%</text><text x="${x0 + ww + dw + iw / 2}" y="124" text-anchor="middle" fill="#e2e8f0" font-family="JetBrains Mono" font-size="9">INERT</text>` : ""}
        <!-- Destination boxes -->
        <rect x="68" y="180" width="168" height="90" rx="12" fill="rgba(34,197,94,0.14)" stroke="#22c55e"/>
        <text x="152" y="208" text-anchor="middle" fill="#22c55e" font-family="JetBrains Mono" font-size="10" font-weight="700">COMPOST / BIOGAS</text>
        <text x="152" y="234" text-anchor="middle" fill="var(--ink)" font-family="Space Grotesk" font-size="20" font-weight="700">${f2(wet)} TPD</text>
        <text x="152" y="254" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="9.5">→ ${f2(compost)} TPD compost</text>
        <rect x="256" y="180" width="168" height="90" rx="12" fill="rgba(56,189,248,0.14)" stroke="#38bdf8"/>
        <text x="340" y="208" text-anchor="middle" fill="#38bdf8" font-family="JetBrains Mono" font-size="10" font-weight="700">MRF RECYCLING</text>
        <text x="340" y="234" text-anchor="middle" fill="var(--ink)" font-family="Space Grotesk" font-size="20" font-weight="700">${f2(dry)} TPD</text>
        <text x="340" y="254" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="9.5">${tippers} × 3T trips/day</text>
        <rect x="444" y="180" width="168" height="90" rx="12" fill="rgba(148,163,184,0.14)" stroke="#94a3b8"/>
        <text x="528" y="208" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="10" font-weight="700">SANITARY LANDFILL</text>
        <text x="528" y="234" text-anchor="middle" fill="var(--ink)" font-family="Space Grotesk" font-size="20" font-weight="700">${f2(inert)} TPD</text>
        <text x="528" y="254" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="9.5">${F(landfillYr)} t / year</text>
        <!-- Diversion semi-arc -->
        <g transform="translate(340 356)">
          <path d="M -${arcR} 0 A ${arcR} ${arcR} 0 0 1 ${arcR} 0" fill="none" stroke="var(--line-hi)" stroke-width="11" stroke-linecap="round"/>
          <path d="M -${arcR} 0 A ${arcR} ${arcR} 0 0 1 ${arcR} 0" fill="none" stroke="#22c55e" stroke-width="11" stroke-linecap="round" stroke-dasharray="${dash.toFixed(1)} ${circ.toFixed(1)}"/>
          <text y="-10" text-anchor="middle" fill="var(--ink)" font-family="Space Grotesk" font-size="18" font-weight="700">${divert}%</text>
          <text y="12" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="9.5">LANDFILL DIVERSION</text>
        </g>`;

      return {
        status: divert >= 80 ? badgeHtml("ok", `Strong Diversion (${divert}% away from landfill)`) : badgeHtml("warn", `Increase Segregation (${divert}% diverted)`),
        svg: svgWrap("waste", svg),
        kpis: kpiRow([
          ["Total Waste", `${f2(tpd)} TPD`, `${v.kgCap} kg/cap/day`, "#f97316"],
          ["Wet Compost", `${f2(compost)} TPD`, `from ${f2(wet)} TPD wet`, "#22c55e"],
          ["Dry MRF", `${f2(dry)} TPD`, `${dryPct}% recyclable`, "#38bdf8"],
          ["Landfill Load", `${F(landfillYr)} t/yr`, `${inertPct}% inert`, inertPct <= 15 ? "#22c55e" : "#f43f5e"],
          ["Fleet Trips", `${tippers}/day`, "3T auto-tippers", "#818cf8"],
        ]),
        summary: `SWM | Pop ${v.pop} | ${f2(tpd)} TPD | Diverted ${divert}% | Compost ${f2(compost)} TPD | Landfill ${landfillYr} t/yr`,
      };
    }

    if (tool === "green") {
      const reqHa = (v.pop * v.sqmPerCap) / 10000;
      const gap = v.existingHa - reqHa;
      const actualSqm = (v.existingHa * 10000) / Math.max(1, v.pop);
      const ratio = v.existingHa / Math.max(0.1, reqHa);
      const litTrees = clamp(Math.round(ratio * 24), 1, 30);
      const treesEq = Math.round((Math.max(0, gap) * 10000) / 25);

      let grid = "";
      for (let i = 0; i < 30; i++) {
        const x = 68 + (i % 10) * 56, y = 92 + Math.floor(i / 10) * 58;
        const on = i < litTrees;
        grid += `<g opacity="${on ? 1 : 0.16}">
          <circle cx="${x}" cy="${y}" r="18" fill="${on ? "#22c55e" : "#64748b"}" opacity="0.28"/>
          <circle cx="${x}" cy="${y - 2}" r="11" fill="${on ? "#22c55e" : "#64748b"}"/>
          <rect x="${x - 2}" y="${y + 8}" width="4" height="10" rx="1" fill="${on ? "#166534" : "#475569"}"/>
        </g>`;
      }
      // URDPFI hierarchy stacked bar
      const tiers = [[0.15, "#22c55e", "Tot-Lot 15%"], [0.30, "#14b8a6", "Neighbourhood 30%"], [0.25, "#38bdf8", "Community 25%"], [0.30, "#818cf8", "District 30%"]];
      let tx = 58, tbar = "";
      for (const [sh, col, lb] of tiers) {
        const w = 564 * sh;
        tbar += `<rect x="${tx}" y="294" width="${w - 2}" height="28" rx="5" fill="${col}"/>
          <text x="${tx + w / 2}" y="312" text-anchor="middle" fill="#04111f" font-family="JetBrains Mono" font-size="9.5" font-weight="700">${lb}</text>`;
        tx += w;
      }

      return {
        status: actualSqm >= 10 ? badgeHtml("ok", `URDPFI Norm Met (${f1(actualSqm)} m²/person)`) : actualSqm >= 9 ? badgeHtml("warn", `Meets WHO 9 m²/p, below URDPFI 10`) : badgeHtml("bad", `Green Deficit (${f1(actualSqm)} m²/p < 9 WHO min)`),
        svg: svgWrap("green", `<text x="26" y="32" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">OPEN SPACE CANOPY MATRIX · ${f1(actualSqm)} m² / PERSON ACTUAL</text>${grid}<text x="58" y="282" fill="var(--muted)" font-family="JetBrains Mono" font-size="9.5">URDPFI RECOMMENDED PARK HIERARCHY SPLIT (${f2(reqHa)} ha target)</text>${tbar}`),
        kpis: kpiRow([
          ["Actual Norm", `${f1(actualSqm)} m²`, "per person", actualSqm >= 9 ? "#22c55e" : "#f43f5e"],
          ["Required", `${f2(reqHa)} ha`, `@ ${v.sqmPerCap} m²/p`, "#38bdf8"],
          ["Existing", `${f1(v.existingHa)} ha`, `${Math.round(ratio * 100)}% of norm`, "#14b8a6"],
          ["Balance", `${gap >= 0 ? "+" : ""}${f2(gap)} ha`, gap >= 0 ? "Surplus" : "Deficit", gap >= 0 ? "#22c55e" : "#f43f5e"],
        ]),
        summary: `Open Space | Pop ${v.pop} | Actual ${f1(actualSqm)} m2/p | Req ${f2(reqHa)} ha | Existing ${v.existingHa} ha | Balance ${gap >= 0 ? "+" : ""}${f2(gap)} ha`,
      };
    }

    if (tool === "row") {
      // Directly reverse-engineered from scraped NACTO Sidewalk Zones & Lane Width guides
      const tot = +(v.foot * 2 + v.cycle * 2 + v.green * 2 + v.park * 2 + v.lane + v.median).toFixed(1);
      const activePct = Math.round(((v.foot * 2 + v.cycle * 2) / Math.max(1, tot)) * 100);
      const laneEach = v.lane / (v.lane >= 11 ? 4 : 2); // estimate lanes
      const speedSafe = laneEach <= 3.1;
      const crossSec = (v.lane / 1.2).toFixed(1);

      const drawW = 544, ox = 68, sc = drawW / Math.max(1, tot);
      const segs = [
        [v.foot,   "#94a3b8", "WALK",  "sidewalk"],
        [v.green,  "#22c55e", "TREE",  "tree"],
        [v.cycle,  "#06b6d4", "BIKE",  "bike"],
        [v.park,   "#64748b", "PARK",  "park"],
        [v.lane/2, "#334155", "LANE",  "road"],
        [v.median, "#f97316", v.median >= 3 ? "BRT" : "MED", "median"],
        [v.lane/2, "#334155", "LANE",  "road"],
        [v.park,   "#64748b", "PARK",  "park"],
        [v.cycle,  "#06b6d4", "BIKE",  "bike"],
        [v.green,  "#22c55e", "TREE",  "tree"],
        [v.foot,   "#94a3b8", "WALK",  "sidewalk"],
      ];
      let x = ox, sSvg = "";
      for (const [w, col, lb, kind] of segs) {
        if (w <= 0) continue;
        const px = w * sc;
        const yTop = kind === "road" || kind === "park" ? 236 : 226;
        const h = kind === "road" || kind === "park" ? 30 : 40;
        sSvg += `<rect x="${x.toFixed(1)}" y="${yTop}" width="${px.toFixed(1)}" height="${h}" fill="${col}" stroke="#070b14" stroke-width="1"/>`;
        if (kind === "tree" && px >= 12) {
          const cx = x + px / 2;
          sSvg += `<rect x="${cx - 2.5}" y="168" width="5" height="58" fill="#78350f"/>
            <circle cx="${cx}" cy="156" r="${clamp(px * 0.72, 14, 28)}" fill="#22c55e" opacity="0.86"/>
            <circle cx="${cx - 6}" cy="148" r="${clamp(px * 0.42, 8, 16)}" fill="#4ade80" opacity="0.6"/>`;
        }
        if (kind === "bike" && px >= 18) {
          sSvg += `<circle cx="${x + px / 2}" cy="214" r="6" fill="none" stroke="#22d3ee" stroke-width="1.8"/>`;
        }
        if (kind === "road" && px >= 40) {
          sSvg += `<line x1="${x + px / 2}" y1="238" x2="${x + px / 2}" y2="262" stroke="#facc15" stroke-dasharray="4 4" stroke-width="1.5"/>`;
        }
        if (px >= 26) {
          sSvg += `<text x="${(x + px / 2).toFixed(1)}" y="${yTop + h / 2 + 4}" text-anchor="middle" fill="#fff" font-family="JetBrains Mono" font-size="8.5" font-weight="700">${lb}</text>`;
          sSvg += `<text x="${(x + px / 2).toFixed(1)}" y="294" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="9">${f1(w)}</text>`;
        }
        x += px;
      }
      // Flanking architectural building elevations
      const bldgs = `<rect x="14" y="68" width="54" height="198" fill="rgba(99,102,241,0.18)" stroke="var(--line-hi)"/>
        <rect x="612" y="88" width="54" height="178" fill="rgba(56,189,248,0.18)" stroke="var(--line-hi)"/>
        <text x="41" y="170" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="8.5" transform="rotate(-90 41 170)">FRONTAGE</text>
        <text x="639" y="178" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="8.5" transform="rotate(90 639 178)">FRONTAGE</text>`;

      return {
        status: speedSafe ? badgeHtml("ok", `NACTO Traffic-Calmed (${f1(laneEach)} m lane)`) : badgeHtml("warn", `Wide Lane (${f1(laneEach)} m > 3.1 m raises speed)`),
        svg: svgWrap("row", `<rect x="68" y="42" width="544" height="224" fill="url(#skyGrad-row)"/>
          <text x="340" y="34" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">NACTO COMPLETE STREET SECTION · ACTIVE MOBILITY ${activePct}%</text>
          ${bldgs}${sSvg}
          ${dimLine(ox, 330, ox + drawW, 330, `TOTAL RIGHT-OF-WAY = ${f1(tot)} m`, "row", 18)}`),
        kpis: kpiRow([
          ["Total ROW", `${f1(tot)} m`, "Building-to-bldg", "#38bdf8"],
          ["Active %", `${activePct}%`, "Walk + Cycle", activePct >= 30 ? "#22c55e" : "#f97316"],
          ["Lane Width", `${f1(laneEach)} m`, "NACTO opt ≤3.1m", speedSafe ? "#22c55e" : "#f43f5e"],
          ["Crossing", `${crossSec} s`, "@ 1.2 m/s walk", "#eab308"],
        ]),
        summary: `Street ROW | Total ${f1(tot)}m | Active ${activePct}% | Est. Lane ${f1(laneEach)}m | Crossing ${crossSec}s`,
      };
    }

    if (tool === "pop") {
      const r = v.rate / 100;
      const gPop = Math.round(v.p0 * Math.pow(1 + r, v.years));
      const ePop = Math.round(v.p0 * Math.exp(r * v.years));
      const aPop = Math.round(v.p0 * (1 + r * v.years));
      const mx = Math.max(gPop, ePop, aPop, 1) * 1.08;
      const dbl = r > 0 ? f1(70 / v.rate) : "∞";
      const newHH = Math.round((gPop - v.p0) / 4.5);

      const x0 = 72, x1 = 626, y0 = 312, y1 = 64, chW = x1 - x0, chH = y0 - y1;
      const toPt = (t, pop) => `${(x0 + (t / v.years) * chW).toFixed(1)},${(y0 - (pop / mx) * chH).toFixed(1)}`;
      const steps = 16;
      const ptsG = [], ptsE = [], ptsA = [];
      for (let i = 0; i <= steps; i++) {
        const t = (v.years * i) / steps;
        ptsG.push(toPt(t, v.p0 * Math.pow(1 + r, t)));
        ptsE.push(toPt(t, v.p0 * Math.exp(r * t)));
        ptsA.push(toPt(t, v.p0 * (1 + r * t)));
      }
      const fan = `${ptsE.join(" ")} ${[...ptsA].reverse().join(" ")}`;
      const grid = [0, 0.25, 0.5, 0.75, 1].map((f) => {
        const y = y0 - f * chH;
        const val = mx * f;
        const lbl = val >= 1e6 ? `${(val / 1e6).toFixed(1)}M` : `${Math.round(val / 1000)}K`;
        return `<line x1="${x0}" y1="${y}" x2="${x1}" y2="${y}" stroke="var(--line)" stroke-dasharray="3 4"/><text x="${x0 - 10}" y="${y + 4}" text-anchor="end" fill="var(--muted)" font-family="JetBrains Mono" font-size="9.5">${lbl}</text>`;
      }).join("");
      const xTicks = [0, 0.25, 0.5, 0.75, 1].map((f) => `<text x="${x0 + f * chW}" y="${y0 + 20}" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="9.5">+${Math.round(v.years * f)} yr</text>`).join("");

      return {
        status: badgeHtml(v.rate > 3.5 ? "warn" : "ok", `Doubling Time ≈ ${dbl} yrs (Rule of 70)`),
        svg: svgWrap("pop", `<text x="26" y="30" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">DEMOGRAPHIC PROJECTION FAN · BASE ${F(v.p0)} @ ${v.rate}%/YR</text>${grid}${xTicks}
          <polygon points="${fan}" fill="rgba(236,72,153,0.14)"/>
          <polyline points="${ptsA.join(" ")}" fill="none" stroke="#38bdf8" stroke-width="2.2" stroke-dasharray="6 4"/>
          <polyline points="${ptsG.join(" ")}" fill="none" stroke="#a855f7" stroke-width="3"/>
          <polyline points="${ptsE.join(" ")}" fill="none" stroke="#ec4899" stroke-width="2.4"/>
          <circle cx="${x1}" cy="${toPt(v.years, gPop).split(",")[1]}" r="5" fill="#a855f7"/>
          <text x="${x1 - 6}" y="358" text-anchor="end" fill="#ec4899" font-family="JetBrains Mono" font-size="10">● Exp: ${F(ePop)}</text>
          <text x="360" y="358" text-anchor="middle" fill="#a855f7" font-family="JetBrains Mono" font-size="10">● Geo: ${F(gPop)}</text>
          <text x="72" y="358" fill="#38bdf8" font-family="JetBrains Mono" font-size="10">-- Arith: ${F(aPop)}</text>`),
        kpis: kpiRow([
          ["Geometric", F(gPop), `+${Math.round((gPop / v.p0 - 1) * 100)}%`, "#a855f7"],
          ["Exponential", F(ePop), "Continuous", "#ec4899"],
          ["Arithmetic", F(aPop), "Linear", "#38bdf8"],
          ["New Homes", F(newHH), "HH size 4.5", "#22c55e"],
          ["Doubling", `${dbl} yr`, "Rule of 70", "#eab308"],
        ]),
        summary: `Population | Base ${v.p0} | ${v.rate}%/yr | ${v.years} yr | Geo ${gPop} | Exp ${ePop} | Arith ${aPop}`,
      };
    }

    if (tool === "tod") {
      const ha = Math.PI * (v.radius / 100) ** 2;
      const res = Math.round(ha * v.density * (v.far / 2.5));
      const dailyTrips = Math.round(res * (v.share / 100) * 1.45);
      const phpdt = Math.round(dailyTrips * 0.12);
      const co2t = Math.round((dailyTrips * 6.5 * 0.12 * 300) / 1000); // ~tCO2/yr shifted from car

      const cx = 340, cy = 196;
      const rOuter = clamp(56 + ((v.radius - 300) / 900) * 106, 56, 162);
      const rMid = rOuter * 0.62, rCore = rOuter * 0.30;
      // radial street spokes
      let spokes = "";
      for (let i = 0; i < 12; i++) {
        const a = (i * 30 * Math.PI) / 180;
        spokes += `<line x1="${cx}" y1="${cy}" x2="${(cx + Math.cos(a) * rOuter).toFixed(1)}" y2="${(cy + Math.sin(a) * rOuter).toFixed(1)}" stroke="var(--line-hi)" stroke-width="0.9"/>`;
      }

      return {
        status: v.share >= 40 && v.density >= 200 ? badgeHtml("ok", "High-Performance ITDP TOD Node") : badgeHtml("warn", "Increase density or transit share"),
        svg: svgWrap("tod", `<text x="26" y="30" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">ITDP TOD CATCHMENT RINGS · ${v.radius} m (${Math.round(ha)} ha)</text>
          <circle cx="${cx}" cy="${cy}" r="${rOuter}" fill="rgba(236,72,153,0.08)" stroke="#ec4899" stroke-width="1.6" stroke-dasharray="6 5"/>
          <circle cx="${cx}" cy="${cy}" r="${rMid}" fill="rgba(168,85,247,0.14)" stroke="#a855f7" stroke-width="1.8"/>
          <circle cx="${cx}" cy="${cy}" r="${rCore}" fill="rgba(56,189,248,0.22)" stroke="#38bdf8" stroke-width="2"/>
          ${spokes}
          <circle class="uo-pulse-ring" cx="${cx}" cy="${cy}" r="18" fill="none" stroke="#ec4899" stroke-width="2"/>
          <circle cx="${cx}" cy="${cy}" r="18" fill="#ec4899" stroke="#fff" stroke-width="2"/>
          <text x="${cx}" y="${cy + 4}" text-anchor="middle" fill="#fff" font-family="JetBrains Mono" font-size="9.5" font-weight="700">HUB</text>
          <text x="${cx}" y="${cy - rCore - 6}" text-anchor="middle" fill="#38bdf8" font-family="JetBrains Mono" font-size="9.5" font-weight="700" paint-order="stroke" stroke="var(--bg-elev)" stroke-width="5" stroke-linejoin="round">CORE · FAR ${f1(v.far * 1.2)}×</text>
          <text x="${cx}" y="${cy - rMid - 6}" text-anchor="middle" fill="#c084fc" font-family="JetBrains Mono" font-size="9.5" font-weight="700" paint-order="stroke" stroke="var(--bg-elev)" stroke-width="5" stroke-linejoin="round">5–8 MIN · ${Math.round(v.radius * 0.62)}m</text>
          <text x="${cx}" y="${cy - rOuter - 8}" text-anchor="middle" fill="#f472b6" font-family="JetBrains Mono" font-size="10" font-weight="700" paint-order="stroke" stroke="var(--bg-elev)" stroke-width="5" stroke-linejoin="round">OUTER ${v.radius} m</text>`),
        kpis: kpiRow([
          ["Area", `${Math.round(ha)} ha`, `${v.radius}m radius`, "#ec4899"],
          ["Residents", F(res), `${v.density} p/ha base`, "#a855f7"],
          ["Daily Trips", F(dailyTrips), `${v.share}% transit`, "#38bdf8"],
          ["Peak PHPDT", F(phpdt), "~12% peak hr", "#22d3ee"],
          ["CO₂ Avoided", `${F(co2t)} t/yr`, "vs car mode", "#22c55e"],
        ]),
        summary: `TOD | R=${v.radius}m (${Math.round(ha)} ha) | ${res} residents | ${dailyTrips} daily transit trips | PHPDT ${phpdt}`,
      };
    }

    if (tool === "city15") {
      const keys = ["transit", "school", "park", "clinic", "market", "jobs"];
      const lbls = ["Transit", "School", "Park", "Health", "Market", "Jobs"];
      const mins = keys.map((k) => v[k]);
      const met = mins.filter((m) => m <= 15).length;
      const avg = mins.reduce((a, b) => a + b, 0) / mins.length;
      const idx = Math.round(mins.map((m) => clamp(100 - (m - 3) * 3.7, 5, 100)).reduce((a, b) => a + b, 0) / mins.length);
      const worstI = mins.indexOf(Math.max(...mins));

      const cx = 340, cy = 200, maxR = 132;
      const pt = (r, i) => { const a = (-90 + i * 60) * Math.PI / 180; return [cx + Math.cos(a) * r, cy + Math.sin(a) * r]; };
      const poly = (rs) => rs.map((r, i) => pt(r, i).map((n) => n.toFixed(1)).join(",")).join(" ");
      const rings = [5, 10, 15, 20, 25].map((m) => {
        const rr = (m / 30) * maxR;
        return `<polygon points="${poly([rr, rr, rr, rr, rr, rr])}" fill="none" stroke="${m === 15 ? "#22c55e" : "var(--line)"}" stroke-width="${m === 15 ? 1.8 : 1}" stroke-dasharray="${m === 15 ? "6 4" : ""}"/>
          ${m % 5 === 0 ? `<text x="${cx + 6}" y="${(cy - rr + 3).toFixed(1)}" fill="${m === 15 ? "#22c55e" : "var(--muted)"}" font-family="JetBrains Mono" font-size="8.5" font-weight="600">${m}m</text>` : ""}`;
      }).join("");
      const dataRs = mins.map((m) => (clamp(m, 3, 30) / 30) * maxR);
      const axes = lbls.map((l, i) => {
        const [ex, ey] = pt(maxR, i), [lx, ly] = pt(maxR + 28, i), [vx, vy] = pt(dataRs[i], i);
        const col = mins[i] <= 15 ? "#22d3ee" : "#f43f5e";
        return `<line x1="${cx}" y1="${cy}" x2="${ex.toFixed(1)}" y2="${ey.toFixed(1)}" stroke="var(--line)"/>
          <circle cx="${vx.toFixed(1)}" cy="${vy.toFixed(1)}" r="5" fill="${col}" stroke="#fff" stroke-width="1.2"/>
          <text x="${lx.toFixed(1)}" y="${(ly + 3).toFixed(1)}" text-anchor="middle" fill="var(--ink)" font-family="Space Grotesk" font-size="11.5" font-weight="700">${l} (${mins[i]}m)</text>`;
      }).join("");

      return {
        status: met === 6 ? badgeHtml("ok", "Full 15-Minute City Achieved (6/6)") : badgeHtml("warn", `${met}/6 within 15 min · Fix ${lbls[worstI]} (${mins[worstI]}m)`),
        svg: svgWrap("city15", `<text x="26" y="30" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">CHRONO-URBANISM RADAR · GREEN DASH = 15-MIN TARGET</text>${rings}<polygon points="${poly(dataRs)}" fill="rgba(34,211,238,0.22)" stroke="#22d3ee" stroke-width="2.4"/>${axes}`),
        kpis: kpiRow([
          ["Chrono Index", `${idx}/100`, "Proximity score", idx >= 70 ? "#22c55e" : "#f97316"],
          ["≤15 Min Met", `${met} / 6`, "Daily amenities", met === 6 ? "#22c55e" : "#eab308"],
          ["Avg Walk", `${f1(avg)} min`, "All 6 modes", "#22d3ee"],
          ["Weakest Link", lbls[worstI], `${mins[worstI]} min`, mins[worstI] > 15 ? "#f43f5e" : "#22c55e"],
        ]),
        summary: `15-Min City | Index ${idx}/100 | ${met}/6 <= 15 min | Avg ${f1(avg)} min | Weakest: ${lbls[worstI]} (${mins[worstI]}m)`,
      };
    }

    if (tool === "climate") {
      const dtCan = v.canopy * 0.045, dtRoof = v.coolRoof * 0.018;
      const dt = +(dtCan + dtRoof).toFixed(2);
      const co = Math.round(v.modeShift * 1.15 + v.solar * 0.85);
      const basePts = "60,260 160,242 260,152 340,108 420,158 520,240 620,260";
      const coolPeak = clamp(108 + dt * 26, 112, 232);
      const coolPts = `60,260 160,250 260,${coolPeak + 24} 340,${coolPeak} 420,${coolPeak + 28} 520,248 620,260`;

      return {
        status: dt >= 2.0 ? badgeHtml("ok", `Strong UHI Cooling (−${f1(dt)} °C peak)`) : badgeHtml("warn", `Moderate Cooling (−${f1(dt)} °C) · Add canopy/cool roof`),
        svg: svgWrap("climate", `<text x="26" y="30" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">URBAN HEAT ISLAND DOME · BASELINE VS RETROFIT</text>
          <polygon points="${basePts} 620,268 60,268" fill="url(#heatGrad-climate)" stroke="#f97316" stroke-width="2.4"/>
          <polygon points="${coolPts} 620,268 60,268" fill="url(#coolGrad-climate)" stroke="#22c55e" stroke-width="2.4"/>
          <line x1="60" y1="268" x2="620" y2="268" stroke="var(--line-hi)" stroke-width="1.5"/>
          <text x="340" y="96" text-anchor="middle" fill="#f97316" font-family="JetBrains Mono" font-size="10.5" font-weight="700" paint-order="stroke" stroke="var(--bg-elev)" stroke-width="4">BASELINE HEAT DOME</text>
          <text x="340" y="${Math.min(254, coolPeak + 34)}" text-anchor="middle" fill="#22c55e" font-family="JetBrains Mono" font-size="10.5" font-weight="700" paint-order="stroke" stroke="var(--bg-elev)" stroke-width="4">−${f1(dt)} °C COOLED</text>
          <!-- Stacked decarbonization bar -->
          <text x="68" y="308" fill="var(--muted)" font-family="JetBrains Mono" font-size="9.5">DECARBONIZATION INDEX (${co} / 145 pts)</text>
          <rect x="68" y="318" width="544" height="26" rx="8" fill="var(--bg-elev)"/>
          <rect x="68" y="318" width="${Math.min(544, (v.modeShift * 1.15 / 145) * 544)}" height="26" rx="8" fill="#38bdf8"/>
          <rect x="${68 + Math.min(544, (v.modeShift * 1.15 / 145) * 544)}" y="318" width="${Math.min(544, (v.solar * 0.85 / 145) * 544)}" height="26" rx="6" fill="#eab308"/>
          <text x="68" y="362" fill="#38bdf8" font-family="JetBrains Mono" font-size="9.5">■ Mode Shift (+${Math.round(v.modeShift * 1.15)} pts)</text>
          <text x="235" y="362" fill="#eab308" font-family="JetBrains Mono" font-size="9.5">■ Rooftop Solar (+${Math.round(v.solar * 0.85)} pts)</text>`),
        kpis: kpiRow([
          ["Peak Cooling", `−${f1(dt)} °C`, "Canopy + albedo", "#22c55e"],
          ["Canopy ΔT", `−${f1(dtCan)} °C`, `${v.canopy}% cover`, "#14b8a6"],
          ["Cool Roof ΔT", `−${f1(dtRoof)} °C`, `${v.coolRoof}% roof`, "#38bdf8"],
          ["Decarb Score", `${co} pts`, "Mode + Solar", "#eab308"],
        ]),
        summary: `Climate | Canopy ${v.canopy}% | Cool Roof ${v.coolRoof}% | UHI Cooling -${f1(dt)} C | Decarb ${co} pts`,
      };
    }

    if (tool === "shadow") {
      const altDeg = clamp(90 - Math.abs(v.lat - v.season), 8, 88);
      const altRad = (altDeg * Math.PI) / 180;
      const shadowL = v.height / Math.tan(altRad);
      const clears = shadowL <= v.gap;
      const sc = Math.min(2.6, 360 / Math.max(v.gap + shadowL, 40));
      const gY = 290, bx = 115, bw = 62, bh = Math.min(185, v.height * sc * 1.4);
      const sPx = Math.min(410, shadowL * sc * 1.4);
      const gapPx = Math.min(390, v.gap * sc * 1.4);
      const sunX = bx - 30, sunY = Math.max(46, gY - bh - 55);
      const seasonLbl = v.season <= -15 ? "Winter Solstice" : v.season >= 15 ? "Summer Solstice" : "Equinox";

      return {
        status: clears ? badgeHtml("ok", `Daylight Cleared (${f1(shadowL)} m ≤ ${v.gap} m gap)`) : badgeHtml("warn", `Overshadows Neighbor (+${f1(shadowL - v.gap)} m)`),
        svg: svgWrap("shadow", `<text x="26" y="30" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">SOLAR ALTITUDE SECTION · ${v.lat}° LAT · ${seasonLbl.toUpperCase()} (${f1(altDeg)}°)</text>
          <line x1="36" y1="${gY}" x2="644" y2="${gY}" stroke="var(--line-hi)" stroke-width="2"/>
          <circle cx="${sunX}" cy="${sunY}" r="16" fill="#eab308" opacity="0.9"/><circle cx="${sunX}" cy="${sunY}" r="24" fill="#eab308" opacity="0.22"/>
          <line x1="${sunX + 12}" y1="${sunY + 12}" x2="${bx + bw + sPx}" y2="${gY}" stroke="#eab308" stroke-width="1.5" stroke-dasharray="6 4"/>
          <rect x="${bx}" y="${gY - bh}" width="${bw}" height="${bh}" rx="3" fill="rgba(99,102,241,0.34)" stroke="#818cf8" stroke-width="2"/>
          <polygon points="${bx + bw},${gY - bh} ${bx + bw + sPx},${gY} ${bx + bw},${gY}" fill="rgba(15,23,42,0.52)" stroke="${clears ? "#22c55e" : "#f43f5e"}" stroke-width="1.2"/>
          <rect x="${bx + bw + gapPx}" y="${gY - Math.min(120, bh * 0.72)}" width="46" height="${Math.min(120, bh * 0.72)}" rx="3" fill="rgba(56,189,248,0.18)" stroke="#38bdf8" stroke-dasharray="4 3"/>
          <text x="${bx + bw / 2}" y="${gY - bh / 2}" text-anchor="middle" fill="var(--ink)" font-family="JetBrains Mono" font-size="10">${v.height}m</text>
          ${dimLine(bx + bw, gY + 24, bx + bw + sPx, gY + 24, `SHADOW = ${f1(shadowL)} m`, "shadow", 17)}
          ${dimLine(bx + bw, gY + 56, bx + bw + gapPx, gY + 56, `SPACING = ${v.gap} m`, "shadow", 16)}`),
        kpis: kpiRow([
          ["Solar Alt.", `${f1(altDeg)}°`, seasonLbl, "#eab308"],
          ["Shadow Len.", `${f1(shadowL)} m`, `H / tan(${f1(altDeg)}°)`, clears ? "#22c55e" : "#f43f5e"],
          ["Block Gap", `${v.gap} m`, clears ? "Cleared" : "Shaded", "#38bdf8"],
          ["H / Gap Ratio", f2(v.height / Math.max(1, v.gap)), "Ideal ≤ 1.5", v.height / v.gap <= 1.5 ? "#22c55e" : "#f97316"],
        ]),
        summary: `Solar Shadow | H=${v.height}m | Lat=${v.lat} | Alt=${f1(altDeg)} deg | Shadow=${f1(shadowL)}m vs Gap=${v.gap}m`,
      };
    }

    if (tool === "corridor") {
      // Directly reverse-engineered from scraped NACTO 'Designing to Move People'
      const lanes = v.widthM / 3.0;
      const carCap = Math.round(700 * v.carOcc * lanes);
      const busFreq = Math.min(80, Math.round(60 / v.busHeadway));
      const busCapHr = Math.round(busFreq * v.busCap * Math.max(1, Math.floor(lanes / 2)));
      const bikeCap = Math.round(2500 * Math.min(v.widthM, 9) * 0.65);
      const walkCap = Math.round(3600 * (v.widthM / 3.0) * 0.65);
      const lrtCap = Math.round(20 * v.lrtCars * 125 * Math.max(1, Math.min(2, Math.floor(lanes / 2))));
      const metroCap = Math.round(25000 * Math.max(1, Math.min(2, Math.floor(lanes / 3))));
      const rows = [
        ["Private Cars", carCap, "#f43f5e", `${v.carOcc} pax/car`],
        ["Dedicated Bus", busCapHr, "#f97316", `${busFreq} bus/hr`],
        ["Cycle Track", bikeCap, "#22c55e", "2,500/m/hr ref"],
        ["Sidewalk", walkCap, "#14b8a6", "60 ped/m/min"],
        ["Light Rail (LRT)", lrtCap, "#38bdf8", `${v.lrtCars}-car train`],
        ["Transitway / Metro", metroCap, "#a855f7", "25k/lane cap"],
      ];
      const mx = Math.max(...rows.map((r) => r[1]), 1);
      const bars = rows.map(([lb, val, col, sub], i) => {
        const y = 72 + i * 48;
        const w = Math.max(12, Math.round((val / mx) * 395));
        return `<text x="150" y="${y + 18}" text-anchor="end" fill="var(--ink)" font-family="Space Grotesk" font-size="12" font-weight="700">${lb}</text>
          <text x="150" y="${y + 32}" text-anchor="end" fill="var(--muted)" font-family="JetBrains Mono" font-size="8.8">${sub}</text>
          <rect x="164" y="${y + 5}" width="395" height="26" rx="7" fill="var(--bg-elev)"/>
          <rect x="164" y="${y + 5}" width="${w}" height="26" rx="7" fill="${col}"/>
          <text x="${Math.min(640, 174 + w)}" y="${y + 22}" fill="var(--ink)" font-family="JetBrains Mono" font-size="10.5" font-weight="700">${F(val)}</text>`;
      }).join("");
      const mult = (busCapHr / Math.max(1, carCap)).toFixed(1);

      return {
        status: badgeHtml("ok", `Bus moves ${mult}× more people than private cars`),
        svg: svgWrap("corridor", `<text x="26" y="30" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">NACTO CORRIDOR THROUGHPUT · ${v.widthM} m WIDTH (${f1(lanes)} × 3.0 m LANES)</text>${bars}`),
        kpis: kpiRow([
          ["Car Lanes", F(carCap), "pax / hr", "#f43f5e"],
          ["Bus Lane", F(busCapHr), `${busFreq} bus/hr`, "#f97316"],
          ["Cycleway", F(bikeCap), "bikes / hr", "#22c55e"],
          ["LRT", F(lrtCap), "pax / hr", "#38bdf8"],
          ["Transitway", F(metroCap), "peak PHPDT", "#a855f7"],
        ]),
        summary: `NACTO Corridor | ${v.widthM}m | Cars ${carCap}/hr | Bus ${busCapHr}/hr (${mult}x) | LRT ${lrtCap}/hr | Transitway ${metroCap}/hr`,
      };
    }

    if (tool === "landuse") {
      // Standard URDPFI 2014 Land-Use Color Coding:
      // Residential = Yellow, Mixed Use = Orange, Open Space/Rec = Green,
      // PSP/Institutional = Red, Commercial = Dark Blue, Industrial = Violet, Circulation = Grey
      const mixPct = v.mixPct ?? 8;
      const rem = Math.max(0, 100 - v.resPct - mixPct - v.greenPct - v.roadPct);
      const psp = Math.round(rem * 0.44), comm = Math.round(rem * 0.28), ind = Math.max(0, rem - psp - comm);
      const slices = [
        ["Residential",        v.resPct,   "#FACC15"], // Yellow
        ["Mixed Use",          mixPct,     "#F97316"], // Orange
        ["Open Space / Rec.",  v.greenPct, "#22C55E"], // Green
        ["PSP / Institutional",psp,        "#DC2626"], // Red
        ["Commercial",         comm,       "#1E3A8A"], // Dark Blue
        ["Industrial",         ind,        "#7E22CE"], // Violet
        ["Circulation",        v.roadPct,  "#94A3B8"], // Grey
      ].filter((s) => s[1] > 0);
      const resHa = (v.areaHa * (v.resPct + mixPct * 0.5)) / 100;
      const totPop = Math.round(resHa * v.netDens);
      const grossDens = Math.round(totPop / Math.max(1, v.areaHa));

      const cx = 200, cy = 200, r = 92, circ = 2 * Math.PI * r;
      let acc = 0, segs = "";
      for (const [, pct, col] of slices) {
        const dash = (pct / 100) * circ;
        segs += `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${col}" stroke-width="34" stroke-dasharray="${dash.toFixed(1)} ${circ.toFixed(1)}" stroke-dashoffset="${(-acc).toFixed(1)}" transform="rotate(-90 ${cx} ${cy})"/>`;
        acc += dash;
      }
      // crisp outline around dark-blue/segments for visibility in both dark & light themes
      segs += `<circle cx="${cx}" cy="${cy}" r="${r + 17}" fill="none" stroke="var(--line-hi)" stroke-width="0.9"/>`;
      const legend = slices.map(([lb, pct, col], i) => {
        const y = 74 + i * 38;
        return `<rect x="358" y="${y}" width="16" height="16" rx="3" fill="${col}" stroke="rgba(255,255,255,0.28)" stroke-width="0.8"/>
          <text x="384" y="${y + 13}" fill="var(--ink)" font-family="Space Grotesk" font-size="13" font-weight="600">${lb}</text>
          <text x="642" y="${y + 13}" text-anchor="end" fill="var(--muted)" font-family="JetBrains Mono" font-size="11.5">${pct}% · ${f1(v.areaHa * pct / 100)} ha</text>`;
      }).join("");

      return {
        status: v.greenPct >= 15 ? badgeHtml("ok", `URDPFI Green Share Met (${v.greenPct}% ≥ 15%)`) : badgeHtml("warn", `Low Open Space (${v.greenPct}% < 15% URDPFI)`),
        svg: svgWrap("landuse", `<text x="26" y="30" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">URDPFI 2014 STATUTORY PALETTE · ${v.areaHa} ha DEVELOPABLE AREA</text>
          ${segs}
          <text x="${cx}" y="${cy - 4}" text-anchor="middle" fill="var(--ink)" font-family="Space Grotesk" font-size="22" font-weight="700">${F(totPop)}</text>
          <text x="${cx}" y="${cy + 16}" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="9.5">CAPACITY POP</text>
          ${legend}`),
        kpis: kpiRow([
          ["Residential", `${v.resPct}%`, `${f1(v.areaHa * v.resPct / 100)} ha · Yellow`, "#CA8A04"],
          ["Mixed Use", `${mixPct}%`, `${f1(v.areaHa * mixPct / 100)} ha · Orange`, "#F97316"],
          ["Open Space", `${v.greenPct}%`, `${f1(v.areaHa * v.greenPct / 100)} ha · Green`, "#16A34A"],
          ["PSP / Inst.", `${psp}%`, `${f1(v.areaHa * psp / 100)} ha · Red`, "#DC2626"],
          ["Commercial", `${comm}%`, `${f1(v.areaHa * comm / 100)} ha · Dark Blue`, "#1E3A8A"],
        ]),
        summary: `Land-Use | ${v.areaHa} ha | Res ${v.resPct}% | Mix ${mixPct}% | Green ${v.greenPct}% | PSP ${psp}% | Comm ${comm}% | Ind ${ind}% | Roads ${v.roadPct}% | Pop ${totPop}`,
      };
    }

    if (tool === "rwh") {
      const annualL = Math.round(v.roofSqm * (v.rainMm / 1000) * v.coeff * 0.85 * 1000);
      const kl = annualL / 1000;
      const demandYrL = v.pop * 135 * 365;
      const covPct = Math.min(100, Math.round((annualL / Math.max(1, demandYrL)) * 100));
      const daysCovered = Math.round(annualL / Math.max(1, v.pop * 135));
      const pitM3 = Math.max(2, Math.round((v.roofSqm * 0.025 * v.coeff))); // 25mm design storm
      const fillH = clamp((covPct / 100) * 145, 18, 145);

      return {
        status: covPct >= 20 ? badgeHtml("ok", `Covers ~${daysCovered} days/yr of 135 LPCD demand`) : badgeHtml("warn", `Low Yield (${daysCovered} days) — expand roof/storage`),
        svg: svgWrap("rwh", `<text x="26" y="30" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">CGWB RAINWATER HARVESTING · ${F(v.roofSqm)} m² ROOF · C=${v.coeff}</text>
          <!-- Roof catchment -->
          <polygon points="62,135 190,72 318,135" fill="rgba(56,189,248,0.22)" stroke="#38bdf8" stroke-width="2.2"/>
          <text x="190" y="122" text-anchor="middle" fill="var(--ink)" font-family="JetBrains Mono" font-size="10.5" font-weight="700">${F(v.roofSqm)} m² ROOF</text>
          <!-- Rain drops -->
          <path d="M120,54 L112,72 M170,46 L162,64 M220,46 L212,64 M270,54 L262,72" stroke="#38bdf8" stroke-width="2" stroke-linecap="round"/>
          <!-- Downpipe to recharge pit -->
          <path class="uo-flow-anim" d="M 318 135 L 395 135 L 395 186" fill="none" stroke="#22d3ee" stroke-width="4"/>
          <rect x="330" y="186" width="130" height="106" rx="10" fill="rgba(34,197,94,0.14)" stroke="#22c55e" stroke-width="2"/>
          <text x="395" y="232" text-anchor="middle" fill="#22c55e" font-family="Space Grotesk" font-size="18" font-weight="700">${pitM3} m³</text>
          <text x="395" y="252" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="9.5">RECHARGE PIT</text>
          <text x="395" y="268" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="8.8">25 mm storm</text>
          <!-- Annual Yield Tank -->
          <rect x="506" y="118" width="122" height="174" rx="14" fill="var(--bg-elev)" stroke="#38bdf8" stroke-width="2.2"/>
          <rect x="510" y="${288 - fillH}" width="114" height="${fillH}" rx="10" fill="url(#waterGrad-rwh)"/>
          <text x="567" y="200" text-anchor="middle" fill="#fff" font-family="Space Grotesk" font-size="18" font-weight="700">${f1(kl)} KL</text>
          <text x="567" y="218" text-anchor="middle" fill="rgba(255,255,255,0.85)" font-family="JetBrains Mono" font-size="9.5">ANNUAL YIELD</text>
          <text x="567" y="318" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">${covPct}% OF 135 LPCD YR</text>`),
        kpis: kpiRow([
          ["Annual Yield", `${f1(kl)} KL`, `${v.rainMm} mm/yr`, "#38bdf8"],
          ["Days Covered", `${daysCovered} d`, `for ${v.pop} users`, "#22c55e"],
          ["Recharge Pit", `${pitM3} m³`, "25 mm peak", "#14b8a6"],
          ["Demand Offset", `${covPct}%`, "vs 135 LPCD", "#818cf8"],
        ]),
        summary: `RWH | Roof ${v.roofSqm} m2 | ${v.rainMm} mm/yr | C=${v.coeff} | Yield ${f1(kl)} KL/yr (${daysCovered} days for ${v.pop} users) | Pit ${pitM3} m3`,
      };
    }

    // storm — Rational Method Hydrograph Q = CIA / 360
    const cb = (v.impervious / 100) * 0.90 + (1 - v.impervious / 100) * 0.20;
    const cm = Math.max(0.16, cb * (1 - (v.mitigation / 100) * 0.65));
    const qb = (cb * v.rainMmHr * v.areaHa) / 360;
    const qm = (cm * v.rainMmHr * v.areaHa) / 360;
    const dropPct = Math.round((1 - qm / Math.max(0.01, qb)) * 100);
    const volHr = Math.round(qb * 3600);
    const volRet = Math.round((qb - qm) * 3600 * 0.45);
    const basinSqm = Math.round(volRet / 1.2); // 1.2 m depth

    const x0 = 66, x1 = 626, y0 = 282, maxH = 195;
    const bPeakY = y0 - maxH;
    const mPeakY = y0 - Math.max(24, (qm / Math.max(0.01, qb)) * maxH);
    const bCurve = `M ${x0} ${y0} C ${x0 + 70} ${y0}, ${x0 + 95} ${bPeakY}, ${x0 + 175} ${bPeakY} C ${x0 + 255} ${bPeakY}, ${x0 + 300} ${y0 - 20}, ${x1} ${y0}`;
    const mCurve = `M ${x0} ${y0} C ${x0 + 110} ${y0}, ${x0 + 185} ${mPeakY}, ${x0 + 265} ${mPeakY} C ${x0 + 365} ${mPeakY}, ${x0 + 445} ${y0 - 14}, ${x1} ${y0}`;

    return {
      status: dropPct >= 30 ? badgeHtml("ok", `Flash Peak Attenuated (−${dropPct}%)`) : badgeHtml("warn", `High Flash Risk (−${dropPct}%) · Expand bioswales`),
      svg: svgWrap("storm", `<text x="26" y="30" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">RATIONAL METHOD HYDROGRAPH · C=${f2(cb)} → ${f2(cm)} · I=${v.rainMmHr} mm/h</text>
        <line x1="${x0}" y1="${y0}" x2="${x1}" y2="${y0}" stroke="var(--line-hi)" stroke-width="1.6"/>
        <path d="${bCurve} L ${x1} ${y0} Z" fill="rgba(244,63,94,0.16)"/>
        <path d="${bCurve}" fill="none" stroke="#f43f5e" stroke-width="2.6"/>
        <path d="${mCurve} L ${x1} ${y0} Z" fill="rgba(56,189,248,0.22)"/>
        <path d="${mCurve}" fill="none" stroke="#38bdf8" stroke-width="2.8"/>
        <text x="${x0 + 175}" y="${bPeakY - 8}" text-anchor="middle" fill="#f43f5e" font-family="JetBrains Mono" font-size="11" font-weight="700">BASE PEAK ${f2(qb)} m³/s</text>
        <text x="${x0 + 280}" y="${mPeakY - 8}" text-anchor="middle" fill="#38bdf8" font-family="JetBrains Mono" font-size="11" font-weight="700">SPONGE ${f2(qm)} m³/s</text>
        <text x="346" y="330" text-anchor="middle" fill="var(--muted)" font-family="JetBrains Mono" font-size="10">DETENTION BASIN @ 1.2 m DEPTH ≈ ${F(basinSqm)} m²  ·  TIME →</text>`),
      kpis: kpiRow([
        ["Base Peak Q", `${f2(qb)} m³/s`, `C = ${f2(cb)}`, "#f43f5e"],
        ["Sponge Peak", `${f2(qm)} m³/s`, `C = ${f2(cm)}`, "#38bdf8"],
        ["Peak Drop", `−${dropPct}%`, `${v.mitigation}% bioswales`, "#22c55e"],
        ["1-Hr Volume", `${F(volHr)} m³`, `Basin ${F(basinSqm)} m²`, "#818cf8"],
      ]),
      summary: `Stormwater | ${v.areaHa} ha @ ${v.rainMmHr} mm/h | Base Q=${f2(qb)} m3/s | Sponge Q=${f2(qm)} m3/s (-${dropPct}%)`,
    };
  }

  /* ---------- Main Studio Renderer ---------- */
  const IDS = Object.keys(DEFAULTS);

  function renderLab(host = document.getElementById("module-view")) {
    const qModel = new URLSearchParams(location.search).get("model");
    if (qModel && DEFAULTS[qModel] && !U().STATE.ui._labModelApplied) {
      U().STATE.ui.labTool = qModel;
      U().STATE.ui._labModelApplied = true;
    }
    let tool = U().STATE.ui.labTool || "far";
    if (!DEFAULTS[tool]) tool = "far";
    let cat = U().STATE.ui.labCat || "all";
    const meta = META[tool];
    const presets = (PRESETS[tool] || []).map(([lbl], i) =>
      `<button type="button" class="uo-preset-btn" data-uo-pre="${i}">${lbl}</button>`
    ).join("");

    const catBar = `<div class="uo-chips uo-model-cats">${CATS.map(([cid, clbl]) =>
      `<button type="button" class="uo-chip ${cat === cid ? "is-active" : ""}" data-uo-mcat="${cid}">${clbl}</button>`
    ).join("")}</div>`;

    const shownIds = IDS.filter((id) => cat === "all" || MODEL_CAT[id] === cat);
    const tiles = `<div class="uo-models-grid">${shownIds.map((id) =>
      `<button type="button" class="uo-model-tile ${tool === id ? "is-active" : ""}" data-uo-mt="${id}"><em>${MODEL_SVG[id] || META[id].ic}</em><span>${META[id].name}</span></button>`
    ).join("")}</div>`;

    const paintControls = () => {
      const box = document.getElementById("uo-lab-controls");
      if (!box) return;
      box.innerHTML = SLIDERS[tool].map(([k, l, mn, mx, st, u]) => {
        const val = STATE_M[tool][k];
        const pct = ((val - mn) / Math.max(0.0001, mx - mn)) * 100;
        return `<div class="uo-slider">
          <label>${l}<output id="lo-${k}">${val}${u}</output></label>
          <input type="range" min="${mn}" max="${mx}" step="${st}" value="${val}" data-lk="${k}" data-lu="${u}" style="--pct:${pct.toFixed(1)}%">
        </div>`;
      }).join("");
      box.querySelectorAll("[data-lk]").forEach((inp) => inp.oninput = () => {
        const k = inp.dataset.lk;
        const mn = +inp.min, mx = +inp.max, val = +inp.value;
        STATE_M[tool][k] = val;
        inp.style.setProperty("--pct", `${(((val - mn) / Math.max(0.0001, mx - mn)) * 100).toFixed(1)}%`);
        const out = document.getElementById("lo-" + k);
        if (out) out.textContent = val + inp.dataset.lu;
        paintOut();
      });
    };

    let lastSummary = "";
    const paintOut = () => {
      const box = document.getElementById("uo-lab-out");
      if (!box) return;
      const res = buildModel(tool, U().fmtNum);
      lastSummary = res.summary;
      const pinNote = PIN_A[tool] ? `<div class="uo-pin-a"><span><b>PIN A:</b> ${PIN_A[tool]}</span><button type="button" class="uo-btn uo-btn-sm uo-btn-ghost" id="uo-unpin-a">×</button></div>` : "";
      box.innerHTML = `<div class="uo-cad-head">
          <div><span class="uo-std-badge">${meta.std}</span><h2>${meta.title}</h2></div>
          ${res.status}
        </div>
        ${res.svg}
        ${res.kpis}
        ${pinNote}`;
      document.getElementById("uo-unpin-a")?.addEventListener("click", () => { delete PIN_A[tool]; paintOut(); });
    };

    U().updateBreadcrumb?.(meta.name);
    host.innerHTML = `<div class="uo-page uo-models-page">
      <div class="uo-page-head">
        <div>
          <h1>Planning Tools <span class="uo-arch-index">SECTION 05</span></h1>
          <p class="uo-page-sub">16 interactive studio calculators grounded in URDPFI 2014, NBC 2016, NACTO &amp; CPHEEO norms.</p>
        </div>
        <span class="uo-warn">Heuristic studio models — verify local DCR</span>
      </div>
      ${catBar}
      ${tiles}
      <div class="uo-lab-grid">
        <div class="uo-panel uo-lab-ctrl-panel">
          <div class="uo-preset-row">${presets}</div>
          <div id="uo-lab-controls"></div>
          <div class="uo-formula-box">
            <span class="uo-tag">FORMULA · ${meta.std}</span>
            <code>${meta.formula}</code>
            <p>${meta.note}</p>
          </div>
          <div class="uo-lab-actions">
            <button type="button" class="uo-btn uo-btn-sm" id="uo-lab-reset">↺ Reset</button>
            <button type="button" class="uo-btn uo-btn-sm" id="uo-lab-pina">📌 Pin A</button>
            <button type="button" class="uo-btn uo-btn-sm" id="uo-lab-svg-dl">↓ SVG</button>
            <button type="button" class="uo-btn uo-btn-primary uo-btn-sm" id="uo-lab-copy">⎘ Copy</button>
          </div>
        </div>
        <div class="uo-panel uo-lab-stage" id="uo-lab-out"></div>
      </div>
      ${U().renderPager?.("lab") || ""}
    </div>`;

    paintControls();
    paintOut();

    host.querySelectorAll("[data-uo-mcat]").forEach((b) => b.onclick = () => {
      U().STATE.ui.labCat = b.dataset.uoMcat;
      const next = IDS.filter((id) => U().STATE.ui.labCat === "all" || MODEL_CAT[id] === U().STATE.ui.labCat);
      if (!next.includes(U().STATE.ui.labTool)) U().STATE.ui.labTool = next[0] || "far";
      renderLab(host);
    });
    document.getElementById("uo-lab-pina")?.addEventListener("click", () => {
      PIN_A[tool] = lastSummary;
      U().toast("Pinned Scenario A — adjust sliders to compare");
      paintOut();
    });

    host.querySelectorAll("[data-uo-mt]").forEach((b) => b.onclick = () => {
      U().STATE.ui.labTool = b.dataset.uoMt;
      try {
        const u = new URL(location.href);
        u.searchParams.set("lens", "lab");
        u.searchParams.set("model", b.dataset.uoMt);
        history.replaceState(null, "", u.pathname + u.search);
      } catch {}
      renderLab(host);
    });
    document.getElementById("uo-lab-svg-dl")?.addEventListener("click", () => {
      const svgEl = document.querySelector("#uo-lab-out svg");
      if (!svgEl) return;
      const clone = svgEl.cloneNode(true);
      clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");
      const blob = new Blob([clone.outerHTML], { type: "image/svg+xml;charset=utf-8" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `meridian-model-${tool}.svg`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1500);
      U().toast(`Exported meridian-model-${tool}.svg`);
    });
    host.querySelectorAll("[data-uo-pre]").forEach((b) => b.onclick = () => {
      const p = PRESETS[tool]?.[+b.dataset.uoPre];
      if (!p) return;
      Object.assign(STATE_M[tool], p[1]);
      host.querySelectorAll("[data-uo-pre]").forEach((x) => x.classList.toggle("is-active", x === b));
      paintControls();
      paintOut();
    });
    document.getElementById("uo-lab-reset")?.addEventListener("click", () => {
      Object.assign(STATE_M[tool], DEFAULTS[tool]);
      paintControls();
      paintOut();
    });
    document.getElementById("uo-lab-copy")?.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(lastSummary);
        U().toast("Calculation summary copied");
      } catch {
        U().toast(lastSummary);
      }
    });
  }

  window.UOModels = { renderLab };
})();
