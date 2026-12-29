# Antigravity Run Log — NagarLens

## Source and Destination Paths (Absolute File-Safety Record)

- **Original source folder (read-only, untouched):** `D:\Spatial data repository\outputs\unified-planning-knowledge-infrastructure`
- **Isolated copied working folder:** `D:\Spatial data repository\outputs\nagar-lens-antigravity-build-20261130-0140`
- **Copied timestamp:** `2026-11-30T01:40:15+05:30`
- **Copied total size:** `535.23 MB` (source, assets, curated/raw datasets, test-referenced pre-import snapshots, non-backup artifacts, and clean read-only SQLite snapshot `118,013,952` bytes)
- **Baseline DB backup in copy:** `D:\Spatial data repository\outputs\nagar-lens-antigravity-build-20261130-0140\data\backups\knowledge-baseline-20261130-0140.sqlite`
- **Git status:** `git` CLI not installed on PATH; original had no `.git` directory.

---

## Stage 1 — Baseline Understanding & Audit (In Progress)

- Started: `2026-11-30T01:40+05:30`
- Inspecting documentation, backend routes, frontend modules, SQLite user data, test suite, and live UI behavior on an isolated port (`8775`) so the running original instance on `8765` is never disturbed.

---

## Stage 1 Baseline Audit Summary (`2026-11-30T01:40–01:55+05:30`)

### Environment & Data Snapshot
- Runtime verified on Python `3.11.10` (ArcGIS Pro env) and Node `v26.13.1`.
- Database counts in copied `data/knowledge.sqlite`: `1,415` spatial datasets (including `6` user-origin), `415` organisations, `81` universities, `74` programmes, `152` semesters, `1,103` courses, `22` planning sources, `56` Atlas projects, `75` Atlas organisations, `46` Atlas places, `22` Atlas research outputs, `293` Atlas relations, `0` project route geometries, `3` saved `user_favourites`, `132` `user_activity` rows (with duplicates), `0` `user_collections`.

### Baseline Automated Test Run (`tests/run_all_tests.py` before edits)
- Ran `54` tests in `24.93s` against isolated temp SQLite on port `8766`: **45 passed, 7 failed, 2 errored** (`node --check` smoke check passed).
- Failures/errors traced to post-Nov-12/14 changes never reconciled in tests/manifests:
  1. `test_spab_integrated_dual_curriculum.py` (2 errors): `spab_bhopal_integrated_dual_2026.json` still held 20 legacy reading-guide IDs while `digital-learning.json` expanded to 20 subject guides.
  2. `test_curriculum_comparator.py` (1 failure, `152 != 129`): `/api/courses` hardcoded `LIMIT 1000`, silently truncating 103 courses and 23 semesters out of `1,103` courses.
  3. `test_atlas.py` (2 failures): expected only `{"Completed", "Status Unclear"}` (missing Nov-14 `Proposed`/`Approved` Indian plans) and double-quoted JS string literal in `atlas.js`.
  4. `test_learning_library.py` (4 failures): hardcoded legacy counts `12` subject guides (now `20`), `90` items (now `122`), `garden-city-diagram.jpg` in `learning.js` (now 6 ITDP India visuals), and `cept-centres` in `school-showcase.js` (split into `cept-cupp`, `cept-cwas`, `cept-coe-transport`).

### Live Baseline Browser Inspection (`http://127.0.0.1:8775/`, `1440×900` & `390×844`, Light & Dark)
- Initial Overview loaded cleanly (`~519ms` DOMContentLoaded, `0` JS console errors) and all 14 modules rendered.
- **Confirmed defects observed:**
  1. **Critical SVG overflow & control occlusion on India focus / zoom:** `.atlas-map-svg { overflow: visible }` caused `rect.atlas-map-ocean` (`2973×1486px`) to overflow upward over map toolbar & layer controls (`ELEMENT_OCCLUDED`), while missing `atlasState.indiaBoundary` caused India focus to display `0 visible India map points` and persist the broken state in `localStorage`.
  2. **Wheel-scroll trap:** Unconditional `e.preventDefault()` on `wheel` over `.atlas-map-svg` froze vertical page scrolling (`wheelMovedPageByY = 0`).
  3. **Render blocking & race risks:** Projects, Places & Organisations, and Research awaited `/api/atlas/map` before rendering content; `Projects` fetched `/api/atlas/projects` twice; `api()` had no timeout; `render()` had no abort/sequence guard; `atlas-polish.js` used a `MutationObserver` on `#module-view`; `/api/personal/activity` wrote duplicate rows with random UUIDs vs `syncPersonal` SHA-256 IDs.
  4. **Dark-mode contrast defect:** `.btn.primary` (`#fff` on `#8ab8ff`) and `.atlas-button.primary` (`#fff` on `#83b59b`) fell far below WCAG AA contrast (~1.9:1).
  5. **Broken external images:** 3 `lh7-us.googleusercontent.com` images on **Planning Schools → Student work** failed with `ERR_BLOCKED_BY_ORB` and left blank empty placeholders.
  6. **Layout/UX gaps:** `Discovery (D)` opened to `"No records matched “”"`; `Digital learning` tabs overflowed horizontally at `1440px`; `studio.css` used `7px–9px` micro-text and undefined `var(--panel)`; mobile `390px` clipped `Review queue` in dropdown and truncated Overview pathway sublabels.

---

## Stage 2 Product Research Summary (`2026-11-30T01:55+05:30`)

- Inspected live in Chromium: **Singapore URA SPACE**, **NYC ZoLa**, **ArcGIS Dashboards** (Kenosha live dashboard), **ArcGIS StoryMaps** (*Urban change 1992–2020* briefing), and **MapLibre GL JS** (*Clusters* & *Polygon Popups* examples).
- Key design patterns distilled into `PRODUCT_DESIGN_RATIONALE.md`: URL-synced workspace state, non-blocking progressive map loading, restrained layer/precision controls, clean focus-managed popups, opt-in linked visual filtering without narrow-column chart clipping, and accessible keyboard navigation.

---

## Stage 3 — Implementation Summary (`2026-11-30T01:57–02:30+05:30`)

### Data Backup & Curated Manifest Alignment
- Created explicit pre-edit database backups in `data/backups/` before touching any SQLite data (`knowledge-baseline-20261130-0140.sqlite` and `knowledge-before-spab-integrated-dual-2026-20261130_015820.sqlite3`).
- Updated 20 stale reading-guide IDs in `data/curated/spab_bhopal_integrated_dual_2026.json` to match `frontend/assets/digital-learning.json` (`subject_guides`) and ran `pipeline/apply_spab_bhopal_integrated_dual_2026.py --apply` (`courses_updated: 80`).

### Files Modified or Added Inside Isolated Copy
- `backend/server.py` — Raised `/api/universities` (`LIMIT 500`) and `/api/courses` (`LIMIT 10000`); aligned `/api/personal/activity` to deterministic SHA-256 IDs + `INSERT OR IGNORE`; logged active `PLANNING_PORT` cleanly in `main()`.
- `backend/atlas.py` — Added `precision` (`mapped`/`unmapped`) and `country` filters + `place_country_code`/`place_geometry_precision` fields on `/api/atlas/projects`; included `country_code` in `/api/atlas/map` place features.
- `frontend/index.html` — Added quick-nav links (`L, G, Q, B, C, R, A, E`) inside `.module-nav` and cache-busting `?v=20261130-1` query parameters.
- `frontend/app.css`, `frontend/atlas.css`, `frontend/learning.css`, `frontend/studio.css` — Fixed WCAG AA light/dark button tokens (`--btn-primary-bg`, `--atlas-forest-btn`), enforced `overflow: hidden !important` on `.atlas-map-frame` / `.atlas-map-svg`, fixed `600px` mobile clipping/truncation rules, wrapped `.learning-tabs` on desktop, replaced `var(--panel)` and lifted `7px–9px` micro-text in `studio.css`, and added styles + `@media print` for new workflows.
- `frontend/atlas-map-worker.js`, `frontend/atlas.js`, `frontend/atlas-polish.js` — Wired Survey of India worker containment (`check-india` / `india-points`) so India focus renders accurately; gated wheel zoom behind `wheelZoom` toggle or `Ctrl`/`Cmd`; added double-click zoom, `Escape` dismissal, clickable `.atlas-portfolio-strip`, `Precision`/`Focus` filters, progressive non-blocking map mounting, dynamic places `<select>`, and precision warning banners; removed the `#module-view` `MutationObserver`.
- `frontend/app.js` — Added 15s `AbortController` API timeout, monotonic `renderSeq`, `#module=` URL hash sync, `[data-quick-module]` & `#module-menu` close handlers, Curricula structural summary cards, Discovery starter workspace (avoiding false empty-state banners when recommendations match), and inline `#detail-dialog` custom collection create/delete UI (`DELETE /api/personal/collections/<id>`).
- `frontend/studio.js` — Added `Method selector` tab connected live to `/api/recommend?q=...`, `STUDIO_SAFEGUARDS` pre-submission readiness checklist (`fieldwork.safeguards`), Markdown export inclusion, and `Print / Save PDF workbook` button.
- `frontend/learning.js` — Added `Audience / Level` filter (`#learning-level`) and explicit availability caveat callouts.
- `frontend/school-showcase.js` — Replaced `img.remove()` on remote ORB failures with illustrated fallback SVG + honest caption (`swapFallback`), and added `Verification scope` filtering (`Confirmed labs & centres` vs `Research clusters only`).
- `tests/test_atlas.py`, `tests/test_learning_library.py`, `tests/test_accessibility_static.py`, `tests/run_all_tests.py`, and new `tests/test_antigravity_upgrades.py` — Updated outdated Nov-12/14 baseline expectations and added regression tests for all reliability, API, accessibility, and UX upgrades.

---

## Stage 4 & Stage 5 — Refinements, Full-Module Sweep & Final Verification (`2026-11-30T02:30–02:54+05:30`)

1. **Additional Error Resolutions & Polish (Second Autonomous Refinement Pass):**
   - `frontend/studio.css`, `frontend/studio.js`: Aligned `Method selector` with `.studio-selector-controls` (2×2 desktop grid, uniform `42px` `<input>` + `<select>` controls), `.studio-selector-results`, a `Copy methods to planning brief` bridge, and smooth 5-tab `.studio-view-tabs` wrapping.
   - `frontend/atlas.js`: Fixed **Places & organisations (`H`)** live search (`?q=` passed to `/api/atlas/organizations`) with an empty-state reset button, added search filtering for research centres in **Research (`I`)**, and fixed `"↓ Download this view"` (`downloadAtlasProjectView`) + `#atlas-project-form` submission to preserve/reset `precision` and `country` filters properly.
   - `frontend/app.js`: Replaced the last remaining native `window.prompt()` in the app (`override-domain` on **Curricula (`C`)**) with an accessible `<select>` modal (`openDomainOverrideDialog`), and switched `#global-search` live Discovery typing to `render({keepCurrent:true})` to avoid loading-state flicker.
   - `tests/test_antigravity_upgrades.py`: Added tests asserting zero native `prompt()`/`confirm()`/`alert()` dialogs across all `frontend/*.js` files, balanced CSS braces across all `frontend/*.css` files, valid featured datasets/sources via `/api/detail`, and healthy `/api/atlas/*` responses (`organizations?q=CEPT`, `infrastructure-pulse`, `changes`, `review`, `places`).
2. **Automated Checks (Post-Final Code Edit):**
   - `node --check` passed on `app.js`, `learning.js`, `school-showcase.js`, `studio-extra.js`, `studio.js`, `atlas.js`, `atlas-polish.js`, `atlas-map-worker.js`.
   - `& "C:\Program Files\ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe" .\tests\run_all_tests.py`: **62 tests run in 38.083s — `OK` (0 failures, 0 errors)** against an isolated temp DB copy on port `8766`.
3. **Full Live Browser Verification (`http://127.0.0.1:8775/`, Chromium `1440×900` Light/Dark & `390×844` Mobile):**
   - Verified **all 15 modules (`A`–`M`, `Q`, `R`)** with `0` console/JS errors, `0` failed local API/asset requests, and `0` horizontal mobile overflow:
     - `L`: Wheel scroll passthrough, India focus (`10` mapped city markers inside Survey of India boundary, zero toolbar occlusion on zoom), `Escape` popup close, `Globe` toggle, rapid navigation switching, dark-mode contrast.
     - `G`: Precision/India filters (`40 of 56`), clickable portfolio strip filters (`40 → 3`), detail pane precision banner & direct official municipal links.
     - `Q`: 5-tab single-row desktop layout, `Method selector` 2×2 controls + `/api/recommend` matches + `Copy methods to planning brief`, `STUDIO_SAFEGUARDS`, `Print / Save PDF workbook`, and Planning Brief persistence.
     - `C`: `1,103` courses across `152` semesters (`81` universities), `.curriculum-structure-grid`, and `<select id="domain-override-select">` modal (zero native `prompt()`).
     - `H` & `I`: Live search filtering in Organisations (`CEPT → 2`) and Research (`transport → 5 outputs, 9 labs`).
     - `A`, `M`, `J`, `K`, `F`: All 6 featured datasets verified, Spatial Data filtering (`1,415 → 25`) & pagination, MoSPI Infrastructure Pulse (`1,428` projects, `₹ 22,66,439 cr`), Changes, Review Queue, and Data Health/Maintenance forms.
     - `B`, `R`, `D`, `E`: Student work ORB fallbacks (`7` loaded + `3` SVG fallbacks), Facilities `Verification scope`, Digital Learning `Level` filter & reload persistence, Discovery starter & topic matches, and My Dashboard inline collection create/reload/delete.
   - Saved verification screenshots under `docs/screenshots/` (`01` through `10`).
4. **Database & Personal Data Integrity (`data/knowledge.sqlite`):**
   - `PRAGMA integrity_check` = `ok`; `PRAGMA foreign_key_check` = empty.
   - Preserved `3` original `user_favourites`, `6` user-origin datasets, `1,415` total datasets, `81` universities, `1,103` courses, `56` Atlas projects, and `0` leftover QA test collections.
- **Safety Check:**
   - Original folder (`D:\Spatial data repository\outputs\unified-planning-knowledge-infrastructure`) and live port `8765` were left completely untouched. Temporary QA server on port `8775` was stopped cleanly after checks completed.

---

## Stage 6 — Public Web Scraping Expansion & Atlas / Filter Refinement (`2026-11-30T08:00–09:08+05:30`)

### 1. Ethical Open-API & Institutional Web Scraping (`pipeline/scrape_planning_data.py`, `pipeline/ingest_scraped_data.py`)
- Harvested verified public planning data strictly from official public APIs and institutional pages (respecting 401/403 access boundaries without bypassing any gate; saved raw caches under `data/raw/scraped/` and normalized bundle `data/curated/scraped_planning_expansion_20261130.json`):
  - **Esri India Living Atlas (`livingatlas.esri.in` REST services):** India planning layers (GTFS transit routes, 13-city India Metro Rail Network GeoJSON alignments aggregated into verified MultiLineString/LineString project corridors citing DPRs/metro rail corporations, ward boundaries, climate/disaster overlays, NITI Aayog/SDG layers).
  - **ArcGIS Hub Open Data v3 & Socrata City Portals:** NYC Open Data, Chicago Data Portal (including Chicago CTA `'L'` rail lines), and DataSF urban planning/zoning/transit layers; cleaned ArcGIS Hub `envelope` extents so US county datasets are never mislabelled `"India"`.
  - **Singapore Data.gov.sg v2 API:** URA, LTA, HDB, NEA, and PUB public planning datasets.
  - **World Bank Projects v2 & Documents v3 APIs:** `48` India urban development projects (USD commitments, targets, appraisal/disclosure links) and urban research reports.
  - **CEPT CRDF (`crdf.org.in`):** `32` live-scraped urban planning & transport advisory projects.
  - **Research & Scholarly Catalogues:** OpenAlex OA works, IIHS Publications, WRI India Research, and ITDP India public posts (`131` new sourced research outputs).
  - **MIT OpenCourseWare (`ocw.mit.edu`):** `48` Department of Urban Studies and Planning (`11.*`) courses ingested under `prog-mit-ocw-dusp-11` (`81` universities, `75` programmes) + `24` MIT OCW courses and `4` public portal/API guides in `frontend/assets/digital-learning.json` (`122 → 150`).
- Created pre-expansion SQLite backups (`data/backups/knowledge-before-scraped-expansion-20261130_083537.sqlite3`, `knowledge-before-scraped-expansion-20261130_083619.sqlite3`) and ran deterministic ingestion (`PRAGMA integrity_check = ok`, `foreign_key_check = 0`, all `3` `user_favourites` & `6` user datasets preserved).

### 2. Expanded Corpus & UI Upgrades (`frontend/atlas.js`, `frontend/atlas.css`, `frontend/atlas-polish.js`, `frontend/app.js`, `frontend/index.html`, `backend/server.py`)
- **Database & Catalog Growth:** `datasets` `1,415 → 1,652`; `planning_sources` `22 → 34`; `atlas_projects` `56 → 142`; `atlas_project_geometries` `0 → 22`; `atlas_organizations` `75 → 78`; `atlas_places` `46 → 56`; `atlas_research_outputs` `22 → 153`; `courses` `1,103 → 1,151`; `digital-learning.json` `122 → 150`.
- **Atlas & Route Map Improvements:**
  - Added `atlasFormatCost(amount, currency)` in `frontend/atlas.js` to format USD/non-INR World Bank commitments cleanly without an erroneous leading `₹` sign.
  - Styled `.atlas-project-route` in crisp transit violet (`#7c3aed` light / `#c4b5fd` dark) distinct from `.atlas-india-official-outline`, enabled `routes: true` by default (bumping `nagarlens.map.preferences.v2` and expanding `Optional geometry` in `atlas-polish.js`), rendered `<g class="atlas-route-layer">` above marker circles so routes remain directly clickable, added `Corridor routes` count (`22`) in Overview pulse, and added `Zoom to corridor` inside route popups.
- **Research & Dataset Filtering:**
  - Added client-side `Publisher`, `Theme`, and `Type` (`output_type`) filters + `Reset filters` in `Research (I)` (`153` outputs).
  - Added `/api/datasets?scope=india|city` backend filtering + `LIMIT 400` facets in `backend/server.py` and `All sources` / `India focus` (`220` records) / `City portals` (`97` records) scope pills in `Spatial Data (A)`.

### 3. Final Verification (Post-Final Edit)
- **Automated Tests (`tests/run_all_tests.py`):** **67 tests run in 41.829s — `OK` (`0` failures, `0` errors)** across isolated temp SQLite (`8766`), including new `tests/test_scraped_expansion.py` and updated `tests/test_learning_library.py`; `node --check` passed on all 8 frontend scripts.
- **Live Chromium Verification (`http://127.0.0.1:8775/`):** Caught and fixed `"btn is not defined"` in `[data-action="dataset-scope"]` (`app.js`), stale `localStorage` route preference masking, and marker-hit overlap over corridor strokes; follow-up pass verified default `22` violet corridors clickable over markers (`India` zoom), `India focus` (`220 records`) & `City portals` (`97 records`) dataset filters, `48` World Bank India USD cards (`0` leading `₹` defects), Research `Publisher`/`Theme`/`Type` filtering (`16 of 153`, `12 of 153`, `2 of 153`), MIT DUSP `11.*` courses (`52` rendered in comparison matrix), Dark theme corridors contrast, `390×844` mobile layout (`0` overflow), and **`0` console / page / HTTP (`>=400`) errors**.
- Added verified screenshots `11`–`17` under `docs/screenshots/`.
- Stopped port `8775` QA server daemon cleanly; original folder and port `8765` remained untouched.

## Remaining Limitations & Known Honest Boundaries
- Three external Googleusercontent preview images in `Planning Schools → Student work` (`lh7-us.googleusercontent.com`) continue to be blocked cross-origin by their remote host (`ERR_BLOCKED_BY_ORB`); the app now intercepts these failures cleanly and displays titled schematic cards directing users to the official department page.
- `54` of `142` Atlas projects remain national/state-level (`place_id='india'`), multi-city advisory, or unmapped without city-level coordinates (`88` link to city/corridor places and `14` unique corridor projects carry `22` verified GeoJSON alignments in `atlas_project_geometries`), while records without supplied plan polygons remain honestly labelled as approximate references.
- Live external URL crawling from `pipeline/check_links.py` was not executed against the wider web; verified dates and access caveats remain explicitly surfaced on detail views.
- Survey of India outline vector attribution (`1:16m`) restricts redistribution to non-commercial terms unless official clearance is confirmed.

