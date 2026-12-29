# NagarLens prioritized backlog

## Implemented 12 November 2026 · awaiting browser acceptance

- [x] Add clearly separated programme, facilities/labs/centres and student-work views to Planning Schools.
- [x] Add B.Plan Area Appreciation, Local Area Plan and site-layout templates with tailored checklists, analyses, outputs and reading routes.
- [x] Add five video-channel leads, a prominent YouTube filter/action, additional official readings, and credited source diagrams/city photographs.
- [x] Rebalance shared dark-theme colours and style the new galleries for both themes.
- [x] Decouple Overview map loading from dashboard data, schedule it after first paint, abort a stalled map request after 12 seconds and retain a graceful map-only error state.
- [x] Add regression checks for new routes, channels, visuals and school views. Automated tests and visual QA are tracked separately below.
- [x] Make connected Atlas project and research relationships open their publisher evidence directly, and feature specific project/research evidence links ahead of organisation homepages on organisation profiles; duplicate source pages are grouped and long lists stay compact.

## P0 · Reliability and release checks

- [ ] Finish browser acceptance in the user's Edge: check the map starts and fails gracefully, plus scrolling, popups, zoom/pan and no unresponsive dialog. A fresh in-app preview confirmed the dashboard paints before the map, then the map loads; Edge capture is still unavailable.
- [ ] Verify Digital Learning filters, all resource tabs, mobile layout, external-link safety, saving, dashboard reopening, export and restore.
- [ ] Verify Planning Studio format selection, tailored menus, field checklists, local persistence, brief generation and Markdown export.
- [ ] Record repeatable startup/map performance timings and address the slowest blocking task first.
- [ ] Keep a fresh database backup outside the app tree before any pipeline or schema work.

## P1 · Evidence and learning depth

- [ ] Finish the NPTEL review: the official course-page title, listed instructor and host institute are recorded for all 20 workbook links. Still verify current runs, syllabus details, duration, language, prerequisites, fees and certificate terms where NPTEL states them.
- [ ] Retry IIRS e-learning and UrbanShift after their 2026-11-12 access failures; replace or clearly retain failed links.
- [ ] Review the school curriculum URLs used to inform Planning Studio templates; identify each source year and the actual studio/course evidence supporting each format. Recheck the UCL page that returned HTTP 403.
- [ ] Connect every studio template to relevant courses, primary reading and data sources using explicit topic matches rather than keyword claims. Eleven studio routes and 20 subject routes are in place, with SPA New Delhi and SPA Bhopal course-topic crosswalks; broaden evidence beyond the current Indian school sources.
- [ ] Expand Indian and global planning-school curricula from official, dated sources. SPA Bhopal B.Plan/MURP/integrated URP and SPA Delhi B.Plan are now separate source-backed records; preserve source vintage, credit-unit differences, missingness and conflicts.
- [ ] Add a small, source-backed set of India project, statutory-plan and implementation datasets, with data vintage, coverage, licence and map precision stated.
- [x] Import the official SPA Bhopal integrated B.Plan–M.Plan URP curriculum as a distinct, source-versioned programme; validate source-defined choices and term credits.
- [ ] Review the remaining tabs for dead links, duplicate visuals, low-completeness records, unnecessary text and inconsistent labels.

## P2 · Student utility and teaching features

- [x] Add a nine-area Skill area filter and connect the verified MIT leadership course, CRAVIS climate tool, CEEW events index and Esri serious-games case from the supplied workbook to relevant learning routes.
- [x] Add a local-first learning planner: save resources into a personal sequence, track planned/in-progress/completed states, add private notes, and export a JSON backup without confusing completion with a provider credential.
- [ ] Add a studio workbook export with a source register, methods, checklist marks, assumptions and a readable PDF/print view.
- [ ] Add assignment prompts that connect each studio to real data, a method tutorial, a reading and a reflection question.
- [ ] Add a glossary linking planning concepts to relevant course, reading and atlas records.
- [ ] Add accessible chart/infographic explanations with source, date and clear distinction between observation and estimate.

## P3 · Broader atlas coverage

- [ ] Enrich India project locations only where a source supports a site, alignment or explicit city reference; distinguish city centroid, approximate reference and verified geometry.
- [ ] Add monthly updates with a dated source snapshot, change log, duplicate resolution and evidence-review queue. Do not silently scrape sites or publish weakly supported consultancy claims.
- [ ] Add additional countries and global planning labs after the India evidence model, deduplication and update workflow are stable.
