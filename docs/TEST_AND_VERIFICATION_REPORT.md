# Test and Verification Report

## Atlas relationship evidence links · 12 November 2026

- Added a source-first relationship-card renderer for connected Atlas projects and research outputs. Relation explanations are collapsed on demand; profile navigation stays available.
- The isolated full suite passed **53 tests**, including a new API/frontend regression check that the Royal Government of Bhutan → Gelephu relationship exposes Arup's project URL. The frontend smoke check passed.
- Local page, versioned Atlas JS/CSS and organization-detail endpoint returned HTTP 200. Read-only production SQLite checks: integrity `ok`, zero foreign-key errors, two favourites. No live database write was made.
- The user's Edge screenshot predates this edit; post-change Edge rendering remains unverified.

**Run date:** 11 November 2026  
**Result:** The earlier full suite passed. Current continuation checks for frontend syntax, concept-view rendering and live asset responses passed; the current edits have not received a new visual browser review. Atlas and curriculum source limits are documented in [Known Limitations](KNOWN_LIMITATIONS.md).

## Automated checks

- Earlier automated suite: **28 tests passed; 0 failures; 0 errors** before the latest Planning Studio concept-explorer and curriculum-label refinements.
- Frontend smoke check: JavaScript syntax and all seven Library module entry points passed; `studio.js` and `atlas-polish.js` also pass `node --check`.
- Isolated API server startup: **547.54 ms** in the latest recorded run.
- Tests used a working copy of the SQLite database; the live database was not used by the test suite.
- Atlas checks cover seeded source labels and approximate geometry, review actions, project creation and sourced updates, audit history, search, favourites, and invalid status rejection.
- Refresh-preservation check covers favourites, collection items, user-created catalogue records, Atlas decisions/history, reviewed planning sources, and replay of an audited edit to an existing dataset.

## Staged refresh check

The reconnaissance and full ingestion pipeline ran against the staged copy of the app and its database. The rebuild produced **1,407 datasets, 75 university candidates, and 55 courses**, with a **zero unexplained reconciliation delta**. The existing favourite remained, Atlas seeded three project rows and six review items, and the replacement SQLite database passed `PRAGMA integrity_check` (`ok`). Temporary snapshot/build files were removed after the successful database swap. This did not rebuild or replace the live database.

## Data and evidence checks

- Atlas project, organisation, research, and place records expose source dates and verification labels. Seed coverage is intentionally small and India focused.
- The NCRTC commissioning update supports the corridor/Meerut Metro completion records. Mumbai Coastal Road South remains `Status Unclear`, based on a 2025 BMC snapshot and queued for a current-status check.
- The NIUA PDF returned HTTP 403 and the NCRTC annual-report PDF timed out during review; both remain `Needs Review`.
- Approximate city/country map points are labelled and attributed. No project route or site geometry was invented, and the offline map makes no tile requests.
- No background crawler is installed. Monthly changes are dated events added from sourced evidence; the review queue holds open checks.

## Existing Library coverage

The original spatial catalogue, planning school/curriculum tools, Discovery, saved library, and data management remain available under Library. The current source catalogue contains 1,415 datasets, 78 school records, 25 programmes, 77 courses, seven semester/quarter labels, and 6,081 resource links. Nine Pretoria module rows carry source-backed period labels; remaining missing fields stay explicit. The available curricula data yields one exact overlap candidate. Search uses persistent index/token tables and deterministic typo correction; this local SQLite build does not provide FTS5, BM25, Boolean search, or semantic ranking.

## Visual and interaction review

The live app was reviewed in a browser at the default desktop viewport and a **390 × 844** phone-sized viewport. Projects, Places & organisations, Research, What changed?, and Review queue loaded; global search returned project and place matches; the inherited Library A loaded its 1,407-record catalogue and 20 planning sources. The header and main content remained usable at the narrow width, with the navigation strip horizontally scrollable. Automated screenshot capture is not included.

## Follow-up state check · 11 November 2026

- Live API reports SQLite local mode with 1,415 datasets, 22 planning sources, and two saved favourites. Atlas counts are 48 projects, 62 organisations, 19 research outputs, 32 places, and 27 research hubs.
- Current local database counts: 78 schools, 25 programmes, 77 courses, and seven source-backed semester/quarter labels. The global enrichment manifest records source URLs and scope notes; a pre-update SQLite backup is stored in `backups/`.
- Added an independent Planning Studio with three transparent teaching models and local scenario/reflection persistence. The atlas key now sits outside the zoom canvas, and map layers/popup content are more compact.
- Added the Smart Cities Mission Data Portal and Overture Maps building footprints to both the spatial-data catalogue and planning-source library after checking official portal, schema, access, and licensing documentation. Large source files were not copied into the app.
- `node --check` passes for both frontend scripts. The live app shell references the current versioned assets, and the Places & organisations renderer contains no stale `data.items` reference.
- The 28-test automated suite passed in this follow-up. A fresh visual Edge review was unavailable because this session's Work setting disables browser control; the local app API is responding and should display the updated front-end after Edge refreshes the page.

## Current continuation check · 11 November 2026

- Added a source-backed Planning Studio concept explorer with six cards. A targeted render check confirmed all six concepts, field-note export and the handoff into a scenario lab.
- Source-backed course term labels are now counted and displayed even when supplied in the course's verified metadata rather than only through the semester relation.
- All frontend JavaScript files passed `node --check`. The running local API and versioned Planning Studio HTML, JavaScript and CSS returned HTTP 200; the database remains in local SQLite mode with 78 schools, 77 courses, 1,415 datasets and two saved favourites.
- No new full-suite run or visual Edge review was performed for these latest changes. Browser control is disabled in the current Work settings; the app should load the versioned assets after a page refresh.

## Planning Brief Canvas continuation · 11 November 2026

- Added a third Planning Studio view with eight prompts, live preview and progress, local autosave, source-linked concept attachment, and Markdown export.
- A focused JavaScript VM smoke check passed for prompt rendering, editing the place field, updating the preview, persisting a draft to the existing local-storage key, and exporting the attached idea lens.
- The full isolated suite passed **28 tests**; frontend syntax and library-entry smoke checks passed. The suite copied the SQLite database; the live database and saved library were not modified.
- Visual browser review remains unconfirmed in this session. The new stylesheet and script are versioned in the app shell so a refresh retrieves them.


## Map clutter refinement · 11 November 2026

- City-reference markers no longer display linked-record totals or scale their rings by the number of related records; counts remain in the click preview. Numeric symbols are reserved for spatial-data clusters.
- Shortened SVG hover labels and map-preview caveats. Zero-value categories are omitted from the preview, and country-level India reference points are excluded from India focus and GIS export.
- All frontend JavaScript files passed `node --check`. The full isolated suite passed **28 tests**; it used a copied database and did not modify the live SQLite database.
- The local API reports 1,415 datasets, 78 school records, 77 course rows and two saved favourites. The current app shell and versioned Atlas, application and stylesheet assets returned HTTP 200.
- Visual Edge review could not be completed: the computer-control bridge did not retain the Edge window after launch. No claim of visual browser review is made for this refinement.

## Overview loading fix · 11 November 2026

- Reproduced the startup path in source: the Overview awaited map construction before inserting any dashboard content. The six Atlas API calls responded successfully during the live check (8–293 ms); the four local boundary and imagery manifests also returned HTTP 200.
- Overview content now appears first; the map and visual archive populate independently. Map setup has a 12-second fallback with a retry action.
- All frontend JavaScript files passed `node --check`; the isolated automated suite passed **28 tests**. The suite used a copied database.
- The live app shell and new Atlas/CSS asset versions returned HTTP 200. The live API still reports two favourites and SQLite local mode.
- The supplied Edge screenshot showed the pre-fix loading state. Computer control could not retain an Edge window for a post-fix screenshot, so visual verification in Edge remains outstanding.

## Startup freeze diagnosis and curriculum continuation · 11 November 2026

- Root cause of the persistent `Loading… Reading local source records` screen: the Atlas enhancer observed mutations inside `#module-view`, then rewrote map status labels on each observer callback. Those text writes triggered the same observer repeatedly and starved browser rendering even though the local API was responding. Status labels now update only when their text changes, and the observer disconnects while applying enhancements.
- The app renders its saved overview before syncing personal records; the sync now runs in idle time and refreshes the visible view only if saved data differs. Versioned asset tags were advanced so a normal refresh retrieves the fix.
- Opened the live app at `127.0.0.1:8765` in Codex's in-app Chromium browser after the fix. The overview populated with Atlas data and map labels and remained navigable. This verifies the app in Chromium; a post-fix Edge session was not available, so Edge-specific verification is still outstanding.
- The live API responds in local SQLite mode with 1,415 datasets, 78 universities, 26 programmes, 86 courses, 13 semester labels, 22 planning sources, and two favourites. `PRAGMA integrity_check` on the live database and the pre-enrichment backup returned `ok`.
- Added nine source-backed courses for the existing Melbourne candidate, preserving its ID and marking the profile partly verified. The pre-update database backup is `data/backups/knowledge-before-global-schools-20261111_203347.sqlite3`.
- Existing personal-library JSON/CSV export, SQLite backup, and safe merge-import paths were verified by the isolated suite, including repeat-import idempotence and preservation behavior. The full isolated suite passed **28 tests**; the live database was not used by the suite. `node --check` passed for `frontend/app.js` and `frontend/atlas-polish.js`.

## Official-source curriculum pass · USP and UNAM · 11 November 2026

- Resolved the queued “São Paulo” candidate to the University of São Paulo's Faculty of Architecture and Urbanism and Design (FAU-USP), keeping the existing university ID. The official FAU-USP page identifies its Urban and Regional Planning concentration; the public Janus catalogue lists nine disciplines for concentration area 16139.
- Added those nine official catalogue entries without assigning credits or semester placements that the listing does not show.
- Added UNAM's Maestría en Urbanismo as a partly verified programme profile. Its latest located 2027-1 admission guide confirms in-person delivery, four full-time semesters and four fields of knowledge. No current semester course offer was located in the reviewed sources, so its course list remains empty.
- Applied the manifest to an isolated database copy first. A repeat application added no duplicate rows; SQLite quick check returned `ok`, the USP candidate ID stayed unchanged, and both existing favourites remained. The live apply then added one university, updated one candidate, added two programmes and nine courses, and created five source links.
- Live API now reports 1,415 datasets, 79 universities, 28 programmes, 95 courses, 13 semester labels, 22 planning sources, 11 sources pending review, 6,087 resource links, and two favourites. The profile records are searchable by USP course code and UNAM name.
- Pre-change live database backup: `data/backups/knowledge-before-global-schools-20261111_205505.sqlite3`. The earlier **28-test** suite remains the code verification run; this data pass was verified through isolated application, repeat-application checks, live API lookups, and `PRAGMA integrity_check` on both the live database and pre-change backup (`ok`).

## Curriculum reconciliation and startup follow-up · 11 November 2026

- Live `http://127.0.0.1:8765/api/summary` returned HTTP 200 in local SQLite mode: 1,415 datasets, 80 universities, 68 programmes, 98 semesters, 675 courses, 6,174 resource links, 22 planning sources, 11 sources pending review, and two favourites.
- The live SQLite database returned `PRAGMA integrity_check = ok`. The 22 remaining queued candidates include NIT Kurukshetra with an official 58th Senate meeting source link for its AY 2026–27 M.Plan approval. Its status remains queued, with no unsupported curriculum rows.
- Existing personal favourites remain the SVAMITVA record and the deprecated Oxford healthcare accessibility record. No automated suite was rerun for this data-only curation pass.
- The fresh full database backup is `data/backups/knowledge-current-curriculum-audit-20261111_231012.sqlite3`; SQLite integrity, programme/course counts, resource-link count, status totals, and both saved favourite IDs matched the live database. The 25 Warangal professional-elective options are present without semester placement or individual credit values.
- Browser verification from the prior startup repair confirmed a populated Overview in in-app Chromium. A post-fix Edge-specific visual check is still outstanding.
