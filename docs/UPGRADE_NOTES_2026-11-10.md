# Upgrade notes — 10 November 2026

- Added 20 planning-source records with official links, source vintage, geography, file types, access conditions, licence notes, limitations, review status and clearly marked AI-synthesized planning guidance.
- Added a searchable, filterable source library to Module A; source matches now appear in Module D; linked policy and method references from Modules B and C; added a review queue and source-entry form to Module F.
- Kept source metadata in a separate SQLite table. The Survey of India link already existed as dataset `soi-old-maps`; the source record points to it, preventing a duplicate catalogue entry.
- Moved favourites, collections and recent activity into the existing local SQLite database while keeping Edge local storage as a migration/recovery fallback. On startup, browser saves merge into the database.
- Added downloads for a complete SQLite backup and a portable personal-library JSON file.
- Refined the visual hierarchy, source cards and small-screen layout. The app remains local to this computer.
- Added regression checks for source search/review, personal-library persistence and backup export.

## Verification

- Full test suite: 17 tests passed against a copied, isolated database.
- Frontend JavaScript syntax and six module entry points passed.
- Production catalogue counts were not rebuilt or replaced.


## Follow-up — 11 November 2026

- Added full personal-library export in JSON and spreadsheet-friendly CSV, including favourites, collection contents, notes, tags and recent activity.
- Added a JSON restore flow in Modules E and F. Restore merges data without deleting existing saves, skips duplicate items, combines collection tags/notes, and keeps same-ID/different-name collections separately.
- CSV export protects spreadsheet users from cells being interpreted as formulas.
- Added import limits and format checks so unrelated or oversized JSON files are rejected before saving.
- Added regression coverage for export, import, duplicate-safe repeat imports and invalid backup files.
- Added dataset filter facets for temporal coverage, resolution, format, access, licence, publisher, planning discipline, data type and link classification, with active filters removable from the results view.
- Added deterministic catalogue sorting and a touch-friendly collapsible filter panel for phone widths.
- Added citation-copy buttons to dataset and planning-source details, including available publisher, link, vintage/licence and access-date information.
- Updated the quick guide and README to explain expanded filters, citation copying and persistent local-database saves.
- Verification: 19 tests passed against an isolated database copy; the production database was not modified.
