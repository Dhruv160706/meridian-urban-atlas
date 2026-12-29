# Assumptions and Decisions

- Repo A is the bundled source snapshot with a 1,407-row CSV catalog, its JSON mirrors, and the URL validation log.
- Repo B is the planning-curricula archive found in the user's Documents/Codex folder. It contains 14 profiles, 75 candidate names, and course crosswalk rows. Candidate-only entries receive no invented programme data.
- Course semester assignments, contact hours, and instructor names are absent from the inspected sources. They remain SQL NULL and display as Not available.
- The 13 planning domains and 10 analysis workflows are deterministic vocabularies. Mappings are Inferred and include a rule name, confidence, and evidence.
- The local app uses a Python standard-library HTTP server and SQLite. No CDN, external API, telemetry, or cloud service is required.
- ArcGIS Pro Python 3.11 is used because the generic Python launcher has no registered installation. The project uses Python standard-library modules only.
- Original source repositories were not edited. The app uses bundled copies. The auxiliary Earth Engine checkout was inventoried but not ingested as another repository.
