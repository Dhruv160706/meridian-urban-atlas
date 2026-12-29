# NagarLens · Planning Intelligence Atlas

NagarLens is a local, offline-first planning intelligence app. Its Atlas views connect sourced projects, places, organisations, research outputs, dated changes, and an evidence review queue. The Library adds spatial data, planning schools/curricula and a curated Digital Learning directory with courses, channels, methods guides and recommended reading.

## Start the app

On this computer, the easiest way is to double-click **NagarLens** on the Desktop. It starts the local app when needed and opens it in your default browser.

Favourites and collections are saved in the app's local database on this computer and remain after closing or restarting. Keep using the same desktop shortcut and address (`http://127.0.0.1:8765`). On **E · My dashboard**, download a saved-library JSON backup for favourites, collections, notes and tags, or a full app backup for the entire database.

If the Desktop shortcut is missing, from this folder run:

    powershell -ExecutionPolicy Bypass -File .\start.ps1

Then open http://127.0.0.1:8765. Stop the local server with Ctrl+C.

On a machine with Python registered on PATH, rebuild the data with:

    python pipeline/run_pipeline.py

This Windows machine has ArcGIS Pro Python but no registered python launcher. Use:

    & "$env:ProgramFiles\ArcGIS\Pro\bin\Python\envs\arcgispro-py3\python.exe" .\pipeline\run_pipeline.py

The pipeline uses Python standard-library modules and creates data/knowledge.sqlite, inventory reports, coverage reports, and reconciliation output.

## What is included

- Atlas · Overview: Start with the world map, live record counts, recent evidence and direct paths into the project, institution, research and spatial-data atlases.
- Atlas · Infrastructure pulse: Compare MoSPI-reported sector costs and expenditure. It starts with August 2025 and March 2026 source snapshots, charts Urban Public Transport only for like-for-like comparison, and provides a guided, preview-first monthly PAIMANA CSV import with version history; it does not crawl the web in the background.
- Atlas · Projects: Browse 48 evidence-labelled profiles, including a dated 29-project MoSPI urban public-transport cohort and consultancy-reported planning cases from India and abroad. Search and filter by evidence, lifecycle and sector; download the current filtered view as a source-attributed CSV. Explore relationships and approximate places on a bundled vector world map or rotatable globe, then export visible map layers as source- and precision-labelled GeoJSON for GIS. Country-centroid pins are excluded; project routes and exact project coordinates remain blank when sources do not provide them. Add a route only with reusable GeoJSON linework and its source evidence.
- Atlas · Places & organisations: Explore places, public agencies, research centres, consultancies, and delivery organisations. One-tap directory filters make the institutional landscape easier to scan; firm portfolio claims are marked Company-Reported.
- Atlas · Research: Browse 19 reports, guidance, data tools and research projects alongside 27 curated planning and urban research hubs; institution profiles link to representative work and approximate city markers. This is a useful starting sample, not a complete global directory.
- Atlas · What changed?: Review the monthly, date-filtered update digest and its source trail.
- Atlas · Review queue: Triage stale status, source access, geometry, and coordinate precision issues; record review decisions.
- Library A · Spatial data: Browse the current 1,415-record catalogue and 22 planning sources; inspect source links, completeness and workflow matches; export UTF-8 CSV. A focused open-data shelf links to India roads, GHSL city indicators and population projections, and UN urbanization tables. Search the catalogue for global Overture building footprints and other curated datasets. The world map groups narrower catalogue bounding boxes into clickable regional reference clusters; these are approximate discovery pins, not exact data footprints. Map and globe labels remain readable as you zoom, and marker clicks open a concise source card.
- Library B/C · Planning schools and curriculum: Explore 80 institutions, separating 20 verified profiles, 38 partly verified profiles and 22 queued candidates. Official-source examples include UBC SCARP, University of Pretoria, University of Moratuwa, Melbourne, FAU-USP, UNAM, Anna University, Cardiff, IIHS, Politecnico di Milano, NIT Raipur and NIT Warangal. The catalogue includes 69 programme records and 907 sourced course/option rows. SPA Delhi B.Plan is now represented as a separate 58-row, eight-semester profile using its syllabus revision 2022; SPA Bhopal B.Plan, MURP and integrated URP remain separate. Source credit units are kept distinct, and elective pools are identified as alternatives, not additive study plans.
- Library D · Discovery: Search datasets, institutions, programmes, and courses together; see query chips, dataset recommendations, and confidence-labelled links.
- Library E · My dashboard: Save Atlas and Library records, create collections with notes and tags, export the library, and review local activity.
- Library F · Data management: Add/edit/soft-delete/restore dataset records, import a validated CSV, review conflicts, inspect edit history, and rebuild the local search index.
- Library Q · Planning Studio: Choose among 19 differentiated studio formats, including regional and city plans, transport, development controls, housing/community planning, climate/ecology, infrastructure/DPR, governance, Area Appreciation, Local Area Plan (LAP), site layout, heritage, rural/peri-urban and GIS exercises. Each has a tailored survey, analysis, options and deliverables toolkit, a field checklist and matching editorial reading route; statutory requirements must be checked locally. The interactive scenario labs and sourced idea prompts remain available; their outputs are teaching models, not forecasts.
- Library R · Digital Learning: Browse 101 curated resources: 34 courses, eight platforms, two practical tools, nine video channels, 34 readings, one curriculum reference and 13 dashboards, portals, digital twins and project cases. The dashboard shelf separates interactive tools from twin references and consultancy cases, records access/data-freshness limits and links to publisher evidence. Six learning paths, 11 Planning Studio routes and 20 subject routes connect skills and source material to practice. Subject routes show explicit SPA New Delhi and SPA Bhopal course-topic crosswalks as editorial suggestions, not assigned reading. A local-first learning plan tracks progress and private notes with a JSON backup. Six distinct publisher-hosted planning visuals give source-specific observation prompts and direct report/project links; publisher reuse terms have not been asserted. The 20 NPTEL page titles, listed instructors and host institutes are recorded from official pages; current runs, fees, language, duration and credentials still require provider confirmation. Subject, provider and nine overlapping skill-area filters, provenance notes and saved links are included. Changing access and current-run status remain explicit.
- Library B · School explorer: In addition to programme profiles, browse a source-linked gallery of labs, centres and research groups, plus student portfolios and studio work from SPA Bhopal, SPA New Delhi, CEPT, MIT DUSP and UCL. School photographs and city-context images are captioned distinctly; student authorship and reuse remain with the originating institution and creators.

## Provenance and source scope

Atlas assertions show source URLs, source-reported dates, access/check dates, verification labels, and concise evidence. NagarLens uses a vector logo and native SVG map layers; the world map starts with fast 1:110m Natural Earth boundaries and loads filtered 1:10m vector boundaries at close zoom; India keeps the Survey of India outline. Company portfolio claims are distinguished from government or independent sources. Approximate city/country reference points are labelled; the initial source set does not contain project alignment geometry. Existing catalogue values keep their original text and source provenance. Rule-derived fields have an Inferred label, method, confidence, and evidence. See the source register for coverage limits and the human-reviewed monthly update workflow.

## Search implementation note

The installed SQLite build does not include FTS5. The package therefore builds persistent search_index and search_tokens tables and uses case-folded substring matching with deterministic typo correction. It does not provide BM25 ranking or Boolean query syntax.

The bundled sources are:

- data/raw/repo_a_spatial_data/ — copy of the discovered spatial data repository. Its master catalog has 1,407 rows.
- data/raw/repo_b_planning_curricula.zip — copy of the discovered planning curricula archive, extracted under artifacts/staging/extracted_archives/.
- The Earth Engine source checkout was inventoried as Unassigned_Auxiliary, but the published catalog is the canonical Repo A input.

## Maintenance

See the Maintenance and Update Guide, File Inventory Report, Data Dictionary, Field Coverage Report, and Reconciliation Report in docs/.

Verification results, known limitations, and resolved/open defects are recorded in [Test and Verification Report](docs/TEST_AND_VERIFICATION_REPORT.md), [Known Limitations](docs/KNOWN_LIMITATIONS.md), and [Defect Log](docs/DEFECT_LOG.md). These describe the current implementation and should be updated as the Atlas continues to evolve.

The refresh pipeline builds a new SQLite file beside the current one, takes and checks a consistent snapshot, carries forward the saved library, planning-source reviews, Atlas records and history, user-created catalogue rows, and replays audited dataset edits, then swaps in the finished database. The old database is left in place if the build fails. See [the Atlas source register](docs/ATLAS_SOURCE_REGISTER.md) and [upgrade notes](docs/UPGRADE_NOTES_2026-11-11.md) for the current coverage and source checks.

## Privacy and operation

The server binds to 127.0.0.1 only. There are no analytics, telemetry, external fonts, AI APIs, or map tile calls. The 1:110m Natural Earth country boundaries are bundled from Natural Earth; a 10 MB, simplified 1:10m layer is loaded locally only at close map zoom. India continues to use the Survey of India outline. Research-centre city references were geocoded once from OpenStreetMap, cached in the project, and are never looked up at runtime. User-created notes and saved items stay in the local SQLite database and can be exported. Source link checks are dated observations, not a live availability guarantee.

## Quick guide and recent upgrade

For a non-technical guide to opening the app, using the Atlas and Library, and keeping favourites, see [docs/USER_GUIDE.md](docs/USER_GUIDE.md) and [docs/ATLAS_USER_GUIDE.md](docs/ATLAS_USER_GUIDE.md). Source-by-source verification is in [docs/ATLAS_SOURCE_REGISTER.md](docs/ATLAS_SOURCE_REGISTER.md), [docs/SOURCE_REGISTER.md](docs/SOURCE_REGISTER.md), and [docs/DATA_SOURCES_REGISTER.md](docs/DATA_SOURCES_REGISTER.md). This upgrade is documented in [docs/UPGRADE_NOTES_2026-11-11.md](docs/UPGRADE_NOTES_2026-11-11.md).

Favourites, collections, notes and activity now sync to SQLite on this computer when the app opens. Modules E and F can export a complete personal library as JSON or CSV, restore a JSON library by merging it safely, and download a full database backup. The UI adapts to small screens; the service remains bound to this computer and is not exposed to the network.
