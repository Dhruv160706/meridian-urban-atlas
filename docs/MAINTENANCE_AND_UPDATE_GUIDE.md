# Maintenance and Update Guide

## Refresh the source catalogue

1. Keep original source repositories untouched. Copy updated inputs into `data/raw/repo_a_spatial_data/` or replace `data/raw/repo_b_planning_curricula.zip`.
2. If Repo B changes, refresh `artifacts/staging/extracted_archives/repo_b_planning_curricula/` with the reconnaissance workflow.
3. Run `pipeline/00_reconnaissance.py` to refresh inventory, structural probes, and source file hashes.
4. Run `pipeline/run_pipeline.py` to build a replacement SQLite database and refresh coverage, dictionary, and reconciliation reports.
5. Review `docs/RECONCILIATION_REPORT.md`; require an unexplained delta of zero before using the refreshed source catalogue.

The refresh script first creates and integrity-checks a consistent SQLite snapshot. It builds the replacement database separately, carries forward the saved library, planning-source records and reviews, Atlas records and history, user-created catalogue rows, and replays audited dataset edits. It swaps in the completed database only after the build succeeds. If the build fails, the current database remains active. Keep the dated pre-upgrade backup as a separate rollback copy.

## Review Atlas updates

Use the monthly procedure in [the Atlas user guide](ATLAS_USER_GUIDE.md). New project records and updates require a public source URL and a concise evidence note. Verify current project status, access, geography, and licence before changing a record. The [source register](ATLAS_SOURCE_REGISTER.md) lists the evidence dates, source coverage, and open retrieval issues. The monthly digest is based on updates entered locally; it is not a crawler or proof that no changes occurred.

## Check catalogue resource links

- `python pipeline/check_links.py` validates URI syntax and makes no network requests.
- `python pipeline/check_links.py --live --limit 25 --delay 0.5` checks a small sample with rate-limited HEAD/GET requests.
- `python pipeline/check_links.py --live --delay 0.5` refreshes all links. Network failures become `BLOCKED_OR_INCONCLUSIVE`; the original URL is preserved.

## Review and edit catalogue records

Use Library F for local dataset additions, edits, restore, CSV import, and open conflicts. Import previews report validation errors, duplicates, and conflicting URLs before committing. Dataset edits append to `edit_history_log` and are replayed over regenerated source records during the safe refresh.

## Update vocabularies

Domain terms live in `pipeline/run_pipeline.py` in `DOMAINS`; workflow terms live in `WORKFLOWS`. Keep mappings deterministic, include evidence terms, and change the inference method identifier when a rule's behavior changes. Rebuild and rerun the regression suite after vocabulary changes.

## Back up the saved library

Favourites, activity, and collections with notes and tags live in the local SQLite database. Library E exports the saved library as JSON or CSV and can download a full SQLite backup. Keep a copy away from the application folder before moving the app or the computer.
