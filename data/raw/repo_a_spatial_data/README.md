# Spatial Data Repository

A practitioner-oriented directory of geospatial data and access routes for urban, regional, rural, environmental and disaster planning, with India and South Asia prioritized and global sources included for context.

## Start here

- Browse [00_MASTER_INDEX.md](00_MASTER_INDEX.md) for all 31 categories, counts, planning-task indexes and highlighted special-access sources.
- Open a category file in [`catalog/`](catalog/) for an overview and readable tables.
- Use [`data/master_catalog.csv`](data/master_catalog.csv) for spreadsheet filters and [`data/master_catalog.json`](data/master_catalog.json) for scripts and applications. Each row contains the full schema.
- Use [`by_planning_task/`](by_planning_task/) for a first-pass data stack for common studio and planning tasks.
- Read [`SCOPE.md`](SCOPE.md) for taxonomy, counting and confidence rules, and [`GAPS_AND_TODO.md`](GAPS_AND_TODO.md) before treating the catalog as complete.

## Legend

- **Verified** — an official provider page was checked on the stated date and supports the identity and claims recorded.
- **Partly verified** — the product or access point is supported, but one or more fields (such as licence, exact scale, coverage, update date or current status) still need product-level confirmation.
- **Unverified** — a lead is recorded but the source or material claims could not be confirmed. Do not use it as evidence until checked.
- `Not stated` / `Not listed` / `Unknown` mean the linked source did not establish that field. They are not estimates.
- **Portal** does not mean every hosted layer is downloadable, current or openly licensed. Follow the dataset-level source and terms.
- **Free** does not mean unrestricted redistribution, commercial reuse or free processing/cloud compute.

## Search

Use spreadsheet filters on `category`, `sub_category`, `spatial_coverage`, `access_method`, `licence_and_cost`, `india_relevance` and `confidence`. Search by source name, sensor, product acronym, state, task or planning use. The ID is stable within this snapshot and is used in generated planning indexes. The validator checks each distinct access/source URL once and saves its result in `data/link_validation.csv`.

## Contribute or refresh

1. Check the official custodian or authoritative product catalogue first. Add a record only when there is a distinct dataset, product, portal, API, method or documented access route.
2. Fill all schema fields. For unknowns, write `Not stated` or explain what remains unknown; do not infer licence, resolution, coverage or current status from a general portal page.
3. Cite the official access page and, when different, the metadata/specification page. Record an ISO date for the check.
4. Set confidence using [`SCOPE.md`](SCOPE.md). Keep request-only, research-only, paid and event-activated routes visible.
5. Add/update records in the CSV, regenerate the structured mirror and indexes with `python scripts/build_index.py`, then run `python scripts/validate_links.py`.
6. Update [`GAPS_AND_TODO.md`](GAPS_AND_TODO.md), [`CHANGELOG.md`](CHANGELOG.md) and [`PROGRESS.md`](PROGRESS.md) with material changes. Review generated diffs, duplicate IDs and category counts before committing.

The harvested Earth Engine layer can be refreshed with `python scripts/harvest_earth_engine.py`; rebuild the CSV-backed outputs afterward and re-check provider terms. The curated-source layer is maintained in `scripts/curate_sources.py` and emitted to `data/curated_sources.json`.

## Reproducibility and limits

This snapshot contains 1,407 distinct records: 1,164 collections discovered from Google's official Earth Engine STAC catalogue plus 243 curated complementary sources, portals, products and methods. Earth Engine records are explicitly about the hosted collection and point to collection documentation; original custodians, rights and scientific suitability can differ. The catalogue is a discovery aid, not a legal rights opinion, engineering survey, or guarantee of availability. Verify the item, data vintage, scale, accuracy, terms and access route before use or publication.

## Repository layout

- `catalog/` — 31 category files.
- `by_planning_task/` — generated task cross-indexes.
- `data/` — machine-readable master catalogs, curated layer and URL-check results.
- `scripts/` — harvest, build and link-check utilities.
- `SCOPE.md`, `GAPS_AND_TODO.md`, `PROGRESS.md`, `CHANGELOG.md` — governance and progress records.
