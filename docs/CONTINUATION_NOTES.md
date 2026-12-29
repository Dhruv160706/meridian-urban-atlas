# NagarLens continuation notes

Updated: 11 November 2026

## Open the app after restarting

- Use the desktop shortcut named **NagarLens**.
- Its icon matches the app's NagarLens mark. It launches `open_app.ps1`, which starts the local Python server only if it is not already responding, waits for the local API, then opens `http://127.0.0.1:8765` in the default browser.
- Data is stored locally in `data/knowledge.sqlite`. Current saved favourites: 2.

## Current state

- Latest interface fix: the Overview dashboard appears before interactive map construction. The map loads into its own panel and shows a retry message if setup exceeds 12 seconds.
- Atlas refinements: map key sits outside the zoom canvas; layers can be separated; country-level India anchors are filtered from India focus and GIS export; city pins no longer imply linked-record totals are located exactly at the pin; click previews retain concise, non-zero counts and source context.
- Learning tools: Planning Studio includes three interactive teaching exercises and six source-linked planning concepts with saved/exportable student notes.
- Curriculum tools: school selection is searchable; term labels and institution-specific credit units are presented with their limits. The USP São Paulo candidate is now resolved to FAU-USP without changing its record ID; UNAM has an official-source master's profile.
- Local API snapshot: 1,415 datasets, 80 school records, 68 programmes, 675 course/option rows, 98 semester labels, 22 planning sources, 2 favourites, SQLite local mode.
- School audit snapshot: 20 verified profiles, 38 partly verified profiles, and 22 queued candidates without a programme claim. The source project’s 45-profile audit target is exceeded with 58 reviewed records and 46 cited enrichment-manifest entries.
- Validation: all frontend JavaScript passed `node --check`; the existing 28-test suite passed using an isolated copy of the database. The live database was not used by tests.
- Visual verification in Edge is still outstanding; the desktop-control bridge did not retain the Edge window during the last attempt.

## Next work

1. Continue reviewing the remaining 22 queued candidates; promote only when current official programme or curriculum evidence supports the claim. NIT Kurukshetra’s 2026–27 Senate approval is linked in the queue, but the school remains queued because its public course-level curriculum was not located. NIT Raipur now has a partly verified four-semester M.Tech in Urban Planning profile with 24 source-backed course rows; its source PDFs do not state an effective academic year. NIT Warangal’s M.Tech Transportation Engineering is a verified related comparator, not an M.Plan; its 45 rows include 25 unsequenced elective options.
2. Keep USP’s nine Janus catalogue entries unsequenced until an official semester offer is checked; the catalogue page does not establish credits or a term-by-term plan.
3. Add UNAM course rows only after an official current course offer is available; the 2027-1 admissions guide is not a semester course catalogue.
4. Reopen the app in Edge and visually check Overview, the map fallback and India focus. This session confirmed the page in in-app Chromium; Edge-specific post-fix review remains outstanding.
5. Preserve local SQLite records, favourites, source provenance and review history throughout further updates.

This is a handoff note, not a completion report. The professor-ready product goal remains in progress.
