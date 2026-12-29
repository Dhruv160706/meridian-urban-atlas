# Defect Log

This log records the implementation defects encountered during the build, their disposition, and remaining product gaps as of 2026-11-11.

## Resolved

| Defect | Resolution |
|---|---|
| Initial reconciliation accounting double-counted explicit exclusions and produced a negative unexplained delta. | Reconciliation now derives the excluded count as `max(0, source_count - loaded_count - merged_duplicate_count)` and verifies a zero unexplained delta per file and in total. |
| An early JavaScript syntax error prevented the frontend bundle from parsing. | Corrected the syntax and added `node --check frontend/app.js` to the frontend smoke check. |
| A dataset API response used the wrong field name for one displayed source property. | Aligned the API response and frontend field access; search and dataset detail flows are covered by regression checks. |
| A dialog helper invoked the native show behavior twice. | Removed the duplicate invocation; Escape-to-close was included in the interaction review. |
| CSV import did not consistently flag duplicates within a single import batch. | Added within-batch duplicate handling and conflict reporting; Module F import behavior is covered by an end-to-end test. |
| Mutations rebuilt the full search index and caused the test harness request timeout. | Changed mutation indexing to update affected records incrementally and raised the test harness startup/request allowance. The production database remains isolated during the suite. |
| Atlas status-label updates retriggered the module MutationObserver continuously, leaving the browser on the loading screen while the local API remained healthy. | Made label updates no-op when text is unchanged and paused the observer during enhancement. The overview now renders before saved-record sync. Verified the loaded overview in the in-app Chromium browser; Edge-specific post-fix verification remains outstanding. |
| The installed SQLite runtime did not include FTS5. | Added persistent search-index and token tables and a deterministic case-folded substring/typo-correction fallback. This is a documented capability reduction, not an FTS5 implementation. |
| Edge could continue to show repeated school-preview imagery after the showcase data had been updated. | The shell still requested the unchanged `school-showcase.js` asset version, allowing the earlier script to remain cached. Bumped the Schools and Learning script/style version tags; current source data now has no duplicate image URLs inside the facilities or student-work view. A direct Edge reload is still needed to confirm the visible correction. |

## Open limitations

- Search does not use FTS5/BM25 and does not support Boolean, phrase, or semantic query behavior.
- Module A visible filtering is limited to category and geography.
- Completeness is calculated as a 12-field percentage rather than the requested weighted completeness formula.
- Catalogue exports are CSV only and do not include a separate provenance column for every exported field; XLSX is not implemented. Personal-library JSON/CSV export and safe merge restore are implemented.
- Inferred topic coverage remains a curated vocabulary of 13 planning domains and 10 workflows; it is a discovery aid rather than a complete planning thesaurus.
- The curriculum source data provides no semester assignments and produces one exact overlap candidate, limiting validation breadth.
- All-link current availability is not checked. Two source-snapshot URLs are marked broken, while the latest five-URL live sample had one redirect.
- Automated visual screenshot capture is not included; visual review was manual across the documented viewport and theme set.

See [Test and Verification Report](TEST_AND_VERIFICATION_REPORT.md), [Known Limitations](KNOWN_LIMITATIONS.md), and the pipeline reports under `artifacts/reports/` for evidence.
