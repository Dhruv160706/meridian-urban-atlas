# Planning Intelligence Atlas upgrade — 11 November 2026

- Preserved the A–F spatial catalogue, planning school/curriculum, discovery, personal library, and data management views under a Library navigation group.
- Added five main views: Projects; Places & organisations; Research; What changed?; and Review queue.
- Added SQLite tables for places, institutions, projects, research outputs, typed links, source-backed field history, review items, and dated update events. The migration runs idempotently when the local server starts.
- Seeded three India project profiles, eight organisation profiles, five report/guidance/statistics references, five places, three approximate reference coordinates, and explicit cross-links. Current status is only marked where the primary source supports it; the BMC project stays Status Unclear because its official source is a 2025 snapshot.
- Added an offline coordinate-grid map and synchronized project list. The first-party source set does not provide project route geometry, so the app draws no route lines or site polygons. The map makes no tile requests.
- Added a project entry form, source-required update form, filterable monthly digest, and human review actions. Atlas records can be favourited and included in collections.
- Added documentation for sources, access failures, scope boundaries, review steps, and data handling in `ATLAS_SOURCE_REGISTER.md` and `ATLAS_USER_GUIDE.md`.

## Startup freeze and curriculum follow-up

- Fixed a front-end observer feedback loop that prevented the browser from painting the overview while local API requests succeeded. The observer now pauses during enhancement, status text is only rewritten when it changes, and personal-record synchronization starts after the first render.
- Advanced the versioned app asset tags. The post-fix overview loaded in the in-app Chromium browser at `127.0.0.1:8765`; a post-fix Edge review remains unverified.
- Enriched the existing Melbourne university candidate with its 2026 Urban Planning sample-plan programme and nine course rows. Its candidate ID was preserved; the source is marked partly verified because the page is a sample course plan.
- Created the pre-update SQLite backup at `data/backups/knowledge-before-global-schools-20261111_203347.sqlite3`; the backup and live database both pass SQLite integrity checks.
- The isolated suite passed 28 tests, including personal-library export/import and backup coverage. JavaScript syntax checks passed for the application and Atlas enhancer.

## Official-source curriculum pass — USP and UNAM

- Resolved the existing queued São Paulo record to FAU-USP and retained its university ID. The official FAU-USP planning-area page and current Janus catalogue support a partly verified programme profile and nine discipline entries.
- Left USP credits and term placements blank because the captured Janus list does not provide them.
- Added a partly verified UNAM Maestría en Urbanismo profile from the official programme pages and 2027-1 admissions guide. The guide confirms four full-time semesters and four fields; no course rows were added because no current course-offer list was located.
- Applied the reviewed manifest to the live SQLite catalogue after staging and repeat-application checks. The change added one university, updated one existing candidate, added two programmes, nine courses and five source links. Existing favourites remain at two.
- The live API reports 79 institutions, 28 programmes and 95 course rows. Pre-change backup: `data/backups/knowledge-before-global-schools-20261111_205505.sqlite3`.

## Evidence and limitations

- The NCRTC commissioning update supports completion of the corridor balance sections and Meerut Metro in February 2026.
- BMC's 2025 Civic Diary reports the Mumbai Coastal Road work in progress at 92% and gives an estimated cost. Current status is not asserted; the item is in the review queue.
- The NIUA PDF returned HTTP 403 and the NCRTC annual report PDF timed out when opened. Both rows remain `Needs Review`; no source text was copied.
- OpenStreetMap Wiki reference coordinates are marked approximate and attributed. No street-level or project-alignment coordinates were invented.
- The project dataset is a small, India-first seed, not a national/global census. No API ingestion connector or automatic monthly crawler is enabled.

## Curriculum reconciliation and startup follow-up · 11 November 2026

- Extended the source-backed curriculum catalogue to 80 institutions, 68 programmes and 675 course/option rows, with 98 semester labels. The audit now covers 58 institutions (20 verified, 38 partly verified); 22 candidates remain queued. The cited enrichment manifest contains 46 programme profiles. Existing candidate identifiers and the two saved favourites were preserved.
- Added sourced programmes and curricula for Anna University (29 course rows), Jamia Millia Islamia (23), Politecnico di Milano (34), Cardiff University (19 across two degrees), IIHS (120 across two degrees), University of Copenhagen (21), NIT Raipur (24), and NIT Warangal (20 semester course/slot rows plus 25 unsequenced elective options). Existing records at NIT Rourkela and NIT Tiruchirappalli were also enriched in the live data. Source-native credits and optional course pools are preserved without converting or summing alternatives.
- Corrected importer behavior so exact-name queue stubs can be promoted without changing their IDs; multiple programmes under one institution are retained; repeat imports do not duplicate course rows; and missing source terms clear stale semester assignments and orphaned elective placeholders.
- Added the official NIT Kurukshetra Senate approval of a 2026–27 M.Plan scheme to its existing review-queue record. The candidate stays queued because a current public course-level curriculum was not located; no programme or course rows were invented.
- The startup repair still renders Overview before map construction, avoids the Atlas mutation-observer feedback loop, and defers personal-library syncing until after first paint. The live local API and `/api/summary` respond successfully; the page previously rendered in in-app Chromium. Edge-specific visual review remains open. NIT Warangal’s required urban transportation planning course and regional land-use transport elective are searchable from the app API.
- Data-only changes were followed by SQLite integrity checks and a repeated staged application; the repeat added no rows. The live API returned HTTP 200 with the final counts. The two existing favourites remain unchanged. A fresh full database snapshot is recorded in `data/backups/knowledge-current-curriculum-audit-20261111_231012.sqlite3`.
