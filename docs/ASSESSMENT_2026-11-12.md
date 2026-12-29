# NagarLens current assessment — 12 November 2026

## Executive assessment

The local service, API and SQLite store are responding and healthy at the data layer. An in-app browser preview verified the new Planning Schools, Digital Learning and Planning Studio views, including tab switching and dark theme. The map is now separated from dashboard loading and starts after first paint. The in-app preview showed the dashboard and navigation before the map, and the map loaded on the next snapshot. This does not establish Edge behaviour; map zoom/pan, popups and the earlier Edge-specific startup hang still need direct acceptance.

The live summary contains 1,415 spatial datasets, 415 organisations, 80 universities, 69 programmes, 128 semesters, 907 course/option rows and 6,188 resource links. SPA Delhi now has a separate 58-row B.Plan profile across eight semesters, with 223 published credits. SPA Bhopal retains separate B.Plan (62), MURP (37) and integrated URP dual-degree (80) records. Both saved favourites remain. SQLite integrity is ok and the foreign-key check is clear.

## Evidence by area

| Area | Current condition | Evidence and limits |
|---|---|---|
| School labs and student work | Image-led exploration views implemented; visual QA remains open | 15 facility, centre and research-group records plus 10 student-work/portfolio entries. The current data has no repeated image URL within either view; source cards distinguish official imagery, project visuals and NagarLens topic diagrams. Edge image loading still needs review. |
| Local service | Responding | `GET /` and `GET /api/summary` returned HTTP 200 at `127.0.0.1:8765`. |
| Local database | Healthy at check time | SQLite integrity check ok; no foreign-key violations; 1,415 datasets, 80 universities, 69 programmes, 128 semesters, 907 courses and 2 saved favourites. |
| Digital Learning | Broad planning resource directory; source currency still needs ongoing review | 101 entries: 34 courses, eight platforms, two tools, nine video channels, 34 readings, one curriculum reference and 13 dashboard/portal/twin/project examples. It has six guided paths, 11 studio reading routes and 20 subject routes. The reading tab opens the subject shelf by default and shows SPA New Delhi and SPA Bhopal curriculum-topic links as editorial crosswalks, not assigned readings. Six distinct source-hosted ITDP visuals carry planning prompts and specific report/project links; publisher reuse terms remain unverified. The local-first learning plan tracks progress and private notes with JSON backup. The 20 NPTEL workbook pages have official page titles, listed instructors and host institutes; active runs and course terms remain unconfirmed. |
| Planning Studio | Expanded B.Plan field-studio coverage | 19 distinct formats, including Area Appreciation, LAP and site layout; all added formats have tailored study sequences, checklists, analysis prompts and outputs, with matching editorial reading routes. Confirm all legal requirements locally. |
| Curriculum library | Source-backed India coverage has grown; global coverage remains incomplete | 80 institutions, 69 programmes and 907 course/option rows. SPA Delhi B.Plan has 58 rows, eight semesters, eight studios and a 223-credit source total from the 2022 syllabus revision. SPA Bhopal retains B.Plan (62/eight), MURP (37/four) and integrated URP (80/ten). Elective pools remain alternatives; three Delhi choose-counts are inferred from published term totals because the PDF does not state them. All 20 subject routes now have selected SPA Delhi course-topic links and SPA Bhopal course links where available; they remain editorial recommendations, not official reading lists. MURP credit and thesis-rule conflicts remain visible and unresolved. |
| Atlas / maps | Rich features, visual QA remains material | Map routes, outlines and overlays exist, but current performance, label collision, geometry precision, map startup and Edge interaction require fresh browser testing. A centroid or generalized boundary must not be presented as project-level precision. |
| Source health | Mixed and point-in-time | The 20 NPTEL course pages were opened on 2026-11-12; official headings, instructors and host institutes were recorded. Current runs and course terms were not confirmed. NULP and UN-Habitat sources were also reviewed. IIRS did not respond, UrbanShift returned HTTP 503 and UCL returned HTTP 403 in earlier checks; these statuses do not establish permanent outages. |
| User saves | Local-first | Existing favourites are in the local database and mirrored to browser storage. Learning saves use the existing planning-source favourite type and store the original HTTPS URL so the dashboard can reopen it. |
| Browser visual acceptance | Partially verified in an in-app preview | Planning Schools tabs, Digital Learning channel action, studio exercise options, credited image cards and dark theme rendered; browser console had no errors. User’s Edge window, phone layout, scrolling, map zoom/pan, popups and the earlier startup hang remain unverified. |
| Overview map startup | Improved; Edge acceptance remains open | Map API requests now start after the dashboard’s first paint; the request has a 12-second abort and map-only fallback. A fresh in-app preview showed navigation before the map and the map loaded on the next snapshot. The historical Edge hang was not reproduced directly; Edge-specific acceptance is still required. |
| Curriculum detail endpoints | Data verified; visual check outstanding | The live university detail API returns SPA Delhi course rows, but it omits joined semester labels and sequence values. Each course retains verified semester metadata, and the current client reads that fallback. SPA Delhi now returns 58 B.Plan rows; SPA Bhopal still returns 62 B.Plan, 37 MURP and 80 integrated rows. |

## Latest verification snapshot

- Full isolated suite: 53 tests passed, no failures/errors; frontend smoke check passed. The runner used a disposable database and did not modify production data.
- Atlas relationship check: the Royal Government of Bhutan profile returns the Gelephu project relationship with the exact Arup project URL; the new Atlas JS/CSS, page shell and detail endpoint return HTTP 200. Visual Edge acceptance after this change remains open.
- Live `127.0.0.1:8765` checks: page, summary API, learning JS/CSS/JSON and school showcase JS/CSS all returned HTTP 200.
- Read-only SQLite checks: integrity `ok`, zero foreign-key errors, two favourites preserved.
- In-app browser preview: school tabs, learning channel navigation, Studio exercise options and dark theme rendered. After the reliability change, a fresh page showed the dashboard/nav while the map placeholder remained, then the map and its 27 mapped references loaded on the next snapshot about 1.2 seconds later. Direct Edge capture timed out twice; map zoom/pan and popups remain unverified there.

## Changes made in this pass

- Updated Atlas **Connected records** so project/research relationships expose direct, source-backed information links; internal NagarLens profiles remain available and longer relation notes are tucked into a disclosure. Organisation details now feature named direct project/research pages first, group duplicate source pages and retain a separate organisation-profile link. Links are scheme-checked and have safe new-tab attributes.
- Added 13 dashboard, geospatial portal, digital-twin and consultancy-case links to Digital Learning. India examples include the user-suggested Bengaluru traffic map and Bhubaneswar climate map, BMC Mumbai's climate-plan portal, NITI Aayog's ICE Dashboard, ISRO VEDAS Energy Map and Tamil Nadu's TiNAI; WRI/SHIFT mobility, CityMetrics and Energy Access Explorer add other comparisons. Singapore's Virtual Singapore is labelled a programme reference, and INNPACT examples are labelled provider-reported cases.
- Added a dedicated **Dashboards & twins** tab, a hero shortcut, filters for interactive tools/digital twins/project cases, publisher-source links, action labels and a note that external data are not mirrored or live-refreshed. User-supplied map endpoints that could not be fetched are explicitly marked unverified.

- Added a three-view Planning Schools explorer for programmes, labs/centres/research groups and student portfolios/work, supported by 13 facility entries and 10 university work/archive links with sourced images or clearly labelled city-context photography.
- Added a four-image learning shelf using two original planning diagrams and two licensed city photographs; each image shows its credit and links to the source. No AI-generated image assets were introduced.
- Added five planning/geospatial video channels, updated the visible tab to “YouTube & video channels”, and provided a one-tap path from the learning hero to the channel list.
- Expanded the B.Plan studio menu with Area Appreciation, Local Area Plan and site-layout exercises; added separate reading routes and three official reading references on heritage, resilience and people-centred smart cities.
- Improved dark-mode contrast in shared tokens and added theme-aware treatments for the new image galleries.

- Added an offline-first Digital Learning module that loads its small local JSON file only when opened; it does not wait for course-provider sites.
- Added six guided learning paths; resource tabs for courses, platforms/tools, video channels and recommended reading; search and subject/provider filters; provenance and availability notes; safe external links; and persistent save controls.
- Added eight sequenced reading routes matched to the eight Planning Studio formats, with an explanation that they are editorial starting points rather than official course syllabi. The source register now lists each suggested sequence and its publisher links.
- Connected every Planning Studio workplan to its matching reading route with a direct action, clearing unrelated library filters as it opens.
- Repaired two malformed newline literals in Planning Studio export code that made `studio.js` fail JavaScript parsing; added this file to the automated frontend smoke check.
- Added a regression check for the existing nonblocking Overview map task and a syntax check for `atlas.js`; this is diagnostic coverage, not a confirmed spinner fix.
- Added the 20 course leads and URLs from the supplied NPTEL workbook. Opened all 20 official course pages and recorded their displayed course title, host institute and listed instructor(s). Corrected workbook title aliases where they differed; current run, syllabus detail, language, duration, fees and certificate terms are not claimed.
- Added a compact host-institute and faculty line to NPTEL course cards. The source-note text marks these records as partly verified and states which details remain unknown.
- Added 45 additional India/global resources: six specific NULP learning modules, four UN-Habitat public-space courses, three World Bank course pages, tools, platforms, channels and publisher-linked reading references. Entries distinguish official course descriptions, editorial recommendations, channel leads and access issues.
- Added a local dashboard route for saved learning links, so an item saved from the learning view opens its source URL rather than an invalid database detail page.
- Added responsive styles, keyboard-visible focus states and reduced-motion handling for the new module. No generated images or mirrored course materials were added.
- Imported the SPA Bhopal “B.Plan 2026 onwards” curriculum: 62 sourced course options, eight semester records, course-level provenance, six studio summaries, source links and inferred domain mappings. Preserved elective choices, thesis alternatives and the extra-credit subject as distinct records.
- Added a semester-by-semester visual journey in the SPA Bhopal school profile and semester-aware course detail pages; each profile includes the evaluation method, studio focus, selection note and original-source link.
- Added 12 subject reading routes and linked all 62 B.Plan course codes to one editorial route. Routes draw from the existing publisher-linked reading catalogue; the UI says these are not the school's official required readings.
- Archived the 8.5 MB official PDF locally and added a school source register. The import backs up the local database before writing, records raw source rows, adds 310 field-provenance rows, and preserves the two existing favourites.
- Added the separate, department-listed MURP 2026-batch-onward scheme: 37 course/options, four semesters, 185 field-provenance rows, source links, three planning labs, elective groups, major fields and exit route. Updated the older empty, merged M.Plan placeholder to the source-specific M.Plan (Urban and Regional Planning) programme.
- Expanded the 12 editorial subject routes to cover all 62 B.Plan and 37 MURP codes. Added a programme selector and per-programme curriculum render so the B.Plan and MURP terms/course rows remain distinct.
- Added a visible MURP credit-source note. The 2026-batch PDF states 20 credits each term, but the separate JAAP PG 2026 brochure states 25; the preface's 21-credit major thesis rule also differs from the 12-credit thesis line.
- Archived the 4.95 MB official MURP PDF. The repeatable import writes raw source rows and 185 field-provenance entries, adds official links, and preserves personal data. The pre-import backup is `data/backups/knowledge-before-spab-murp-2026-20261112_030742.sqlite3`.
- Added the official integrated B.Plan–M.Plan URP curriculum as a distinct record: 80 rows over ten 20-credit terms, five cumulative exit milestones and source-defined choices. The sequence contains only the detailed URP stream. Its semester 7 10-credit routes remain separate from the standalone B.Plan's 9-credit routes.
- Added SPA Delhi's department-listed B.Plan syllabus revision 2022 as a separate 58-row, eight-semester curriculum. It reconciles to the PDF's 223-credit grand total after one choice from each of three option pools; the PDF does not publish those choose-counts. Preserved five existing course IDs while updating their codes and retaining their old profile codes as aliases.
- Updated curriculum term ordering to fall back to verified metadata, and made term cards count generic choice groups so thesis/internship alternatives are not mislabelled as electives.
- The production SQLite schema was not changed; the existing normalized tables were populated and the record metadata was extended.

## Verification performed

- Local app routes: the page, summary API, learning JS/CSS and learning catalogue returned HTTP 200 after import.
- Catalogue: JSON parses; the current 101 entries have required fields and valid HTTPS destinations; the 13 dashboard records have source/access notes, distinct group tags and no duplicate IDs. The 20 NPTEL pages have distinct provider metadata, and paths and reading routes have no dangling references.
- JavaScript parser: `node --check` passed for `frontend/learning.js` and `frontend/app.js`.
- Course URLs: all 20 NPTEL course-detail pages were opened on 2026-11-12. Page title, institute and instructor were recorded; the current-run and credential conditions remain unverified.
- Official course detail: NULP course pages were reviewed for GIS property survey, inclusive green economy, river restoration, heritage/climate, climate investment and urban governance using ICT. UN-Habitat Learn lists self-paced public-space courses on introductory learning, city-wide assessment, site assessment and digital-game-based co-design; its public catalog supplies durations and course terms, while starting a course redirects to sign-in.
- Other official links: most checked pages returned HTTP 200. IIRS did not respond; UrbanShift returned HTTP 503; UCL returned HTTP 403. Details are in `SOURCES_REGISTER_LEARNING.md`.
- Automated regression suite: all 47 tests passed on an isolated database; no writes were made to the production database by the suite.
- Post-change: all frontend JavaScript syntax checks pass. The production page, summary API, learning JS/CSS and learning catalogue returned HTTP 200. SQLite integrity is ok with zero foreign-key violations; 2 saved favourites remain.
- Live curriculum API check: SPA Delhi university search and detail returned HTTP 200 with 58 B.Plan rows; the returned rows contain per-course term metadata although joined semester fields are omitted. SPA Bhopal still returns 62 B.Plan, 37 MURP and 80 integrated rows. Live summary: 907 courses, 128 semesters, 6,188 resource links and 2 favourites.
- The SPA Bhopal subject-guide mapping covers all 99 unique course codes across its three curricula. Every SPA Delhi course row points to an existing editorial subject route; the school-specific assigned readings are not inferred.
- The subject-guide catalogue covers all 99 unique course codes represented in the B.Plan, MURP and integrated curricula; shared codes point to the same editorial route. The integrated import validated its ten 20-credit terms and preserved two favourites.
- Overview map check: the renderer schedules `atlasMapMarkup(map)` through a timeout-bounded promise and supplies an error state. Automated regression check added; Edge visual/interaction confirmation remains open and the spinner is not claimed fixed.
- In-app browser visual acceptance now confirms the Digital Learning dashboard shelf, 13 cards, the twin/case filters, and 4 twin results. User Edge rendering and map interactions remain unverified; the running service was left up and was not restarted.
- Save API round-trip: a temporary learning source was saved and deleted; the pre-existing favourite count remained 2.

## Highest-value next work

1. Complete browser acceptance when computer access is available: check tab switching, scroll, search/filter, NPTEL card metadata, curriculum programme selection, saved learning links, studio checklists, map startup/zoom/pan/layers/popups at desktop and phone widths.
2. Recheck IIRS, UrbanShift and UCL through official sources. For NPTEL, verify current course runs and syllabus, duration, language, fees and certificate terms only when official pages state them.
3. Add more Indian school curricula from dated official sources, then a carefully scoped global sample. SPA Delhi B.Plan is now included; retain source vintage, credit-unit differences, missingness and unresolved choices.
4. Reproduce the map startup delay in a real browser before changing map rendering; then retest labels, popups, layer controls and zoom performance.
5. Review image/archive loads, keyboard access, phone layout, and source attribution across the other tabs before adding larger datasets.

## Data care

The production database has pre-import backups in `data/backups`, including `knowledge-before-spa-delhi-bplan-2022-20261112_045720.sqlite3`. Preserve `data/knowledge.sqlite`, favourites and personal records; never replace the working database with seed data.

## Latest refinement · 12 November 2026

- Replaced the earlier four-card Learning shelf with six distinct publisher-hosted ITDP India planning visuals, each with a source-specific observation prompt and report/project link. The image endpoints returned HTTP 200; reuse terms are not claimed.
- The current Learning JSON has 101 resources, 11 studio routes and 20 subject routes. All route references resolve; every subject route has an SPA Delhi topic crosswalk and the course-code label correction is in place.
- Planning Schools contains 15 facility/centre/research records and 10 work/archive links. There are no repeated image URLs within the facilities view or the student-work view. Asset version tags were bumped so Edge requests the latest Learning and Schools files; direct Edge visual acceptance remains open.
- Focused checks passed: JavaScript syntax, JSON parse, route-reference and course-code checks, image-duplicate scan, six source-image HEAD checks and HTTP 200 for the live local page. The production database and saved items were not changed.
- The Edge screenshot helper failed to retain a target window after one refreshed attempt. Continue with an ordinary Edge reload and browser interaction review; do not claim visual acceptance based on the server checks.
