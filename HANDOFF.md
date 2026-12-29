# NagarLens (Isolated Upgrade Build) — Handoff Guide

- **Build folder:** `D:\Spatial data repository\outputs\nagar-lens-antigravity-build-20261130-0140`
- **Original folder (left read-only & untouched):** `D:\Spatial data repository\outputs\unified-planning-knowledge-infrastructure`

---

## How to Start the Copied Application

### Option 1 — Run via Python on an alternate port (safe alongside original on `8765`)
Run from inside `D:\Spatial data repository\outputs\nagar-lens-antigravity-build-20261130-0140`:

```powershell
Set-Location "D:\Spatial data repository\outputs\nagar-lens-antigravity-build-20261130-0140"
$env:PLANNING_PORT = "8775"
$env:PLANNING_KNOWLEDGE_DB = "D:\Spatial data repository\outputs\nagar-lens-antigravity-build-20261130-0140\data\knowledge.sqlite"
python .\backend\server.py
```

*(If `python` is not on your default PATH, use the installed Python environment used during verification: `"C:\Program Files\ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe"`.)*

Then open `http://127.0.0.1:8775` in your browser.

### Option 2 — Desktop shortcut or launcher scripts (`.\open_app.ps1` / `.\start.ps1`)
Double-click **`NagarLens (Upgraded).lnk`** on the Desktop (or run `.\open_app.ps1` / `.\start.ps1` inside the copied folder). Both launcher scripts resolve relative to `$PSScriptRoot` inside the copy, default to port **`8775`** (`PLANNING_PORT`), and bind directly to the copy's `data\knowledge.sqlite` so the upgraded build can run alongside the original instance on `8765` without conflict.

---

## Key Upgrades Implemented

1. **Map & Browser Reliability (`atlas.css`, `atlas.js`, `atlas-map-worker.js`, `atlas-polish.js`, `app.js`)**
   - Clipped `.atlas-map-frame` / `.atlas-map-svg` (`overflow: hidden !important`) so zoomed ocean/map layers never bleed over map toolbars or filter pills.
   - Restored **India** focus map filtering cleanly via Web Worker Survey of India boundary containment (`check-india` / `india-points`) + explicit `country_code` propagation from `/api/atlas/map`.
   - Fixed the document wheel-scroll trap: normal scrolling passes through over the map (`Wheel off`), while `Ctrl`/`Cmd` + wheel, `+`/`−` buttons, double-click, or the `Wheel on` toggle control map zoom.
   - Removed the reactive `#module-view` `MutationObserver` in `atlas-polish.js`, added non-blocking progressive map loading across `Overview`, `Projects`, `Places & organisations`, and `Research`, deduplicated `/api/atlas/projects` fetches, and added a 15s `AbortController` timeout + monotonic `renderSeq` + `#module=` URL hash sync in `app.js`.
   - Replaced random UUID activity logging in `backend/server.py` (`/api/personal/activity`) with deterministic SHA-256 event hashing + `INSERT OR IGNORE` matching `extensions.py`.

2. **Complete Curriculum & Repository Data (`server.py`, `spab_bhopal_integrated_dual_2026.json`)**
   - Raised `/api/courses` (`LIMIT 10000`) and `/api/universities` (`LIMIT 500`) so all `1,103` courses across `152` semesters and all `81` universities load in **Curricula (`C`)** without silent truncation.
   - Aligned `data/curated/spab_bhopal_integrated_dual_2026.json` to the 20 canonical `subject_guides` and re-applied safely (`courses_updated: 80`), preserving all user bookmarks and personal records.
   - Added `.curriculum-structure-grid` cards in **Curricula (`C`)** showing per-school source counts (rows, studio/project items, choice-group items, terms, missing descriptions) with no invented credit conversions.

3. **Accessible Visual Polish & Responsive Fixes (`app.css`, `atlas.css`, `studio.css`, `learning.css`, `school-showcase.js`)**
   - Added dedicated light and dark `--btn-primary-bg` / `--btn-primary-ink` and `--atlas-forest-btn` tokens meeting WCAG AA contrast (`>= 4.5:1`) in both themes.
   - Replaced broken `ERR_BLOCKED_BY_ORB` `lh7-us.googleusercontent.com` previews in **Planning Schools (`B`) → Student work** with clean `NagarLens` illustrated fallback cards (`"Remote preview blocked by host · open official source to view gallery"`).
   - Fixed `600px` mobile clipping/truncation issues, lifted `7px–9px` `studio.css` micro-text to readable `11px–12px`, and wrapped `.learning-tabs` cleanly at desktop widths.

4. **High-Value Planning Features**
   - **Planning Projects (`G`), Places (`H`) & Research (`I`):** Added `Precision` (`Mapped` vs `Unmapped`), `India / Global` focus filter, interactive clickable `.atlas-portfolio-strip` breakdown bars, dynamic place selector in the Add Project form, precision notice banners, citation copy, `Escape` dismissal, live search filtering in **Places & organisations (`H`)** and **Research (`I`)**, and `precision`/`country` propagation in **"↓ Download this view"** CSV exports.
   - **Planning Studio (`Q`):** Added single-row 5-tab bar and balanced 2×2 **Method selector** linking spatial scale + issue + data availability to Studio workflows, methods, safeguards, `Copy methods to planning brief`, and live `/api/recommend` dataset bundles; added **Pre-submission readiness checks** (`STUDIO_SAFEGUARDS`) included in Markdown export + `Print / Save PDF workbook` (`@media print`).
   - **Curricula (`C`), Discovery (`D`), Learning (`R`), Schools (`B`), My Dashboard (`E`):** Replaced all remaining `window.prompt()` dialogs with accessible inline `#detail-dialog` modals (both collection create/delete in `E` and canonical domain selection in `C`), added Discovery topic starter grid (and flicker-free live `#global-search`), Learning `Level` filter + availability caveats, and Schools `Verification scope` filter (`Confirmed labs & centres` vs `Research clusters only`).

5. **Public Web Scraping Corpus Expansion & Filtering (`pipeline/scrape_planning_data.py`, `pipeline/ingest_scraped_data.py`)**
   - Harvested verified public records into `data/knowledge.sqlite` and `frontend/assets/digital-learning.json`: **1,652** active spatial datasets (Esri India Living Atlas, ArcGIS Hub, NYC/Chicago/SF Socrata, Singapore Data.gov.sg), **34** planning sources, **142** Atlas projects (including 48 World Bank India urban operations and 32 CEPT CRDF projects), **22** WGS84 GeoJSON corridor geometries (13-city India Metro Rail alignments + Chicago CTA), **153** research outputs (OpenAlex OA, World Bank Docs, IIHS, WRI India, ITDP India), **1,151** university courses (including 48 MIT OCW DUSP `11.*` courses under `prog-mit-ocw-dusp-11`), and **150** Digital Learning resources.
   - Fixed USD currency formatting (`atlasFormatCost`), enabled violet GeoJSON corridor routes (`#7c3aed` / `#c4b5fd`) above markers with `Zoom to corridor`, added `Publisher` / `Theme` / `Type` filters in **Research (`I`)**, and added `All sources` / `India focus` / `City portals` dataset scope filtering in **Spatial Data (`A`)**.

---

## Verification & Database Integrity

- **Automated tests (`tests/run_all_tests.py`, run after final code edit):** **67 / 67 tests passed** in `41.829s` + `node --check` passed on all 8 frontend scripts (`backend/server.py` isolated temp DB on port `8766`), including `tests/test_scraped_expansion.py`, `tests/test_antigravity_upgrades.py`, and updated `tests/test_learning_library.py`.
- **Live browser QA (`http://127.0.0.1:8775`, `1440×900` Light/Dark + `390×844` Mobile):** Verified **15 / 15 modules (`A`–`M`, `Q`, `R`)** earlier plus follow-up QA across default corridor visibility & clickability, World Bank USD formatting, Research `153` facet filtering, Spatial Data `India focus` (`220 records`) & `City portals` (`97 records`), MIT DUSP `11.*` Curricula courses, Dark corridors contrast, and mobile responsive layout with `0` console/page errors, `0` failed local HTTP requests, and `0` horizontal mobile overflow.
- **SQLite integrity (`data/knowledge.sqlite`):** `PRAGMA integrity_check = ok`, `PRAGMA foreign_key_check = []`; `3` original `user_favourites`, `6` user-origin datasets, `1,652` active datasets, `34` planning sources, `81` universities, `75` programmes, `1,151` courses, `142` Atlas projects, `22` project geometries, `78` Atlas organisations, `56` Atlas places, `153` Atlas research outputs, `0` leftover QA test collections.

---

## Screenshots Included (`docs/screenshots/`)

- `01-overview-desktop-light.png` — Desktop `1440×900` Light Overview + quick-nav bar & pathway chooser
- `02-overview-india-zoomed-light.png` — India focus map zoomed in cleanly inside clipped `.atlas-map-frame` with Survey of India outline & city markers
- `03-overview-desktop-dark.png` — Desktop `1440×900` Dark mode Overview with AA contrast
- `04-projects-detail-light.png` — Planning Projects (`G`) + interactive detail pane (`Greater Mumbai Development Plan 2034`) with precision notice & official source links
- `05-studio-method-selector.png` — Planning Studio (`Q`) 5-tab strip & interactive 2×2 `Method selector`
- `06-schools-student-work-fallback.png` — Planning Schools (`B`) `Student work` clean SVG fallback for ORB-blocked remote previews
- `07-mobile-390-overview.png` — Mobile `390×844` Overview layout
- `08-mobile-390-map.png` — Mobile `390×844` stats, map toolbar, and layer toggles
- `09-infrastructure-pulse.png` — National Infrastructure Pulse (`M`) MoSPI sector snapshot & charts
- `10-studio-planning-brief.png` — Planning Brief Canvas (`Q`) populated from `Method selector`
- `11-india-metro-corridors-overview.png` — India Overview with default-visible violet metro corridors (`22`), `Corridor routes` count, and Survey of India outline
- `12-india-corridor-route-popup.png` — Corridor route popup (`Dehradun–Haridwar–Rishikesh corridor`) with DPR geometry source & zoom control
- `13-projects-world-bank-india-usd.png` — World Bank India projects (`48`) showing clean USD budget formatting (`300 USD million`) without `₹` prefix collision
- `14-research-filtered-153.png` — Research (`I`) filtered by Publisher (`IIHS`, `16 of 153 sourced outputs`)
- `15-spatial-data-india-focus-220.png` — Spatial Data (`A`) filtered by `India focus` (`220 records`, `Agra Metro Route`)
- `16-overview-india-dark-corridors.png` — Dark mode India Overview showing `#c4b5fd` corridor styling & AA contrast
- `17-overview-mobile-390.png` — Mobile `390×844` dark Overview layout with `0` horizontal overflow

---

## Remaining Limitations

- Three remote `lh7-us.googleusercontent.com` student-work previews are blocked cross-origin by the remote host and use the local schematic fallback linking to the official department page.
- Out of `142` Atlas projects, `88` carry city/corridor place references (`14` unique corridor projects spanning `22` verified WGS84 GeoJSON alignments), while `54` national/state programmes, multi-city advisory studies, and unlocated records remain intentionally unmapped or country-scoped pending official site boundaries.
- Survey of India `1:16m` outline vector carries non-commercial redistribution terms (`Map key & location accuracy`).
- Live external URL crawling (`pipeline/check_links.py`) was intentionally not executed; stored verification dates remain visible in record drawers.
