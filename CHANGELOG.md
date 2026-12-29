## 2026-11-12 · Direct project and research links for organisations

- Organisation profiles now feature direct, named project and research evidence links; repeated source pages are grouped, additional links are tucked behind a compact disclosure, and the organisation profile remains available separately.

# Changelog

## 2026-11-14 · Globe responsiveness and curriculum-to-studio pathways

- Globe boundaries now reuse cached, simplified unit-sphere coordinates. Rotating the globe skips repeated interpolation and trigonometric work, and the map worker no longer transfers an unused copy of the detailed India outline to the page.
- Added seven source-linked Indian planning profiles: Delhi MPD-2047, Delhi land pooling, Narela area planning, AUDA town-planning schemes, Mumbai DP-2034, Lucknow Master Plan 2031 and Surat's Tapi riverfront plan. All locations remain city references; plan/route boundaries are not invented.
- Added nine planning and urban research centres/groups across SPA Delhi, CEPT and MIT DUSP, plus three source-linked research/guidance records.
- Added ten official UN-Habitat and NIUA UrbanShift learning resources, including SDG measurement, coastal planning, transit-area planning, climate action and nature-based solutions.
- Planning Studio now offers an expandable, school-filtered crosswalk of 27 official course examples across Indian and international planning programmes, matched to the active studio format with a note explaining that the crosswalk is editorial guidance rather than a claim of equivalent curricula.
- The official programme sources remain attached to each course example; the crosswalk preserves exact published course titles and codes where available.

## 2026-11-14 · SPA Vijayawada curriculum atlas

- Added official AY 2024–25 semester structures for SPA Vijayawada's M.Plan programmes in Urban and Regional Planning, Environmental Planning and Management, and Transport Planning: 12 semesters and 96 course/option rows.
- Preserved each published studio, theory, joint-course and elective category; the curriculum browser counts one option from each elective pool instead of treating every choice as required. Each of the three programmes reconciles to the official 120-credit structure.
- Added a source-linked learning card for each curriculum and a fourth card for SPAV's current AY 2026–27 lecture-plan directory, which links individual course plans for selected odd-semester sections.
- Added official programme, structure and lecture-plan links to the SPAV school record, with course-level provenance. The transport curriculum remains labeled AY 2024–25 because the current SPAV profile uses a different MTIP programme name and equivalence is not assumed.
- Preserved the prior local library and favourites. Database and learning-catalogue backups were saved before their respective updates.

## 2026-11-12 · Project-specific links in Atlas details

- Replaced generic “Open original source” wording with clear labels such as **Open project information** and **Open research information**; organisation profiles are identified separately as organisation profile links.
- Organisation detail panels now open a small set of available project/research connections by default, with direct source actions named **Open project page** or **Open research page**. Larger sets remain collapsed to avoid crowding the panel.
- Linked pages continue to use each relationship's recorded source URL, so consultancy profiles can lead directly to the relevant project page rather than a generic corporate landing page.

## 2026-11-12 · Project evidence in connected Atlas records

- Connected project and research records now show their publisher-backed project or research link directly inside the relationship card. The relationship note is collapsed under **Why this link appears** to keep the detail panel concise, while the internal NagarLens record remains available.
- External relation links accept only HTTP or HTTPS URLs and open with safe tab isolation. When a relationship has no source URL, the card says so instead of fabricating a destination.
- Added a regression check using the Royal Government of Bhutan → Gelephu Mindfulness City relationship and its Arup project page.

## 2026-11-12 · Planning dashboards and digital-twin shelf

- Added 13 researched links to Digital Learning: India and global mobility, climate, energy and land-use tools; the user-suggested Bengaluru congestion map and Bhubaneswar climate viewer; Mumbai's climate-plan portal; and digital-twin/project case references from Singapore and INNPACT Solutions.
- Added a dedicated **Dashboards & twins** tab and hero shortcut, filters for interactive tools, twins and case studies, action labels matched to each resource, and links to supporting publisher descriptions.
- Marked whether a card opens an interactive tool or a project reference. Added caveats for stale or inaccessible pages, dataset vintages, scale, reuse and viewer availability. The shelf does not copy, cache or live-refresh third-party data.
- Added regression coverage for all 13 entries, source/access fields and filter groups. The isolated suite passes 52 tests; frontend smoke checks pass; production database and favourites were not touched.

## 2026-11-12 · Personal learning planner

- Added a **My learning plan** view alongside courses, platforms, videos and readings. Students can add any resource to a personal sequence, mark it planned/in progress/completed, save a private note and download a JSON backup.
- Progress is stored locally in the current browser. The interface states that completed is self-reported and is not a provider certificate.
- Added a responsive, theme-aware progress summary and regression coverage for persistence, note, status and export controls.

## 2026-11-12 · B.Plan studio coverage, school showcases, learning visuals and dark theme

- Expanded Planning Studio from eight base formats to 19 selectable templates. Added three B.Plan field exercises explicitly requested by the user: neighbourhood typology / Area Appreciation, Local Area Plan (LAP), and site layout. Each includes its own study sequence, survey checklist, analysis prompts, outputs and a matched editorial reading route; the LAP template tells students to verify legal authority and local instruments.
- Added dedicated Planning Schools views for 13 school labs, centres and research groups and 10 student-work/portfolio entry points. Cards use official lab or student-work imagery when available, otherwise credited city photographs labelled as city context; image failures degrade to a designed fallback.
- Grew Digital Learning from 65 to 73 source-linked resources, including five additional planning or geospatial video channels and three references on urban heritage, resilience and people-centred smart cities. YouTube links now have a visible count and a direct browse action.
- Added an image shelf with two source-produced planning diagrams and two licensed Indian city photographs, each with a caption, attribution and source link. No AI-generated imagery was added.
- Rebalanced dark-theme colours for clearer contrast and gave the learning and school galleries theme-aware surfaces.
- Fixed an Overview responsiveness risk: map data is no longer part of the dashboard's initial all-or-nothing fetch. It is requested after first paint, has a 12-second abort and leaves the rest of the dashboard usable if map data is unavailable. A fresh in-app preview showed the dashboard first and the map loading afterward; direct Edge acceptance remains outstanding.
- Updated source registers, tests and continuation notes. All 50 isolated automated tests and frontend smoke checks pass; live page/API/assets return HTTP 200; SQLite integrity is `ok`, foreign-key check is clear and two favourites remain. In-app preview verified the new school, learning and studio interactions with no browser-console errors. Edge and map zoom/pan/startup acceptance remain outstanding.

## 2026-11-12 - SPA Delhi B.Plan and verified NPTEL page details

- Added SPA Delhi's department-listed B.Plan syllabus revision 2022 as a separate curriculum: 58 course/option rows, eight semesters, eight studio rows and the published 223-credit total. Three elective choose-counts are shown as inferences from term totals because the PDF does not state them.
- Preserved five existing course IDs while updating their source codes. Added 295 course-field provenance entries, eight semester records, three official links and 59 inferred domain tags. Every row links to an editorial subject-reading route.
- Reviewed all 20 NPTEL course pages from the supplied workbook. Added official page headings, listed instructors and host institutes, retained workbook titles as aliases and labeled current-run and certificate details as unconfirmed. Course cards show host and faculty.
- Added source register entries and a repeatable importer. Pre-import database backup: `data/backups/knowledge-before-spa-delhi-bplan-2022-20261112_045720.sqlite3`.
- Validation: 47 automated tests pass on isolated data; frontend checks pass; live page, API and learning assets return HTTP 200; database integrity and foreign-key checks pass. Browser visual acceptance remains outstanding because computer browser access is disabled in Work settings.


## 2026-11-12 · Integrated SPA Bhopal curriculum and term-choice clarity

- Added the official “BPlan-MPlan Dual Degree (2026 onwards)” as its own programme: 80 course/option rows across ten semesters, five cumulative exit milestones and source-defined semester choices. Only the source's detailed URP stream is represented.
- Kept overlapping codes distinct from the standalone B.Plan and MURP. Semester 7's 10-credit internship/research options remain separate from the B.Plan's 9-credit options.
- Made the curriculum table order fall back to verified term metadata when the currently running API omits joined term fields. Term cards now show neutral choice-group and option counts, including research/internship routes.
- Added a preserved pre-import database backup; both existing favourites remain.
- Validation: 45 automated tests pass; `node --check frontend/app.js` passes; the live page and learning library return HTTP 200; SQLite integrity is `ok` with zero foreign-key violations. Edge visual acceptance and the reported map spinner remain unverified.

## 2026-11-12 · SPA Bhopal MURP curriculum and multi-programme profiles

- Added the department-listed “MURP 2026_Batch onwards” scheme as 37 coded course and elective-option rows across four semesters, with 185 field-provenance entries, source links, 3 named planning labs, choice rules, major fields and first-year exit route.
- Corrected SPA Bhopal's previously merged, course-free M.Plan programme placeholder into the separately sourced M.Plan (Urban and Regional Planning) record; the B.Plan rows and programme remain separate.
- Connected all 37 MURP course codes to one of 12 editorial subject reading routes. The same routes now cover all 99 B.Plan and MURP course codes without treating the guides as official assigned readings.
- Added a programme selector so a school's curricula with overlapping semester numbers do not merge into one journey. Course rows, semester cards and reading links are filtered to the selected degree.
- Displayed the source's unresolved credit conflicts: MURP semester tables state 20 credits per term, while the SPA Bhopal JAAP PG 2026 brochure says 25; the PDF's 21-credit major thesis rule also does not reconcile with its 12-credit thesis course line.
- Archived the official syllabus PDF, kept the import repeatable and backed up the database before applying it. The 2 saved favourites were preserved.
- Validation: all 41 regression tests pass on a fresh isolated database; live API reports 774 courses, 110 semesters and 6,181 resource links; database integrity and foreign-key checks pass. Edge visual acceptance remains outstanding.

## 2026-11-12 · SPA Bhopal curriculum and subject reading routes

- Added the department-published “B.Plan 2026 onwards” curriculum as 62 source-backed course and option records across eight semesters. Stored its approval vintage, exact source credit strings, course categories, evaluations, elective rules and two thesis routes.
- Added six studio summaries and an eight-step curriculum journey in the school profile, from land use and neighbourhood planning through transport, local-area planning, urban development, DPR preparation, regional planning and thesis.
- Preserved the extra-credit subject and marked electives and research/industry thesis routes as choices. The B.Plan import does not infer M.Plan or integrated dual-degree course rows; the separately published MURP curriculum is recorded in the entry above.
- Added 12 subject reading routes using existing publisher-linked resources and connected every B.Plan course profile to one route. These are labelled editorial, distinct from official course reading lists.
- Archived the public syllabus PDF, stored raw source rows and 310 field-provenance records, added official source links, inferred domain tags and human-review overlap leads. The import makes a database backup and can be rerun.
- Added a responsive semester journey, term-aware course profiles, and direct access to the course's subject reading route.
- Validation: all 37 regression tests passed on isolated databases; the existing local service returns the expanded course and semester counts and still has two favourites. Browser visual acceptance remains outstanding.

## 2026-11-12 · Digital Learning library

- Repaired the existing Digital Learning navigation by adding its missing page renderer, styles and local source catalogue. The page loads a small local file on demand, not external course sites.
- Added 65 resources: the 20 course links in the user's NPTEL workbook, selected NULP and UN-Habitat courses, World Bank course pages, GIS platforms/manuals, four planning/GIS video channels, and 20 publisher-linked reading and curriculum references.
- Added six guided skill paths; course/platform/video/reading views; subject and provider filters; source and availability notes; and save controls that reuse the local personal library. Saved links reopen from My dashboard.
- Added eight ordered, studio-specific reading routes covering master planning, regional planning, transport, urban design, housing, climate/ecology, infrastructure appraisal and governance. Each is explicitly editorial, not an official syllabus; the source register links every step.
- Added a “Read for this studio” action to every studio workplan; it opens the matching route in Digital Learning and clears unrelated filters.
- Repaired two broken newline strings in the Planning Studio brief/workplan export code that prevented `studio.js` from parsing; the frontend smoke check now includes this module.
- Added responsive layouts and accessibility states. No provider media or course materials were copied into the app.
- Validation: all 31 tests pass against an isolated database; the production database retains its two original favourites. Browser visual QA remains outstanding because local browser control is disabled in current Work settings.

## 2026-11-12 · Atlas startup regression coverage

- Traced the Overview's loading placeholder and confirmed the existing code schedules `atlasMapMarkup` separately, with a 12-second timeout and an error-state fallback. This rules out the earlier suspicion that the map renderer was never called.
- Added a regression check for that nonblocking, bounded map-loading path and added `atlas.js` to the JavaScript syntax smoke check. The reported Edge spinner still needs a real browser reproduction; no runtime fix is claimed.

## 2026-11-11 · Planning Brief Canvas

- Added a third Planning Studio workspace for shaping student briefs around place and scale, a question, affected groups, evidence, alternatives, indicators, and sources.
- The brief preview updates as students write, shows progress across its eight starting points, and autosaves locally in the browser.
- Students can attach a source-linked concept from Ideas worth exploring and export a portable Markdown brief. The tool makes clear it does not validate sources or produce recommendations.
- Kept the canvas separate from the Atlas database and existing scenario/library records; old Planning Studio local-storage entries remain readable.

## 2026-11-11 · Responsive atlas recovery

- Replaced the externally hosted overview photo with the already bundled, attributed Old Delhi photograph so the image appears when internet access is limited.
- Eager-load the three bundled planning diagrams and show a clear source fallback if an image cannot load.
- Load, simplify and project both the overview boundaries and the close-zoom world detail in a web worker. The map shell and markers can render before any outlines arrive, so boundary work no longer runs on the app thread.
- Coalesce map redraws into animation frames so panning and zooming do not rebuild the SVG for every pointer event.
- Validation: all 28 existing tests passed against an isolated database copy; frontend syntax checks and a worker smoke check for map, globe and close-zoom paths passed. The live SQLite database was not modified; a fresh Edge click-through remains to be confirmed.

## 2026-11-11 · Planning Studio and clearer atlas controls

- Renamed the Windows desktop launcher to NagarLens, applied the app's mark as its shortcut icon, and kept it linked to the local startup script so the service can be reopened after a restart.
- Added a concept-explorer view in the Planning Studio with six source-linked planning ideas, thematic filters, persistent/exportable student field notes, and a one-click handoff into a related scenario lab. The selected idea lens travels with scenario saves and exports.
- Added Planning Studio with three interactive, assumption-labelled exercises for land budgeting, transit-oriented development and heat/water resilience. Slider choices and reflection notes persist locally; students can save, reload and export scenario snapshots.
- Moved the map key below the zoomable canvas into a compact disclosure, grouped layers by purpose, added Projects/Knowledge/All quick views, remembered layer choices, and hid the route layer when no sourced route geometry exists.
- Overview panels now render before the interactive map. The map loads independently and shows a retry state if setup exceeds 12 seconds, instead of leaving the entire page on a loading screen.
- Added a map-only India focus filtered against the bundled Survey of India outline; layer counts and GIS exports now follow the selected region. The map remembers its focus, zoom, pan and globe rotation.
- Tightened the map controls for narrow screens and added visible keyboard focus states for the quick-view buttons.
- Reworked map previews to show the location-accuracy caveat once, compact linked counts, a small set of related projects, source links and available city imagery. Later refinement removes linked-record totals from city pins, reserves numeric pin labels for spatial-data clusters, trims hover tooltips, and excludes country-level India anchors from India focus and GIS export.
- Separated reviewed school profiles from name-only candidates, preserved official school links, kept search focus in place, and made curriculum coverage gaps visible.
- Added three official global school profiles: UBC SCARP, University of Pretoria and University of Moratuwa. Added 22 sourced course rows (13 required UBC courses and 9 selected Pretoria 2026 yearbook modules); Moratuwa remains partly verified while its 2025 title change is reconciled to the linked 2021 curriculum.
- The curriculum comparator now shows captured semester/quarter labels, keeps unavailable placements explicit, and distinguishes title similarity from course equivalence.
- Curriculum coverage now reads a source-backed term label whether it arrives through the semester relation or the course's verified metadata.
- Added searchable school and country selection to the curriculum comparator, disabled selections with no course rows, preserved focus after selection, and clarified that credit units remain institution-specific and are not converted or summed.
- Added a reviewed source manifest and a rerunnable enrichment script that makes a SQLite backup before applying changes.
- Validation: the existing 28-test suite passed earlier in this work; all frontend JavaScript syntax checks passed after the map update, and the live API and updated CSS/JS assets returned HTTP 200. Current local API reports 1,415 datasets, 78 schools, 25 programmes and 77 courses.

## 2026-11-11 · Search stays in place

- Dataset and planning-source searches keep the current page visible while local results load, then restore the input focus and cursor after refresh.

## 2026-11-11 · Collision-aware map labels

- Kept close-zoom labels for the highest-priority city references and suppressed labels that overlap each other or another marker.
- Names remain available on hover and keyboard focus; record totals belong in the click preview because linked records are not necessarily located at the city pin.

## 2026-11-11 · Progressive detailed map boundaries

- Added a locally bundled, simplified Natural Earth 1:10m country vector layer for close zoom; the faster 1:110m layer remains the overview.
- Load the 10 MB detail layer on demand at zoom 3+, then restrict rendering to countries whose bounding boxes overlap the current view. Globe mode and offline failures retain the overview boundary layer.
- Kept India’s official Survey of India outline and recorded the separate 1:16m source scale and reuse terms.

## 2026-11-11 · Planner-ready map export

- Added a GeoJSON download for the map layers currently switched on, including approximate place references, catalogue extent clusters, and source-backed routes when available.
- Included source links, linked project summaries, visible layer names, and precision notes in feature attributes so QGIS users can assess each geometry before use.
- Kept map coordinates in WGS 84 and excluded country-centroid references; approximate city points and catalogue bounding-box centroids remain labelled as discovery references.
- Documented the export in the Atlas quick guide and app README.

## 2026-11-11 · Curated source-original visual archive

- Added three distinct, locally cached web-sourced planning diagrams to a focused Overview collection: two different historic Ebenezer Howard diagrams and a TUMI transport-development pathway graphic.
- Each graphic appears once and links to its source page; creator and reuse licence are visible. The TUMI graphics are CC BY-SA 4.0 and the historic diagram is public domain.
- Removed repeated generic SVG illustrations from record profiles. Profiles show the matching city-context photo when a sourced photo exists; missing imagery is no longer filled by a recycled type illustration.
- Added a visual-specific credit register and an Overview guide note. No AI-generated imagery was used.

## 2026-11-11 · Source-attributed city imagery

- Started the archive with 14 distinct locally cached Wikimedia Commons photographs for city and corridor references, then added 13 more city-specific images. The 27 unique assets carry source links, creator credit, licence, SHA-256 digest and alt text.
- Place popups and mapped project profiles show a matching photograph when available, with captions that distinguish city/corridor context from exact project-site geometry. The map now has distinct imagery for 26 of its 28 mapped city/town references.
- Removed the repeated decorative map thumbnail from place popups. No AI-generated image assets were added; existing charts remain data-driven from cited records.
- Added a city-image credit register and offline-local image handling.

## 2026-11-11 · Coverage and map precision

- Made live dataset counts derive from active SQLite records instead of a stale display value; the API now reports the full 1,409-record catalogue.
- Clarified that curated project and research selections are partial and not comprehensive.
- Made route-geometry coverage text follow the number of source-backed routes in the database, while keeping approximate city references and missing site polygons explicit.
- Added API regression checks for current dataset totals, route counts, and exclusion of country-centroid pins.
- Added clickable, source-linked project names and lifecycle labels to city-reference map popups; the popup explains that these are linked records, not exact site locations.

## 2026-11-11 · NagarLens map and identity pass

- Named the app **NagarLens** and added a matching scalable vector compass/map logo and browser icon.
- Added a rotatable vector globe with country labels beside the panning world map; both keep markers and labels legible while zooming.
- Fixed the India boundary to render as a warm, unfilled official Survey of India outline instead of a black land fill. Country-centroid pins are now removed from the map so national totals are not mistaken for a project location.
- Added map-side detail cards for city and catalogue-extent markers, including location precision and linked record counts.
- Added an evidence-backed GeoJSON route import workflow and storage/API support. Project lines remain absent until a source URL, evidence note and reusable line geometry are provided.
- Added a dedicated route layer toggle, route-source attribution and map/globe navigation controls; the map remains local/offline with no tile calls.

## 2026-11-11 · Project evidence discovery

- Added an evidence-type filter to Projects so users can narrow the atlas to Company-Reported or Verified Official records; current filters are also applied to CSV exports.
- Synchronized project counts on map markers with the filtered project results while preserving the independent organisation, research and spatial-data layers.
- Documented that evidence labels describe source classification and are not a blanket independent audit of every project detail.
- Added an interactive overview infographic for project evidence and sectors; selecting a bar opens Projects with that filter applied.
- Added a source-attributed NASA urban-growth image story to Overview, with responsive layout and lazy loading.
- Added two official India Smart Cities portal records to the spatial data catalogue: Bhubaneswar bus inventory (2019) and Panaji city profile (2021, published 2022). Both are clearly marked as historical snapshots; data files are linked, not mirrored.
- Expanded the local catalogue from 1,407 to 1,409 records and refreshed the local search index.

## 2026-11-11 · Laptop navigation and launch reliability

- Wrapped Atlas and Library links into separate rows on laptop-width screens to reduce hidden navigation and horizontal scrolling; phone navigation remains swipeable.
- Restored the documented one-click Desktop shortcut for opening the local app and its existing database.
- Expanded the research atlas with MIT City Form Lab, MIT Senseable City Lab and UCL Urban Laboratory, plus source-linked NYCWalks and Cooling Path research profiles.
- Linked institutional profiles to approximate Cambridge and London city references; no campus-level coordinates or project geometries were inferred.
- Cleaned the overview source trail by showing one latest update per record and using each record's proper display name, reducing repetitive snapshot cards.
- Added layer-coloured map markers and a matching legend for projects, organisations, research hubs, and spatial-data clusters.
- Made the Overview consultancy count use the full organisation directory so it remains stable after a prior search.
- Added Arup's Istanbul Participatory Urban Planning framework and AECOM's Great Curtin Master Plan, with named clients, linked firms and approximate OSM city references.
- Enabled Enter and Space keyboard activation for interactive map markers, matching their existing button semantics and visible focus styling.

## 2026-11-11 · Institution-linked research atlas

- Added seven source-linked research tools, reports, guidance and programme outputs across the global institution sample.
- Linked each selected output to its institution profile and retained source date, verification status and reuse caveat.
- Added institution filtering to the research search and direct navigation from publication cards to their publishers.

## 2026-11-11 · India and global consultancy project atlas

- Added four source-linked planning profiles: Nagpur and Indore TOD Zone Plans, Yishun Innovation District concept masterplan, and Marina Bay Master Plan.
- Linked the project records to named consultancies, public authorities and programme partners, preserving company-reported attribution and unclear current status where the source does not establish implementation.
- Added approximate Nagpur and Indore city references and mapped the Singapore projects only to a city-state reference; no corridor, district boundary or project site pin is implied.
- Added Arup's Gelephu Mindfulness City concept profile and a cached approximate town reference.
- Added Arup's October 2026 Tashkent Region spatial-planning commission, with its local partner, public commissioning unit, funders and approximate administrative-region reference.
- Added Arup's Makati CBD masterplan and Kuala Lumpur Green Connector project with their client/collaboration links and city references.
- Added AECOM's New Clark City masterplan and Arcadis' Digbeth regeneration framework, linked to their cited authorities and partners.
- Added WSP's Fishermans Bend Smart City Framework in Melbourne, linked to the named Fishermans Bend Taskforce. Its portfolio page describes planning work; the Atlas keeps implementation status unclear.
- Expanded the projects directory to 45 source-backed profiles and documented the new source scope.
- Added a one-click CSV export of the current filtered project view, including source links, evidence labels and location precision for planning workflows.
- Added WSP's Greenwich Peninsula regeneration profile and Knight Dragon client link, preserving the source's ongoing/2040 estimate while keeping the Atlas lifecycle status unclassified.
- Expanded the projects directory to 46 source-backed profiles.

## 2026-11-11 · Research atlas network expansion

- Added five official planning and urban research profiles: NUS Urban Analytics Lab, UNSW City Futures, RMIT Centre for Urban Research, IIT Bombay CUSE, and URA's Design & Planning Lab.
- Added a cached, approximate Sydney city reference and connected mapped research groups to city-level markers, not campus coordinates.
- Made the research-centre count and its coverage note derive from current organisation records, including government planning laboratories.
- Linked three representative research resources to their producing teams: UNSW's ongoing trustworthy-planning-AI project, RMIT's Australian Urban Observatory, and NUS Urban Analytics Lab's public data/code index.
- Research atlas now includes 17 source-linked outputs; source pages remain the authority for project status, indicator data and resource licences.
- Added a follow-on migration so these outputs are also applied when the research-centre expansion has already been installed.
- Added four global firms with official planning-practice profiles for Jacobs, Mott MacDonald, AtkinsRéalis and Egis. The directory now contains eight global firms plus the existing IKS local delivery consultant; all nine consultancy-type profiles are labelled Company-Reported.

## 2026-11-11 · Global research atlas expansion

- Added seven source-linked global planning and urban research profiles, including African Centre for Cities, WRI Ross Center, Lincoln Institute, Centre for Liveable Cities, NYU Marron, UN-Habitat planning, and Singapore-ETH Centre / Future Cities Laboratory Global.
- Added five approximate city / borough map references and linked the profiles to their places. Markers are explicitly not campus coordinates.
- Kept all profile data as concise metadata and official links; the selection is a curated sample, not a complete or ranked directory.

## 2026-11-11 · Infrastructure intelligence

- Added an Infrastructure Pulse dashboard with a source-dated MoSPI March 2026 sector snapshot, cost distribution bars, expenditure ratios, and a growing monthly comparison view.
- Added a local monthly PAIMANA CSV workflow: validate and preview sector tables, import a reporting month, detect exact repeat uploads, and retain earlier versions when a month is refreshed.
- Expanded the Projects Atlas from five to 34 source-backed profiles with 29 MoSPI urban public-transport projects, coded by project ID and linked at country-level only where no project geometry is published.
- Added the August 2025 MoSPI report and connected both monthly reports into the Research Atlas; the trend chart now compares the same Urban Public Transport sector instead of mixing reports with different sector coverage.
- Replaced obsolete three-project copy in the Projects view with live coverage wording that reflects the current Atlas count and evidence limits.
- Documented the subset, source, monthly update path, and coverage limits. No project status or location is inferred from sector-level financial data.

## 2026-11-11 · Atlas quality pass

- Added a new Overview landing screen with the world map, live collection counts, recent evidence, and direct routes into the main atlas areas.
- Replaced the schematic India grid with an offline world map using bundled Natural Earth country boundaries and clickable source-labelled place markers.
- Added approximate source-linked city references for a curated first set of global planning research centres.
- Added a clickable spatial-data coverage layer: 53 narrower catalogue bounding boxes are grouped into 27 approximate reference clusters; broad/world-scale extents are excluded.
- Added a consultancy directory with category filters for firms, public agencies, research organisations and delivery partners.
- Added two company-reported planning case profiles: Visakhapatnam Smart City Framework Plan and Jeddah City Plans. Their status remains unclear because the portfolio pages do not establish current delivery status.
- Added approximate city markers for the two consultancy portfolio cases; mapped places carry through the source-reported project teams and clients. No project routes or site boundaries are implied.
- Preserved favourites and activity; current database integrity verified. A consistent pre-migration database snapshot and source-file snapshot are saved under `quality-pass-20261111/pre-consultancy-v3/`.

## 2026-11-11

- Added advanced dataset filters for time, resolution, format, access, licence, publisher, planning theme, data type and link type, with removable active-filter chips.
- Added catalogue sorting by title, completeness, resource-link count and last updated, plus a compact collapsible filter drawer on phone-sized screens.
- Added copyable citation and attribution details to dataset and planning-source profiles.
- Added full personal-library JSON and CSV export, including favourites, collections, collection notes, tags, saved items and activity.
- Added safe JSON library restore in Modules E and F. Imports merge into the local database, preserve current items, skip duplicates and validate format and size.
- Added spreadsheet formula protection to the personal CSV export.
- Added regression checks for library export, restore, duplicate handling and rejected file formats.

## 2026-11-10

- Added 20 official planning source records, source search and filters, source detail provenance, and the Module F review queue.
- Migrated browser favourites, collections and activity to the local SQLite database without replacing existing records.
- Added a full local database backup download and updated responsive styling and user guidance.
- Preserved existing catalogue records; the 20 source records are kept in a separate metadata register.


## 2026-11-11 · Places view reliability

- Fixed a regression in Places & organisations that referenced an undefined project-list variable; the view now uses the map API's already-linked project counts.

## 2026-11-11 · Map clarity

- Added a subtle India land tint distinct from the dark ocean and retained the source boundary as the top, high-contrast line.
- City labels now appear automatically at close zoom, preserving a quieter world view and improving place identification in India-focused views.
- Fixed the Places & organisations page crash by removing an undefined project-list reference; map counts continue to come from linked Atlas records.

## 2026-11-11 · Urban planning data discovery and map fit

- Added five source-linked catalogue records: daily OpenStreetMap India extracts, UN World Urbanization Prospects 2025, GHSL gridded urban population projections R2025A, the GHSL Urban Centre Database R2024A with city indicators, and an India Smart Cities city-data discovery catalogue.
- Recorded vintage, format, geography, update cadence, limits and reuse notes; linked to publisher-hosted sources without mirroring large downloads.
- Tightened the Overview map and evidence-column sizing so long project titles wrap instead of extending beyond laptop viewports.
- Expanded the Spatial Data Explorer starting shelf to six sources: India networks, Smart Cities catalogues, Census 2011, global city indicators, gridded population and urbanization tables.
- Added separate publisher links on each card so a source profile and its live portal are one click away. Increased the dark-theme India land tint for clearer contrast.
- Added safe direct-to-publisher actions for the source shelf and a clearer India fill in dark and light map themes.
- Added a versioned asset URL in the app shell so the corrected Places & organisations view and latest map styling load after a normal refresh.
- Clarified that the India tint is a visual treatment over the Survey of India outline, not a separate boundary source.
## 2026-11-11 · Current source library coverage

- Added the Smart Cities Mission Data Portal to the in-app planning-source library after checking the official city catalogue, licence and terms pages; preserved its Verified status with a review note and per-record licensing caveats.
- Brought the getting-started guide in line with the live local database: 1,414 catalogue records, 21 planning sources and 27 research/planning hubs.
- Clarified that the global research-centre sample is curated and partial, and replaced an obsolete “delivery complete” statement in the README.
## 2026-11-11 · Global building footprint source

- Added an official Overture Maps Buildings entry to the spatial catalogue and reviewed planning-source library, with release cadence, GeoParquet/cloud access and ODbL attribution notes.
- Documented source-varying geometry, uneven optional building attributes and lower precision in ML-heavy regions; the app links to the provider and does not copy global geometry.
- Reconciled the live catalogue/source counts in the README and verification follow-up.
- The local catalogue now holds 1,415 datasets and 22 reviewed planning sources; saved favourites remain in SQLite.


## 2026-11-12 · Skill-first learning discovery and workbook leads

- Added a compact **Skill area** filter that groups the catalogue’s explicit tags into nine overlapping professional-learning areas. Counts show how many resources carry each editorial skill grouping; subject, provider and text search still work alongside it.
- Audited the supplied workbook beyond the 20 NPTEL courses. Added a sourced MIT DUSP planning-leadership course lead, CEEW’s rolling events index, the CRAVIS climate-data tool and an Esri ArcUser student serious-games case study. Connected the relevant course/tool/case to existing learning paths and reading routes.
- Recorded unconfirmed course-run, event-access, model-coverage and software-vintage limitations. Left two workbook video URLs out because their titles could not be verified, and did not infer a link for the workbook’s ISI research-unit mention.
- Expanded the directory from 86 to 90 source-linked resources. The local SQLite database, saved favourites and running service were not changed.

## 2026-11-12 · Planning visual atlas and reading crosswalk

- Expanded Digital Learning to 101 source-linked resources: 34 courses, 8 platforms, 2 tools, 9 video channels, 34 readings, 1 curriculum reference and 13 dashboard / portal / twin / project-case entries.
- Expanded the subject reading shelf to 20 routes and opened it by default in the reading tab. Route counts now say “references,” show linked course-topic counts, and provide collapsible SPA New Delhi / SPA Bhopal curriculum crosswalks with an explicit editorial-not-official note.
- Added ten planning and allied subject references covering public space, healthy streets, climate, heritage, accessibility, stormwater, EIA, child-responsive planning, LAP and TPS methods. Added the SPA New Delhi 2022 B.Plan syllabus as a source for curriculum-topic connections; this is not represented as the school's assigned reading list.
- Replaced the Learning visual shelf with six different ITDP India planning visuals on street investment, gender and fares, transit access, school safety, bus-stop audits and cycling. Each has its own image, planning lens and specific report/resource link. No AI-generated images or diagrams already used elsewhere in NagarLens are repeated in this shelf.
- Added a graceful image fallback so a slow or unavailable publisher preview does not leave a broken-image tile; the linked report remains available.
- Recorded provider credits and the fact that the image responses were checked but reuse terms were not independently established. Added visual-source and planning-reference notes to the source registers.
- Confirmed the current school showcase data has 15 facilities and 10 student-work records with no repeated image URLs inside either view. Bumped the Learning and Schools asset URLs so Edge requests the edited scripts and styles instead of retaining the earlier cache version.
- Corrected the SPA New Delhi geoinformatics course crosswalk label from BPS 2.5 to BPC 2.5.
- Checked JavaScript syntax, catalogue JSON, route references, duplicate image URLs, six remote image responses and the running page's HTTP response. No database, saved favourite or personal record was modified. Direct visual verification in Edge remains outstanding.

## 2026-11-14 · Faster globe and clean project/location sources

- Globe and map dragging now moves the already-rendered vector layer on the browser compositor instead of rebuilding the entire SVG and queuing a country-boundary render for every pointer event. One accurate vector redraw is requested after release, so rapid drags cannot leave a backlog of stale renders.
- Simplified world and Survey of India boundaries more aggressively at globe scale only; close map zoom keeps the higher-detail vector treatment.
- Refreshed 29 India PAIMANA project records with project-relevant official pages, clearer city-reference precision, and the separate monthly MoSPI report archive as supporting evidence. One project whose source does not identify a city remains unmapped; no route lines were invented.
- Cleared OpenStreetMap URLs from project, relation, review, and mapped-place source fields while retaining required contributor attribution in cached map data. New project and route source submissions reject OSM domains.
- Backed up the local database before applying the source refresh; preserved all 3 favourites. SQLite integrity and foreign-key checks pass.
