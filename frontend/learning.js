/* A small, source-linked learning directory. Provider metadata stays on provider pages. */
(() => {
  const PLAN_KEY = "nagarlens.learning.plan.v1";
  const state = { catalogue: null, tab: "all", dashboardType: "all", q: "", subject: "", provider: "", skillFocus: "", levelFocus: "", path: "", readingGuide: "", plan: null };
  const levelBucket = (item) => {
    const lvl = String(item?.level || "").toLocaleLowerCase();
    if (/introductory|beginner|foundation|b\.?plan|undergraduate/.test(lvl)) return "intro";
    if (/postgraduate|graduate|master|m\.?plan|research|advanced|intermediate/.test(lvl)) return "pg";
    if (/practitioner|mixed|all levels|open|professional/.test(lvl)) return "practice";
    return "check";
  };
  const SKILL_FOCUSES = [
    { id: "spatial", label: "GIS & spatial analysis", skills: ["arcgis", "qgis", "gis", "geospatial analysis", "spatial analysis", "spatial data", "remote sensing", "earth observation", "gnss", "georeferencing", "mapping", "cartography", "thematic mapping", "spatial interpretation", "spatial workflows", "layer selection", "map interaction", "3d city models", "digital twins", "geoai", "base-map updating"] },
    { id: "field", label: "Research & field methods", skills: ["field survey", "fieldwork", "site survey", "street observation", "community studies", "data interpretation", "quantitative methods", "econometrics", "spatial statistics", "spatial econometrics", "social analysis", "assessment", "stakeholder analysis", "planning methods"] },
    { id: "mobility", label: "Mobility & street design", skills: ["active mobility", "cycling", "mobility", "mobility data", "mobility planning", "public transport", "transport", "transport planning", "transport systems", "walking", "street design", "street-scale planning", "road safety", "traffic", "traffic operations", "transit access", "transit-oriented development", "transit-oriented urbanism", "sustainable transport", "network reading"] },
    { id: "climate", label: "Climate & ecology", skills: ["adaptation", "blue-green infrastructure", "climate action", "climate action planning", "climate adaptation", "climate budgeting", "climate indicators", "climate risk", "climate-risk mapping", "disaster risk reduction", "ecological planning", "ecological systems", "environmental management", "environmental planning", "flood exposure", "heat", "hazard layers", "nature-based solutions", "resilience", "risk analysis", "risk assessment", "risk-informed planning", "urban ecology", "urban resilience", "urban river planning", "urban sustainability", "water systems", "restoration planning", "energy access", "energy efficiency", "energy systems", "energy infrastructure", "low-carbon development"] },
    { id: "inclusion", label: "Housing & inclusion", skills: ["accessibility", "community planning", "equity", "housing", "housing planning", "housing policy", "inclusive design", "inclusive planning", "participation", "participatory design", "public participation", "rights-based planning", "settlement upgrading", "universal design", "social analysis"] },
    { id: "place", label: "Plan-making & urban design", skills: ["citywide plan-making", "conservation planning", "development controls", "historic urban landscape", "heritage conservation", "land use", "land-use analysis", "land-use decisions", "land-use planning", "metropolitan planning", "plan-making", "planning foundations", "planning concepts", "public space", "public-space assessment", "public-space management", "public-space planning", "public-space policy", "public-space strategy", "site survey", "street design", "strategic planning", "sustainable urbanisation", "territorial planning", "urban development", "urban design", "urban planning", "urbanism"] },
    { id: "governance", label: "Governance & public policy", skills: ["digital governance", "governance", "institutional design", "institutions", "local governance", "municipal practice", "policy and practice", "policy appraisal", "policy review", "planning practice", "stakeholder engagement", "urban governance", "urban law", "urban policy", "public economics", "implementation"] },
    { id: "delivery", label: "Infrastructure & project delivery", skills: ["drainage planning", "feasibility review", "infrastructure", "infrastructure planning", "investment planning", "municipal finance", "municipal services", "project appraisal", "project finance", "project management", "project pipeline", "project preparation", "public infrastructure", "ppp screening", "sanitation", "sanitation planning", "service delivery", "service planning", "small-town services", "urban services", "water systems"] },
    { id: "digital", label: "Digital planning & city technology", skills: ["3d city models", "bim and gis", "course discovery", "curriculum comparison", "data management", "data preparation", "digital governance", "digital inventory", "digital methods", "digital participation", "digital services", "digital twins", "geoai", "ict", "iot dashboards", "urban data", "urban informatics", "urban simulation"] },
    { id: "communication", label: "Communication & visualisation", skills: ["communication", "presentation", "visual communication", "public-space communication", "city benchmarking", "city comparison", "cartography", "thematic mapping"] },
  ];
  const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]);
  const safeUrl = (value) => {
    try { const url = new URL(value); return url.protocol === "https:" ? url.href : ""; }
    catch { return ""; }
  };
  const labelFor = (kind) => ({ course: "Course", platform: "Learning platform", tool: "Practical guide", video: "Video channel", reading: "Reading", curriculum: "Curriculum reference", dashboard: "Planning dashboard" }[kind] || "Learning resource");
  const bookmarks = () => typeof window.saves === "function" ? window.saves() : [];
  const isSaved = (url) => bookmarks().some((item) => item.type === "planning_source" && item.id === url);
  const allItems = () => state.catalogue?.items || [];
  const allReadingGuides = () => [...(state.catalogue?.reading_guides || []), ...(state.catalogue?.subject_guides || [])];
  const subjectOptions = () => [...new Set(allItems().map((item) => item.subject).filter(Boolean))].sort((a, b) => a.localeCompare(b));
  const providerOptions = () => [...new Set(allItems().map((item) => item.provider).filter(Boolean))].sort((a, b) => a.localeCompare(b));
  const matchesSkillFocus = (item, focusId) => {
    const focus = SKILL_FOCUSES.find((candidate) => candidate.id === focusId);
    if (!focus) return true;
    const tags = new Set((item.skills || []).map((skill) => skill.toLocaleLowerCase()));
    return focus.skills.some((skill) => tags.has(skill));
  };
  function learningPlan() {
    if (state.plan) return state.plan;
    try {
      const saved = JSON.parse(localStorage.getItem(PLAN_KEY) || "{}");
      state.plan = saved && typeof saved === "object" && !Array.isArray(saved) ? saved : {};
    } catch { state.plan = {}; }
    return state.plan;
  }
  function saveLearningPlan(plan) {
    state.plan = plan;
    try { localStorage.setItem(PLAN_KEY, JSON.stringify(plan)); return true; }
    catch { return false; }
  }
  function updatePlanEntry(item, status, note) {
    const url = safeUrl(item?.url);
    if (!url) return false;
    const plan = { ...learningPlan() };
    if (!status) delete plan[url];
    else plan[url] = {
      url, resource_id: item.id, title: item.title, kind: item.kind,
      subject: item.subject || item.category || "Planning", status,
      note: note ?? plan[url]?.note ?? "", updated_at: new Date().toISOString(),
    };
    return saveLearningPlan(plan);
  }
  function downloadLearningPlan() {
    const items = Object.values(learningPlan()).sort((a, b) => a.title.localeCompare(b.title));
    if (!items.length) return;
    const backup = { format: "NagarLens learning plan", version: 1, exported_at: new Date().toISOString(), items };
    const url = URL.createObjectURL(new Blob([JSON.stringify(backup, null, 2)], { type: "application/json" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = `nagarlens-learning-plan-${new Date().toISOString().slice(0, 10)}.json`;
    document.body.appendChild(link); link.click(); link.remove(); setTimeout(() => URL.revokeObjectURL(url), 60000);
  }

  function visualShelf() {
    const visuals = [
      { title: "Healthy Street Dividend", kind: "is-infographic", type: "Street investment · India · 2026", src: "https://itdp.in/wp-content/uploads/2026/07/Healthy-Street-Dividend.jpg", alt: "ITDP India visual for the multi-city Healthy Street Dividend study", credit: "ITDP India · official report visual", source: "https://itdp.in/wp-content/uploads/2026/07/THSD_Final-compressedC2A028129.pdf", imageSource: "https://itdp.in/the-right-to-walk-in-india-must-not-end-in-the-courtroom-why-india-needs-a-bharat-janpath-yojana/", lens: "Use the 10-city study as an appraisal prompt: which social, health, environmental and economic outcomes are measured, what is the comparison street, and how can a city monitor benefits after redesign?" },
      { title: "How women travel and the cost of stepping out", kind: "is-infographic", type: "Gender and transport · 8 Indian states · 2026", src: "https://itdp.in/wp-content/uploads/2026/04/Transport-Schemes-08-scaled.jpg", alt: "ITDP India infographic mapping gender-inclusive transport schemes and women’s travel across Indian states", credit: "ITDP India · official research infographic", source: "https://itdp.in/resource/women-fare-free-travel-india/", lens: "Ask how fare policy changes access to work, education and care, and whether benefits vary by state, household role, trip purpose and safety conditions. Separate published findings from assumptions about any city not studied." },
      { title: "People Near Transit · Pune and Pimpri-Chinchwad", kind: "is-infographic", type: "Transit access atlas · GIS study · 2026", src: "https://itdp.in/wp-content/uploads/2026/08/Slide1-6.jpg", alt: "ITDP India cover visual for the 2026 People Near Transit study of Pune and Pimpri-Chinchwad", credit: "ITDP India · official study cover", source: "https://itdp.in/resource/people-near-transit-transit-near-people-2/", lens: "The study reports 94% access to at least one mode within standard walking distance but 21% access to frequent bus service within five minutes. Compare the access threshold, service frequency, population surface and transit-desert definition before transferring the result to another region." },
      { title: "Safe Routes to School · visual guide", kind: "is-infographic", type: "School streets · Nashik / India · 2026", src: "https://itdp.in/wp-content/uploads/2026/02/SRTS-Poster-1.png", alt: "ITDP India visual guide poster for safer routes to school and school streets", credit: "ITDP India · official planning poster", source: "https://itdp.in/resource/safer-routes-to-school-posters/", lens: "Use the poster to structure a school-zone walk audit: crossings, footpaths, speeds, pick-up activity, accessibility and the child’s full journey. Verify conditions at arrival and dismissal, not only in a desktop map." },
      { title: "Bus stop audits · Chennai", kind: "is-infographic", type: "Public transport audit · 105 stops · 2026", src: "https://itdp.in/wp-content/uploads/2026/08/Slide1.jpg", alt: "ITDP India report cover for the Chennai audit of 105 bus stops across key transit corridors", credit: "ITDP India · official audit report cover", source: "https://itdp.in/resource/bus-stops-audits-in-chennai/", lens: "Translate an audit into a repeatable stop-level checklist: passenger information, universal access, waiting conditions, safety, shelter and connection to the footpath. Keep the sample boundary and survey date attached to any map or score." },
      { title: "Cycling in Our Cities · Pune, Pimpri-Chinchwad and Nagpur", kind: "is-infographic", type: "Cycling infrastructure study · 2026", src: "https://itdp.in/wp-content/uploads/2026/01/Resources-Thumbnails_Page_01-1.jpg", alt: "ITDP India visual cover for the Cycling in Our Cities study across Pune, Pimpri-Chinchwad and Nagpur", credit: "ITDP India · official multi-city research cover", source: "https://itdp.in/resource/cyclinginourcities/", lens: "The study combines perception and network assessment. Compare the infrastructure types surveyed, field condition, user mix and encroachment evidence before using a design score as a citywide conclusion." },
    ];
    return `<section class="learning-visuals"><div class="learning-section-head"><div><p class="eyebrow">PLANNING VISUAL ATLAS · SOURCE ORIGINALS</p><h2>Read the city through plans, streets and evidence</h2><p>Six different, publisher-hosted planning infographics and study visuals. Open a planning lens for a focused observation prompt, then follow the specific report or project link for methods and context.</p></div><span class="learning-count">${visuals.length} distinct visuals</span></div><div class="learning-visual-grid">${visuals.map((visual) => `<article class="learning-visual-card ${visual.kind}"><img data-learning-visual-image src="${esc(visual.src)}" alt="${esc(visual.alt)}" loading="lazy"><span class="learning-visual-fallback" role="status">Image preview unavailable · open the report below</span><div class="learning-visual-caption"><small>${esc(visual.type)}</small><b>${esc(visual.title)}</b><span>${esc(visual.credit)}</span><details><summary>Planning lens</summary><p>${esc(visual.lens)}</p></details><a class="learning-visual-source" href="${esc(visual.source)}" target="_blank" rel="noopener noreferrer">Open the report / project ↗</a>${visual.imageSource && visual.imageSource !== visual.source ? `<a class="learning-visual-image-source" href="${esc(visual.imageSource)}" target="_blank" rel="noopener noreferrer">Image context ↗</a>` : ""}</div></article>`).join("")}</div><p class="learning-visual-note">These are source previews, not generated illustrations. Credits identify the publisher; follow each source page for full context and reuse terms.</p></section>`;
  }

  function matchingItems() {
    const terms = state.q.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    const path = state.catalogue.paths.find((item) => item.id === state.path);
    const guide = allReadingGuides().find((item) => item.id === state.readingGuide);
    const plan = learningPlan();
    const matches = allItems().filter((item) => {
      if (state.tab === "plan" && !plan[safeUrl(item.url)]) return false;
      if (state.tab === "courses" && item.kind !== "course") return false;
      if (state.tab === "videos" && item.kind !== "video") return false;
      if (state.tab === "platforms" && !["platform", "tool"].includes(item.kind)) return false;
      if (state.tab === "reading" && !["reading", "curriculum"].includes(item.kind)) return false;
      if (state.tab === "dashboards" && item.kind !== "dashboard") return false;
      if (state.tab === "dashboards" && state.dashboardType !== "all" && !(item.dashboard_groups || []).includes(state.dashboardType)) return false;
      if (state.subject && item.subject !== state.subject) return false;
      if (state.provider && item.provider !== state.provider) return false;
      if (state.skillFocus && !matchesSkillFocus(item, state.skillFocus)) return false;
      if (state.levelFocus && levelBucket(item) !== state.levelFocus) return false;
      if (path && !path.items.includes(item.id)) return false;
      if (guide && !guide.items.includes(item.id)) return false;
      const haystack = [item.title, item.provider, item.subject, item.category, item.description, ...(item.skills || [])].join(" ").toLocaleLowerCase();
      return terms.every((term) => haystack.includes(term));
    });
    if (path) matches.sort((a, b) => path.items.indexOf(a.id) - path.items.indexOf(b.id));
    if (guide) matches.sort((a, b) => guide.items.indexOf(a.id) - guide.items.indexOf(b.id));
    return matches;
  }

  function card(item) {
    const instructors = Array.isArray(item.instructors) ? item.instructors.join(", ") : "";
    const facultyLine = item.host_institute || instructors
      ? '<p class="learning-course-faculty">' + [item.host_institute, instructors ? "Course faculty: " + instructors : ""].filter(Boolean).map(esc).join(" · ") + "</p>"
      : "";
    const url = safeUrl(item.url);
    const skills = (item.skills || []).slice(0, 4).map((skill) => `<span class="learning-skill">${esc(skill)}</span>`).join("");
    const checked = item.last_checked ? `Reviewed ${esc(item.last_checked)}` : "Source date not recorded";
    const saved = url && isSaved(url);
    const planEntry = url ? learningPlan()[url] : null;
    const saveButton = url ? `<button class="btn small learning-save" type="button" data-action="bookmark" data-type="planning_source" data-id="${esc(url)}" data-label="${esc(item.title)}" aria-label="${saved ? "Remove saved" : "Save"} ${esc(item.title)}">${saved ? "★ Saved" : "☆ Save"}</button>` : "";
    const planButton = url ? `<button class="btn small learning-plan-toggle" type="button" data-learning-plan-toggle data-url="${esc(url)}" aria-pressed="${!!planEntry}">${planEntry ? "Remove from plan" : "Add to my plan"}</button>` : "";
    const progress = planEntry && state.tab === "plan" ? `<div class="learning-plan-controls"><label>Progress<select data-learning-progress data-url="${esc(url)}"><option value="planned" ${planEntry.status === "planned" ? "selected" : ""}>Plan to study</option><option value="in_progress" ${planEntry.status === "in_progress" ? "selected" : ""}>In progress</option><option value="completed" ${planEntry.status === "completed" ? "selected" : ""}>Completed</option></select></label><details><summary>Private note</summary><textarea data-learning-note data-url="${esc(url)}" maxlength="1200" rows="3" placeholder="Add a question, deadline or reflection…">${esc(planEntry.note || "")}</textarea><small data-learning-note-status aria-live="polite">Private to this browser · saves when you leave the field</small></details></div>` : "";
    const openLabel = item.action_label || (item.kind === "dashboard" ? "Explore dashboard ↗" : "Open source ↗");
    const openLink = url ? `<a class="btn small primary" href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(openLabel)}</a>` : `<span class="badge unavailable">Link unavailable</span>`;
    const sourceUrl = safeUrl(item.source_url);
    const publisherReference = sourceUrl && sourceUrl !== url ? `<dt>Publisher or project page</dt><dd><a href="${esc(sourceUrl)}" target="_blank" rel="noopener noreferrer">Read the source notes ↗</a></dd>` : "";
    const cardClass = item.kind === "dashboard" ? " learning-card-dashboard" : "";
    const displayType = item.display_type || labelFor(item.kind);
    const caveatMatch = /timed out|403|unconfirmed|restricted|blocked/i.test((item.availability || "") + " " + (item.provenance || ""));
    const caveatLine = caveatMatch ? `<p class="small muted"><b>Availability check:</b> ${esc(item.availability || item.provenance)}</p>` : "";
    return `<article class="learning-card${cardClass}" data-resource-kind="${esc(item.kind)}"${item.kind === "dashboard" ? ` data-dashboard-groups="${esc((item.dashboard_groups || []).join(" "))}"` : ""}>
      <div class="learning-card-top"><span class="learning-kind">${esc(displayType)}</span><span class="learning-subject">${esc(item.subject || item.category || "Planning")}</span></div>
      <h3>${esc(item.title)}</h3><p class="learning-provider">${esc(item.provider || "Publisher not stated")}</p>
      ${facultyLine}
      <p class="learning-description">${esc(item.description || "Open the source for details.")}</p>
      ${caveatLine}
      <div class="learning-skills">${skills}</div>
      <div class="learning-meta"><span><b>Format</b>${esc(item.format || "Check source")}</span><span><b>Access</b>${esc(item.access || item.cost || "Check source")}</span></div>
      <details class="learning-source-note"><summary>Source and availability notes</summary><dl>${publisherReference}<dt>Availability</dt><dd>${esc(item.availability || "Check provider")}</dd><dt>Level</dt><dd>${esc(item.level || "Check provider")}</dd><dt>Language</dt><dd>${esc(item.language || "Check provider")}</dd><dt>Geography</dt><dd>${esc(item.geography || "Not stated")}</dd><dt>Provenance</dt><dd>${esc(item.provenance || "Publisher source; details not independently reviewed")}</dd><dt>Review date</dt><dd>${checked}</dd></dl></details>
      ${progress}<div class="learning-card-actions">${openLink}${saveButton}${planButton}</div>
    </article>`;
  }

  function markup() {
    const items = matchingItems();
    const courses = allItems().filter((item) => item.kind === "course").length;
    const readings = allItems().filter((item) => ["reading", "curriculum"].includes(item.kind)).length;
    const dashboards = allItems().filter((item) => item.kind === "dashboard");
    const paths = state.catalogue.paths.map((path) => `<button type="button" class="learning-path ${state.path === path.id ? "is-active" : ""}" data-learning-path="${esc(path.id)}" aria-pressed="${state.path === path.id}"><span>${path.items.length} resources</span><b>${esc(path.title)}</b><small>${esc(path.for)}</small></button>`).join("");
    const videoCount = allItems().filter((item) => item.kind === "video").length;
    const planItems = Object.values(learningPlan());
    const planCount = planItems.length;
    const plannedCount = planItems.filter((item) => item.status === "planned").length;
    const inProgressCount = planItems.filter((item) => item.status === "in_progress").length;
    const completedCount = planItems.filter((item) => item.status === "completed").length;
    const completion = planCount ? Math.round(completedCount / planCount * 100) : 0;
    const tabs = [["all", "All resources"], ["courses", "Courses"], ["platforms", "Platforms & tools"], ["videos", `YouTube & video channels · ${videoCount}`], ["reading", "Recommended reading"], ["dashboards", `Dashboards & twins · ${dashboards.length}`], ["plan", `My learning plan · ${planCount}`]].map(([id, title]) => `<button type="button" class="learning-tab ${state.tab === id ? "is-active" : ""}" data-learning-tab="${id}" aria-pressed="${state.tab === id}">${title}</button>`).join("");
    const planSummary = state.tab === "plan" ? `<section class="learning-plan-summary" aria-label="My learning progress"><div class="learning-plan-metrics"><article><span>To study</span><strong>${plannedCount}</strong></article><article><span>In progress</span><strong>${inProgressCount}</strong></article><article><span>Completed</span><strong>${completedCount}</strong></article></div><div class="learning-plan-completion"><div><b>${completion}%</b><span>of your plan marked complete</span></div><div class="learning-plan-progress-track" role="progressbar" aria-label="Learning plan completion" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${completion}"><i style="width:${completion}%"></i></div><p>Progress and notes stay in this browser. “Completed” is your own learning mark, not a provider certificate.</p>${planCount ? `<button type="button" class="btn small" data-learning-export-plan>Download plan backup · JSON</button>` : ""}</div></section>` : "";
    const subjects = subjectOptions().map((value) => `<option value="${esc(value)}" ${state.subject === value ? "selected" : ""}>${esc(value)}</option>`).join("");
    const providers = providerOptions().map((value) => `<option value="${esc(value)}" ${state.provider === value ? "selected" : ""}>${esc(value)}</option>`).join("");
    const levelOptions = [
      ["intro", "Introductory / B.Plan"],
      ["pg", "Postgraduate / Research"],
      ["practice", "Practitioner & Mixed"],
      ["check", "Check provider"]
    ].map(([id, label]) => `<option value="${id}" ${state.levelFocus === id ? "selected" : ""}>${label}</option>`).join("");
    const dashboardCount = (group) => dashboards.filter((item) => group === "all" || (item.dashboard_groups || []).includes(group)).length;
    const dashboardFilters = state.tab === "dashboards" ? `<div class="learning-dashboard-filters" role="group" aria-label="Filter dashboards and digital twins">${[["all", `All · ${dashboardCount("all")}`], ["interactive", `Interactive tools · ${dashboardCount("interactive")}`], ["twin", `Digital twins · ${dashboardCount("twin")}`], ["case-study", `Project cases · ${dashboardCount("case-study")}`]].map(([id,label]) => `<button type="button" class="learning-dashboard-filter ${state.dashboardType === id ? "is-active" : ""}" data-dashboard-type="${id}" aria-pressed="${state.dashboardType === id}">${label}</button>`).join("")}</div><p class="learning-dashboard-note">A curated starting shelf, not a live-data feed. Public tools, programme references and consultancy case studies are labelled separately; check each source’s date, coverage and usage terms.</p>` : "";
    const selectedPath = state.catalogue.paths.find((item) => item.id === state.path);
    const selectedGuide = allReadingGuides().find((item) => item.id === state.readingGuide);
    const selectedStudioGuide = state.catalogue.reading_guides.find((item) => item.id === state.readingGuide);
    const selectedSubjectGuide = state.catalogue.subject_guides.find((item) => item.id === state.readingGuide);
    const routeButton = (guide) => `<button type="button" class="learning-route ${state.readingGuide === guide.id ? "is-active" : ""}" data-reading-guide="${esc(guide.id)}" aria-pressed="${state.readingGuide === guide.id}"><span>${guide.items.length} references${guide.spa_delhi_courses?.length ? ` · ${guide.spa_delhi_courses.length} course topics` : ""}</span><b>${esc(guide.title)}</b><small>${esc(guide.for)}</small></button>`;
    const courseCrosswalk = selectedSubjectGuide ? `<details class="learning-course-crosswalk"><summary>Show curriculum topic crosswalk <span>SPA New Delhi ${selectedSubjectGuide.spa_delhi_courses?.length || 0} topics · SPA Bhopal ${selectedSubjectGuide.course_codes?.length || 0} course links</span></summary><div><b>SPA New Delhi · B.Plan curriculum topics</b><ul>${(selectedSubjectGuide.spa_delhi_courses || []).map((course) => `<li>${esc(course)}</li>`).join("")}</ul><b>SPA Bhopal · B.Plan / MURP topic links</b><ul>${(selectedSubjectGuide.course_codes || []).map((course) => `<li>${esc(course)}</li>`).join("")}</ul><p>Editorial crosswalk for discovery, not a school-issued reading list or a claim of equivalence. Verify course titles and curriculum versions at the institution.</p></div></details>` : "";
    const readingGuides = state.tab === "reading" ? `<div class="learning-route-groups"><section class="learning-reading-routes"><div class="learning-section-head"><div><p class="eyebrow">PLANNING STUDIO · READING ROUTES</p><h2>Read for the studio you are doing</h2><p>Sequenced starting points linked to the studio formats in Planning Studio. These are references, not mandatory syllabi.</p></div>${selectedGuide ? `<button type="button" class="btn small" data-learning-clear-guide>Clear route</button>` : ""}</div><div class="learning-route-grid">${state.catalogue.reading_guides.map(routeButton).join("")}</div>${selectedStudioGuide ? `<div class="learning-path-context"><b>${esc(selectedStudioGuide.title)}</b><span>${esc(selectedStudioGuide.sequence_note)}</span><em>Editorial reading route · verify local law, standards and publication currency</em></div>` : ""}</section><details class="learning-subject-guides" open><summary><span><b>Recommended reading by planning subject</b><small>${state.catalogue.subject_guides.length} editorial routes · crosswalked to SPA New Delhi B.Plan and SPA Bhopal B.Plan / MURP topics where available</small></span><span aria-hidden="true">⌄</span></summary><div class="learning-route-grid">${state.catalogue.subject_guides.map(routeButton).join("")}</div>${selectedSubjectGuide ? `<div class="learning-path-context learning-subject-context"><b>${esc(selectedSubjectGuide.title)}</b><span>${esc(selectedSubjectGuide.sequence_note)}</span><em>Curated recommendations · not official or required reading</em>${courseCrosswalk}</div>` : ""}</details></div>` : "";
    return `<div class="learning-page">
      <section class="learning-hero"><div class="learning-hero-copy"><p class="eyebrow">NAGARLENS · LEARN FOR PRACTICE</p><h1>Build the skills behind better plans.</h1><p>Find courses, field-ready methods, planning channels and readings. Follow a learning path or search by subject, provider and skill.</p><div class="learning-hero-actions"><button type="button" class="btn primary" data-learning-jump-videos>Browse planning YouTube channels <span aria-hidden="true">↓</span></button><button type="button" class="btn" data-learning-jump-dashboards>Explore dashboards & twins <span aria-hidden="true">↓</span></button><button type="button" class="btn" data-learning-open-plan>My learning plan · ${planCount}</button></div><div class="learning-hero-note">A curated directory of external resources. Check each publisher's live page for availability, fees, language, credentials and current course details.</div></div><div class="learning-hero-stats"><div><strong>${courses}</strong><span>course leads</span></div><div><strong>${state.catalogue.paths.length}</strong><span>guided paths</span></div><div><strong>${readings}</strong><span>reading references</span></div></div></section>
      ${visualShelf()}
      <section class="learning-paths-section"><div class="learning-section-head"><div><p class="eyebrow">START WITH A QUESTION</p><h2>Guided learning paths</h2><p>Shortlists connect course leads with practical tools. Choose what fits your next studio or skill goal.</p></div><button type="button" class="btn small ${state.path ? "" : "learning-reset-hidden"}" data-learning-clear-path>Clear path</button></div><div class="learning-paths">${paths}</div></section>
      ${selectedPath ? `<div class="learning-path-context"><b>${esc(selectedPath.title)}</b><span>${esc(selectedPath.for)}</span><em>Showing its linked resources only</em></div>` : ""}
      <section class="learning-library" id="learning-library"><div class="learning-section-head"><div><p class="eyebrow">THE LEARNING LIBRARY</p><h2>Choose a resource</h2><p>${esc(state.catalogue.curation_note)}</p></div><span class="learning-count" aria-live="polite">${items.length} shown</span></div>
        <div class="learning-tabs" role="group" aria-label="Filter resource type">${tabs}</div>
        ${dashboardFilters}
        ${planSummary}
        ${readingGuides}
        <div class="learning-filters"><label>Search<input id="learning-q" type="search" value="${esc(state.q)}" placeholder="Try GIS, housing, fieldwork, NPTEL…"></label><label>Skill area<select id="learning-skill-focus"><option value="">All skill areas</option>${allItems().length ? SKILL_FOCUSES.map((focus) => { const count = allItems().filter((item) => matchesSkillFocus(item, focus.id)).length; return `<option value="${focus.id}" ${state.skillFocus === focus.id ? "selected" : ""}>${esc(focus.label)} · ${count}</option>`; }).join("") : ""}</select></label><label>Subject<select id="learning-subject"><option value="">All subjects</option>${subjects}</select></label><label>Provider<select id="learning-provider"><option value="">All providers</option>${providers}</select></label><label>Level<select id="learning-level"><option value="">All levels</option>${levelOptions}</select></label></div>
        <p class="learning-results-note">${state.tab === "dashboards" ? "Links open in a new tab. This catalogue does not mirror, cache or live-refresh external data. " : ""}${selectedGuide ? `Reading route: ${esc(selectedGuide.title)} · ` : selectedPath ? `Path: ${esc(selectedPath.title)} · ` : ""}Browse by resource type, skill area or filter the full directory. Skill areas group the catalogue’s editorial tags to make related courses, tools, videos and readings easier to find. ${esc(state.catalogue.last_reviewed)} directory review.</p>
        <div class="learning-grid">${items.map(card).join("") || (state.tab === "plan" && !planCount ? `<div class="empty learning-empty"><strong>Your learning plan is ready for its first resource</strong><span>Browse courses, videos or readings and choose “Add to my plan”. Your private progress stays on this device.</span><button type="button" class="btn small" data-learning-empty-plan>Browse all resources</button></div>` : `<div class="empty learning-empty"><strong>No resources match these filters</strong><span>Try another subject, provider or search.</span><button type="button" class="btn small" data-learning-reset>Reset filters</button></div>`)}</div>
      </section>
      <footer class="learning-footnote">Editorial tags help discovery; they do not certify course quality or equivalence to a planning-school curriculum. Recommended readings are linked to their publishers. Check publication dates and local legal applicability before relying on guidance.</footer>
    </div>`;
  }

  function bind(target) {
    target.querySelectorAll("[data-learning-visual-image]").forEach((image) => image.addEventListener("error", () => image.closest(".learning-visual-card")?.classList.add("is-image-missing"), { once: true }));
    target.querySelector("[data-learning-jump-videos]")?.addEventListener("click", () => { state.tab = "videos"; state.path = ""; state.readingGuide = ""; state.q = ""; state.subject = ""; state.provider = ""; state.skillFocus = ""; state.levelFocus = ""; renderLearning(target); requestAnimationFrame(() => target.querySelector("#learning-library")?.scrollIntoView({ behavior: "smooth", block: "start" })); });
    target.querySelector("[data-learning-jump-dashboards]")?.addEventListener("click", () => { state.tab = "dashboards"; state.dashboardType = "all"; state.path = ""; state.readingGuide = ""; state.q = ""; state.subject = ""; state.provider = ""; state.skillFocus = ""; state.levelFocus = ""; renderLearning(target); requestAnimationFrame(() => target.querySelector("#learning-library")?.scrollIntoView({ behavior: "smooth", block: "start" })); });
    const openPlan = () => { state.tab = "plan"; state.path = ""; state.readingGuide = ""; state.q = ""; state.subject = ""; state.provider = ""; state.skillFocus = ""; state.levelFocus = ""; renderLearning(target); requestAnimationFrame(() => target.querySelector("#learning-library")?.scrollIntoView({ behavior: "smooth", block: "start" })); };
    target.querySelector("[data-learning-open-plan]")?.addEventListener("click", openPlan);
    target.querySelector("[data-learning-empty-plan]")?.addEventListener("click", () => { state.tab = "all"; renderLearning(target); });
    target.querySelectorAll("[data-learning-tab]").forEach((button) => button.addEventListener("click", () => { state.tab = button.dataset.learningTab; if (state.tab !== "reading") state.readingGuide = ""; if (["plan", "dashboards"].includes(state.tab)) { state.path = ""; state.q = ""; state.subject = ""; state.provider = ""; state.skillFocus = ""; state.levelFocus = ""; } if (state.tab === "dashboards") state.dashboardType = "all"; renderLearning(target); }));
    target.querySelectorAll("[data-dashboard-type]").forEach((button) => button.addEventListener("click", () => { state.dashboardType = button.dataset.dashboardType; renderLearning(target); }));
    target.querySelectorAll("[data-learning-plan-toggle]").forEach((button) => button.addEventListener("click", () => {
      const item = allItems().find((candidate) => safeUrl(candidate.url) === button.dataset.url);
      if (!item) return;
      const current = learningPlan()[button.dataset.url];
      if (!updatePlanEntry(item, current ? "" : "planned")) { window.toast?.("Browser storage is unavailable; this plan change could not be saved."); return; }
      if (state.tab === "plan") renderLearning(target);
      else { button.textContent = current ? "Add to my plan" : "Remove from plan"; button.setAttribute("aria-pressed", String(!current)); }
    }));
    target.querySelectorAll("[data-learning-progress]").forEach((select) => select.addEventListener("change", () => {
      const item = allItems().find((candidate) => safeUrl(candidate.url) === select.dataset.url);
      const note = learningPlan()[select.dataset.url]?.note || "";
      if (item && !updatePlanEntry(item, select.value, note)) { window.toast?.("Browser storage is unavailable; progress could not be saved."); return; }
      renderLearning(target);
    }));
    target.querySelectorAll("[data-learning-note]").forEach((field) => field.addEventListener("change", () => {
      const plan = { ...learningPlan() };
      const current = plan[field.dataset.url];
      if (!current) return;
      plan[field.dataset.url] = { ...current, note: field.value.slice(0, 1200), updated_at: new Date().toISOString() };
      const saved = saveLearningPlan(plan);
      const status = field.closest("details")?.querySelector("[data-learning-note-status]");
      if (status) status.textContent = saved ? "Saved just now · private to this browser" : "Could not save this note";
    }));
    target.querySelector("[data-learning-export-plan]")?.addEventListener("click", downloadLearningPlan);
    target.querySelectorAll("[data-learning-path]").forEach((button) => button.addEventListener("click", () => { state.path = state.path === button.dataset.learningPath ? "" : button.dataset.learningPath; state.readingGuide = ""; renderLearning(target); }));
    target.querySelectorAll("[data-reading-guide]").forEach((button) => button.addEventListener("click", () => { state.readingGuide = state.readingGuide === button.dataset.readingGuide ? "" : button.dataset.readingGuide; state.path = ""; renderLearning(target); }));
    target.querySelector("[data-learning-clear-path]")?.addEventListener("click", () => { state.path = ""; renderLearning(target); });
    target.querySelector("[data-learning-clear-guide]")?.addEventListener("click", () => { state.readingGuide = ""; renderLearning(target); });
    target.querySelector("[data-learning-reset]")?.addEventListener("click", () => { state.tab = "all"; state.q = ""; state.subject = ""; state.provider = ""; state.skillFocus = ""; state.levelFocus = ""; state.path = ""; state.readingGuide = ""; renderLearning(target); });
    target.querySelector("#learning-skill-focus")?.addEventListener("change", (event) => { state.skillFocus = event.target.value; renderLearning(target); });
    target.querySelector("#learning-subject")?.addEventListener("change", (event) => { state.subject = event.target.value; renderLearning(target); });
    target.querySelector("#learning-provider")?.addEventListener("change", (event) => { state.provider = event.target.value; renderLearning(target); });
    target.querySelector("#learning-level")?.addEventListener("change", (event) => { state.levelFocus = event.target.value; renderLearning(target); });
    const search = target.querySelector("#learning-q");
    search?.addEventListener("input", (event) => {
      state.q = event.target.value;
      const start = event.target.selectionStart;
      clearTimeout(state.searchTimer);
      state.searchTimer = setTimeout(() => {
        renderLearning(target);
        const next = target.querySelector("#learning-q");
        next?.focus({ preventScroll: true });
        if (next && start !== null) next.setSelectionRange(start, start);
      }, 140);
    });
  }

  async function renderLearning(target) {
    if (!state.catalogue) {
      target.innerHTML = `<div class="empty"><strong>Preparing the learning library…</strong><span>Loading its small local catalogue.</span></div>`;
      try {
        const response = await fetch("/frontend/assets/digital-learning.json", { cache: "no-cache" });
        if (!response.ok) throw new Error(`Learning catalogue could not be loaded (${response.status}).`);
        state.catalogue = await response.json();
        if (!Array.isArray(state.catalogue.items) || !Array.isArray(state.catalogue.paths) || !Array.isArray(state.catalogue.reading_guides) || !Array.isArray(state.catalogue.subject_guides)) throw new Error("The learning catalogue has an unexpected format.");
      } catch (error) {
        target.innerHTML = `<div class="card empty"><strong>Could not load the learning library</strong><p>${esc(error.message)}</p><button class="btn" type="button" data-learning-retry>Try again</button></div>`;
        target.querySelector("[data-learning-retry]")?.addEventListener("click", () => { state.catalogue = null; renderLearning(target); });
        return;
      }
    }
    target.innerHTML = markup();
    bind(target);
  }
  window.openLearningGuide = (guideId) => {
    state.tab = "reading";
    state.readingGuide = String(guideId || "");
    state.path = "";
    state.q = "";
    state.subject = "";
    state.provider = "";
    state.skillFocus = "";
    state.levelFocus = "";
    document.querySelector('.nav-item[data-module="R"]')?.click();
  };
  window.renderLearning = renderLearning;
})();
