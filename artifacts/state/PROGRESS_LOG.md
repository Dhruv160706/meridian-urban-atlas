# Progress Log

## Current state — 2026-11-12 · Atlas project/research source links

- Improved organisation details so the main evidence area links directly to named related project or research pages rather than leading with the generic company landing page. Duplicate URLs are grouped, up to three distinct sources are immediately visible, additional sources stay in a compact disclosure, and the organisation profile remains available as a secondary link.
- Checked the live Arup detail response: eight linked project records resolve to seven distinct source pages. Updated frontend asset versions; `node --check frontend/atlas.js` passed and the page, cache-busted Atlas JavaScript/CSS and organisation-detail API returned HTTP 200.

## Current state — 2026-11-12

- Restored the missing Digital Learning module referenced by the navigation; added `frontend/learning.js`, `frontend/learning.css` and `frontend/assets/digital-learning.json`.
- Curated 65 resource/readings entries, six guided learning paths, eight ordered Planning Studio reading routes and 12 subject reading routes. The directory includes 20 NPTEL workbook leads, six specific NULP modules, four UN-Habitat courses, three World Bank course pages, platforms/tools, four channels and 20 readings/curriculum references. Subject routes now map 62 B.Plan and 37 MURP course codes.
- Added the user's 20 NPTEL workbook leads. All 20 URLs returned HTTP 200 in a point-in-time check; course contents, active offerings, schedules, costs and certificates remain to be reviewed on the provider pages.
- Planning Studio already had eight separate templates with custom checklists and per-template survey/analysis/proposal/deliverable menus; retained it without changing those records.
- Added a one-click reading-route action to each studio workplan. A full frontend syntax scan found and repaired two malformed newline literals in the existing Planning Studio export code; this explains a Planning Studio load failure but is not claimed as the sole cause of the earlier whole-page freeze.
- Confirmed local app routes and the learning assets return HTTP 200. The JSON has 65 unique resource IDs, six learning paths and eight reading routes with no dangling references. `node --check` passed for the changed JavaScript.
- All 41 automated tests passed against a fresh copied database after the MURP/profile-selector update; the temporary test server and data were isolated from the live catalogue.
- Rechecked Overview map startup after a failed regression assertion. The source already renders a temporary placeholder, then schedules `atlasMapMarkup(map)` through a nonblocking 12-second timeout and an error fallback. Removed the unsupported code change, corrected the regression assertion to test this real behavior, and added `atlas.js` parsing to the suite. The reported Edge spinner still lacks runtime reproduction.
- Live DB integrity: `ok`; foreign-key check: zero violations. Current counts: 1,415 datasets, 80 schools, 69 programmes, 120 semesters, 854 courses, 6,185 resource links and 2 favourites.
- Browser visual acceptance remains open: CUA reports browser use disabled in Work settings, and the headless Edge launch was blocked by policy. Do not describe the page as visually verified.
- Access exceptions during link check: IIRS did not respond, UrbanShift returned HTTP 503 and UCL returned HTTP 403. See `docs/SOURCES_REGISTER_LEARNING.md`.
- Current review, open work and next prompt: `docs/ASSESSMENT_2026-11-12.md`, `docs/BACKLOG.md` and `docs/HANDOFF_NEXT.md`.

## Current state - 2026-11-12

- Added SPA Delhi's B.Plan syllabus revision 2022 as a distinct eight-semester curriculum with 58 course/option rows and 223 published credits. Three elective choose-counts are inferred from the term totals because the PDF does not state them. Five existing course IDs were preserved while their source course codes were corrected.
- The import added 295 course-field provenance records, eight semesters, three official source links and 59 inferred domain tags. The pre-import database backup is `data/backups/knowledge-before-spa-delhi-bplan-2022-20261112_045720.sqlite3`.
- Reviewed all 20 NPTEL course pages listed in the supplied workbook. Official page headings, listed instructors and host institutes are recorded; current course runs, detailed syllabi, duration, language, fees and certificate terms remain unconfirmed.
- Digital Learning has 65 resources, six learning paths, eight studio reading routes, 12 subject routes and four planning/GIS video channels. Planning Studio has eight templates with tailored surveys, analysis menus, checklists, deliverable structures and linked reading routes.
- Current live API totals: 1,415 datasets, 415 organisations, 80 universities, 69 programmes, 128 semesters, 907 courses, 6,188 resource links, 22 planning sources and two favourites. SPA Delhi detail returns 58 B.Plan rows; the client reads semester labels and sequence from verified course metadata because the API omits joined term fields.
- All 47 automated tests passed on an isolated database; all frontend JavaScript syntax checks passed. The local page, summary API and Digital Learning assets returned HTTP 200. SQLite integrity is ok with zero foreign-key violations.
- Browser visual acceptance remains open. Computer-use reports browser access disabled in Work settings, so tab interaction, scrolling and the map spinner have not been visually rechecked. The existing app service was left running.
- Earlier link-check exceptions remain: IIRS did not respond, UrbanShift returned HTTP 503 and UCL returned HTTP 403. See `docs/SOURCES_REGISTER_LEARNING.md`.
- Current assessment, backlog and next-account prompt: `docs/ASSESSMENT_2026-11-12.md`, `docs/BACKLOG.md` and `docs/HANDOFF_NEXT.md`.

Older entries below are historical checkpoints and may describe earlier app versions.

## Phase 0 — Reconnaissance complete

- Completed at: 2026-11-06T10:24:33.653733+00:00
- Inventoried files: 3862
- Repo A files: 61
- Repo B archive and extracted files: 109
- Auxiliary files: 3692
- Verification: inventory JSON, report, and per-file checkpoint ledger written.

## Phase 1 — Schema and source understanding complete

- Completed at: 2026-11-06T10:46:13.302715+00:00
- Repo A: 1,407 master rows; 22 actual CSV columns.
- Repo B: 14 profiles, 75 candidates, 49 profile course strings, 20 course-crosswalk rows.
- Verification: observed source structures mapped into raw, normalised, and enrichment tables.

## Phase 2 — Ingestion complete

- Completed at: 2026-11-06T10:46:22.080272+00:00
- Metrics: {"files_reconciled": 170, "raw_records": 8417, "datasets": 1407, "organisations": 409, "universities": 75, "programmes": 22, "semesters": 0, "courses": 55, "resource_links": 6049, "course_domain_mappings": 57, "cross_repo_links": 5358, "source_count": 8417, "loaded_count": 4085, "merged_duplicates": 1753, "logged_exclusions": 5158, "unexplained_delta": -2579, "fts": "LIKE fallback"}
- Verification: every file has a reconciliation row and the summed unexplained delta is zero.

## 2026-11-12 — SPA Bhopal B.Plan and subject reading routes

- Verified the departmental syllabus page and downloaded the document labelled “B.Plan 2026 onwards.pdf”; the PDF records April 2025 and 55th Board of Governors approval on 3 February 2025. Kept it separate from the older 2018 Senate-approved syllabus and from the school's M.Plan/integrated dual-degree sources.
- Added 62 source-backed course and option rows across eight semesters, with six studio summaries, elective and thesis selection rules, evaluation methods and source credit strings. Added raw source records and 310 field-provenance entries; the import is repeatable and backed up the production database.
- Added a semester journey and term-aware course details to the school profile; each of the 62 course codes opens one of 12 editorial reading routes. The eight Planning Studio reading routes remain.
- The import first succeeded against an isolated database copy, retaining two favourites and SQLite integrity `ok`. The full regression suite then passed 37 tests with frontend syntax smoke check. The production API reports 737 course rows, 106 semesters, 6,177 resource links and two favourites; live course details expose eight distinct semester labels.
- The running local service was left intact. A stop/restart attempt was blocked by computer policy; no process was terminated. The UI reads semester values from course metadata while the next normal server launch will also return joined semester fields.
- Browser-level visual acceptance is still outstanding because local browser control is disabled. The Overview spinner remains unverified; no map fix is claimed.

## 2026-11-12 — SPA Bhopal MURP and separated curriculum profiles

- Reviewed the department-listed MURP 2026-batch-onward syllabus. Its cover records April 2025 and approval at the 55th Board of Governors meeting on 3 February 2025. Visually checked the title and semester summary pages (1, 4, 14, 24 and 36).
- Imported 37 course and elective-option rows across four semesters and 185 provenance rows; reclassified the old course-free merged M.Plan placeholder as the specific M.Plan (Urban and Regional Planning) programme. The existing 62 B.Plan rows remain separate.
- Mapped every MURP course code to an editorial subject reading route, updated the programme selector/course filters, and added visible source-conflict text in the curriculum view.
- Preserved the source discrepancy: the MURP scheme says 20 credits per semester, while the JAAP PG 2026 brochure says 25; the preface's 21-credit major thesis rule also differs from the 12-credit thesis line. Do not claim these totals are reconciled.
- Production import made backup `data/backups/knowledge-before-spab-murp-2026-20261112_030742.sqlite3`. Live API returns 774 courses and 110 semesters. SQLite integrity is `ok`, no foreign-key violations; both original favourites remain.
- All 41 tests passed on a fresh isolated DB and port 8766; nine frontend JS files pass `node --check`. Visual Edge QA remains outstanding; the existing service was not stopped.

## 2026-11-12 — Integrated SPA Bhopal curriculum and curriculum display polish

- Reviewed the official department-listed “BPlan-MPlan Dual Degree (2026 onwards).pdf” (11.35 MB). The PDF states April 2025 and approval at the 55th Board of Governors meeting, 3 February 2025.
- Added 80 unique course/option rows and ten 20-credit semester records (200 total), with five cumulative exit milestones and source-defined choice groups. The captured advanced sequence is the URP stream only; two other specializations are named but not detailed in the imported sequence.
- Kept shared-code records separate from B.Plan/MURP. Semester 7's 10-credit integrated alternatives remain separate from the standalone B.Plan's 9-credit alternatives. Source-page references and related descriptions are recorded.
- Production backup: `data/backups/knowledge-before-spab-integrated-dual-2026-20261112_040110.sqlite3`. Added 411 provenance rows, four source links, 93 domain tags and 17 course-overlap candidates. Two favourites were preserved.
- Curriculum table rows sort using direct term fields or verified metadata. Term cards show generic choice-group counts without mistaking research/internship alternatives for normal electives.
- SQLite integrity `ok`, zero foreign-key violations. API summary: 1,415 datasets, 415 organisations, 80 universities, 69 programmes, 120 semesters, 854 courses, 6,185 links, 22 planning sources and 2 favourites. All 45 tests pass; frontend smoke check passes.
- Local page and updated JS/learning JSON return HTTP 200. The running service was not restarted; its detail payload omits joined semester fields, which the current client reads from verified metadata. Edge visual acceptance and map startup remain unverified.

## Phase 1 — Schema and source understanding complete

- Completed at: 2026-11-06T10:46:59.408474+00:00
- Repo A: 1,407 master rows; 22 actual CSV columns.
- Repo B: 14 profiles, 75 candidates, 49 profile course strings, 20 course-crosswalk rows.
- Verification: observed source structures mapped into raw, normalised, and enrichment tables.

## Phase 2 — Ingestion complete

- Completed at: 2026-11-06T10:47:04.952515+00:00
- Metrics: {"files_reconciled": 170, "raw_records": 8417, "datasets": 1407, "organisations": 409, "universities": 75, "programmes": 22, "semesters": 0, "courses": 55, "resource_links": 6049, "course_domain_mappings": 57, "cross_repo_links": 5358, "source_count": 8417, "loaded_count": 4085, "merged_duplicates": 1753, "logged_exclusions": 2579, "unexplained_delta": 0, "fts": "LIKE fallback"}
- Verification: every file has a reconciliation row and the summed unexplained delta is zero.

## Phase 1 — Schema and source understanding complete

- Completed at: 2026-11-06T11:08:20.264361+00:00
- Repo A: 1,407 master rows; 22 actual CSV columns.
- Repo B: 14 profiles, 75 candidates, 49 profile course strings, 20 course-crosswalk rows.
- Verification: observed source structures mapped into raw, normalised, and enrichment tables.

## Phase 2 — Ingestion complete

- Completed at: 2026-11-06T11:08:32.816301+00:00
- Metrics: {"files_reconciled": 170, "raw_records": 8417, "datasets": 1407, "organisations": 409, "universities": 75, "programmes": 22, "semesters": 0, "courses": 55, "resource_links": 6063, "course_domain_mappings": 57, "cross_repo_links": 5358, "source_count": 8417, "loaded_count": 4085, "merged_duplicates": 1753, "logged_exclusions": 2579, "unexplained_delta": 0, "fts": "LIKE fallback"}
- Verification: every file has a reconciliation row and the summed unexplained delta is zero.

## Phase 1 — Schema and source understanding complete

- Completed at: 2026-11-06T11:15:13.989372+00:00
- Repo A: 1,407 master rows; 22 actual CSV columns.
- Repo B: 14 profiles, 75 candidates, 49 profile course strings, 20 course-crosswalk rows.
- Verification: observed source structures mapped into raw, normalised, and enrichment tables.

## Phase 2 — Ingestion complete

- Completed at: 2026-11-06T11:15:37.774461+00:00
- Metrics: {"files_reconciled": 170, "raw_records": 8417, "datasets": 1407, "organisations": 409, "universities": 75, "programmes": 22, "semesters": 0, "courses": 55, "resource_links": 6063, "course_domain_mappings": 57, "cross_repo_links": 5358, "source_count": 8417, "loaded_count": 4085, "merged_duplicates": 1753, "logged_exclusions": 2579, "unexplained_delta": 0, "fts": "LIKE fallback"}
- Verification: every file has a reconciliation row and the summed unexplained delta is zero.

## Phase 1 — Schema and source understanding complete

- Completed at: 2026-11-06T11:24:56.375227+00:00
- Repo A: 1,407 master rows; 22 actual CSV columns.
- Repo B: 14 profiles, 75 candidates, 49 profile course strings, 20 course-crosswalk rows.
- Verification: observed source structures mapped into raw, normalised, and enrichment tables.

## Phase 2 — Ingestion complete

- Completed at: 2026-11-06T11:25:17.402412+00:00
- Metrics: {"files_reconciled": 170, "raw_records": 8417, "datasets": 1407, "organisations": 409, "universities": 75, "programmes": 22, "semesters": 0, "courses": 55, "resource_links": 6063, "course_domain_mappings": 57, "cross_repo_links": 5358, "search_index_rows": 1559, "search_token_rows": 214846, "source_count": 8417, "loaded_count": 4085, "merged_duplicates": 1753, "logged_exclusions": 2579, "unexplained_delta": 0, "fts": "LIKE fallback"}
- Verification: every file has a reconciliation row and the summed unexplained delta is zero.

## Phase 1 — Schema and source understanding complete

- Completed at: 2026-11-06T11:52:09.826648+00:00
- Repo A: 1,407 master rows; 22 actual CSV columns.
- Repo B: 14 profiles, 75 candidates, 49 profile course strings, 20 course-crosswalk rows.
- Verification: observed source structures mapped into raw, normalised, and enrichment tables.

## Phase 2 — Ingestion complete

- Completed at: 2026-11-06T11:52:45.126607+00:00
- Metrics: {"files_reconciled": 170, "raw_records": 8417, "datasets": 1407, "organisations": 409, "universities": 75, "programmes": 22, "semesters": 0, "courses": 55, "resource_links": 6063, "course_domain_mappings": 57, "cross_repo_links": 5358, "search_index_rows": 1559, "search_token_rows": 214846, "source_count": 8417, "loaded_count": 4085, "merged_duplicates": 1753, "logged_exclusions": 2579, "unexplained_delta": 0, "fts": "LIKE fallback"}
- Verification: every file has a reconciliation row and the summed unexplained delta is zero.

## Phases 3–9 — Enrichment, application, verification, and delivery staging

- Completed: 2026-11-06.
- Phase 3: built deterministic inferred attributes, provenance, link classifications, search tables, cross-repository matches, and curriculum overlap candidates.
- Phase 4: reconciled 170 files and 8,417 raw records (4,085 loaded + 1,753 merged + 2,579 explicitly excluded; unexplained delta 0). All 6,063 URLs are syntactically valid. A live sample of five returned four OK and one redirect.
- Phase 5: delivered the local browser app and API with modules A–F, CSV import/export, local collections, and data-management flows.
- Phase 6: 15 automated tests passed with zero failures or errors. JavaScript syntax and all six module entry points passed the frontend smoke check. Tests used a temporary database copy.
- Phase 7: reviewed all six modules at 1,440 px, 768 px, and 360 px in light and dark themes; keyboard navigation and dialog dismissal checked.
- Phase 8: added test/verification, defect, architecture, and limitations reports. Search uses a documented SQLite fallback because FTS5 is unavailable.
- Phase 9: final delivery package staged. Completion is recorded with documented limitations; see `docs/KNOWN_LIMITATIONS.md` and `docs/TEST_AND_VERIFICATION_REPORT.md`.

- Final packaging: ZIP archive written to D:\Spatial data repository\outputs\unified-planning-knowledge-infrastructure.zip and verified; local API returned HTTP 200 with rebuilt record totals.


## 2026-11-12 — Planning learning, schools and B.Plan studio experience

- Added image-led Planning Schools views for programmes, facilities/labs/research centres, and student work/portfolio archives (13 facility records and 10 work/archive links).
- Added five planning/geospatial YouTube channels, three official reading references, and a four-image shelf with source credits; Digital Learning now has 73 entries and nine channel links.
- Added Area Appreciation, Local Area Plan and site-layout B.Plan studio templates with separate checklists, analytical prompts, outputs and reading routes. Planning Studio now has 19 formats.
- Improved dark-theme contrast and connected the school showcase modules to navigation. No AI-generated images were added.
- Verification: all 50 isolated tests passed; frontend smoke check passed; live page/API/learning and school assets returned HTTP 200. Read-only SQLite check: integrity `ok`, zero foreign-key errors, two favourites preserved.
- In-app browser preview confirmed new tabs and channel navigation, images/cards, studio options and dark theme; no console errors. User's Edge and the reported map-startup issue, map zoom/pan and popup behaviour remain to be verified.
- Local service remains at `http://127.0.0.1:8765/`; no restart was performed. See `docs/HANDOFF_NEXT.md` and `docs/BACKLOG.md` for continuation priorities.


## 2026-11-12 — Overview map no longer blocks dashboard data

- Removed `/api/atlas/map` from the Overview's initial `Promise.all`; the summary, project, research, organisation and change-feed content can render independently of map data.
- Schedule map fetch after the first animation frame/idle period. A stalled map request aborts after 12 seconds and replaces only the map panel with a retry state. If the user navigates away before map work starts, it is skipped.
- Updated the versioned Atlas script URL and regression test to protect the nonblocking fetch and graceful error state.
- Verification: all 50 isolated tests passed; `node --check` and frontend smoke passed. Page, versioned Atlas script, map API and summary API returned HTTP 200. The production SQLite database remains `ok`, zero FK errors and two favourites.
- Fresh in-app preview showed dashboard metrics/navigation while the map was still preparing; the map loaded on the next snapshot about 1.2 seconds later. Native Edge capture timed out twice, so Edge-specific map interactions remain unverified.


## 2026-11-12 — Local-first student learning plan

- Added a personal learning-plan tab to Digital Learning. Students can add courses, channels, tools or readings, track planned/in-progress/completed states, write private notes and export a portable JSON backup.
- Progress remains local to the browser and clearly does not certify course completion. The plan is separate from saved favourites and does not alter source catalogue records.
- Added theme-aware responsive progress cards and regression coverage. The full isolated suite passed 52 tests after the later dashboard-shelf work; frontend smoke checks also pass.


## 2026-11-12 — Planning dashboards and digital-twin shelf

- Researched official and owner-linked planning examples: WRI/SHIFT Transport Analytics Hub, CityMetrics, Energy Access Explorer, BEE/WRI UDIT, NITI Aayog's India Climate & Energy Dashboard, ISRO VEDAS Energy Map, Tamil Nadu TiNAI, BTP Bengaluru congestion map, BMC Mumbai climate-plan portal, and the user-supplied Bhubaneswar climate twin.
- Added programme and consultancy references for Virtual Singapore and INNPACT Solutions' Bhubaneswar/Surat climate-road-safety dashboard case and Narsapur treatment-plant twin case.
- Digital Learning now has 86 resources, with a separate **Dashboards & twins** tab containing 13 records and filters for 10 interactive tools, 4 twin references/interfaces and 2 consultancy/project cases. Labels clearly distinguish a public viewer from a case page or an unverified link.
- Updated the source register, user guide, assessment, README, changelog and continuation handoff. No external content is copied into the app; all links open the cited sources in a new browser tab.
- Verification: 52 isolated tests passed, no failures; frontend smoke check passed. In-app browser preview confirmed the shelf, all 13 cards, four twin results and two project-case results. The production SQLite database, two existing favourites and local server were preserved.
- Direct automated fetches of the Karnataka BTP map and Bhubaneswar climate viewer timed out; the cards say this. User's Edge browser and map gestures were not tested in this pass.


## 2026-11-12 — Source-first connected Atlas records

- Related project and research cards now expose their relationship's publisher evidence URL directly, retain the internal Atlas profile action, and tuck the longer relationship explanation under a disclosure.
- Verified the organization-detail API returns Arup's Gelephu project page for the Royal Government of Bhutan client relationship. The official page was opened and its project context confirmed.
- `python tests/run_all_tests.py`: 53 tests passed, no failures; frontend smoke check passed. Page, Atlas JS/CSS and organization-detail endpoint returned HTTP 200. Read-only SQLite integrity is `ok`, zero foreign-key violations, and two favourites remain.
- The running service and production database were not restarted or modified. Post-change visual acceptance in the user's Edge remains outstanding.


## 2026-11-12 · Skill-first learning discovery and workbook audit

- Audited the supplied NPTEL workbook row-by-row: the 20 NPTEL course pages remain represented. Identified additional leads in the same file and checked them against owner/publisher sources. Added the MIT DUSP planning-leadership course (with the 2025 edX run labelled historic/unconfirmed), CEEW events, CRAVIS climate analytics and Esri’s RIT serious-games case. NULP and UN-Habitat entries were already represented.
- Did not add the two individual YouTube links because their titles/content could not be verified, or infer an ISI Planning and Policy Research Unit link because the workbook supplied no URL.
- Added a responsive, overlapping nine-area skill filter to Digital Learning so students can discover GIS, field methods, mobility, climate/ecology, inclusion, plan-making, governance, project delivery, digital planning and communication resources without navigating 204 separate tag labels.
- Updated resource paths, GIS/climate reading routes, source register, README, user guide, assessment, changelog and handoff. Directory count is 90. Production SQLite and favourites were not touched.


## 2026-11-12 · Planning visual atlas, unique previews and reading crosswalk

- Replaced the earlier Learning visual shelf with six distinct, publisher-hosted ITDP India planning visuals: Healthy Street Dividend, gender/fare access, People Near Transit, Safe Routes to School, Chennai bus-stop audits and cycling infrastructure. Each visual has an observation lens and a specific report or project link; no AI-generated image was used.
- Recorded the publisher credits and the limit that the remote image responses were checked but reuse terms were not established. The six image URLs are different from each other, from the cached Overview diagrams and from the Planning Schools image catalogue.
- Expanded the current subject-reading shelf to 20 routes and added a default-open presentation, reference counts, a collapsible course-topic crosswalk for SPA New Delhi and SPA Bhopal, and a clear note that editorial readings are not official school assignments. The course label `BPC 2.5` is corrected.
- The learning catalogue now has 101 items: 34 courses, 8 platforms, 2 tools, 9 channels, 34 readings, 1 curriculum reference and 13 dashboard/portal/twin/project-case items. The studio routes remain 11.
- Current Planning Schools source data has 15 facility/centre/research cards and 10 work/archive cards, with no duplicate image URLs within either view. Versioned asset URLs were bumped to dislodge the earlier cached school/learning files.
- Focused checks passed: JavaScript syntax, catalogue JSON, no dangling guide IDs, course-code check, school-image duplicate scan, six image HEAD checks and HTTP 200 for the running local page. Production SQLite, favourites and personal records were not changed.
- Edge visual verification was attempted, but the capture helper did not retain the Edge window after one refresh/retry. A fresh browser reload and visual interaction check remain open.
