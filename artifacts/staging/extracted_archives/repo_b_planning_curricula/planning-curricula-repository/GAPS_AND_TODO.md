# Gaps and TODO

**Last verified:** 2026-10-25
**Verification legend:** Verified / Partly verified / Seed-only / Unverified.

**Status:** open audit queue  
**Last updated:** 2026-10-25

## Table of contents

- [Highest-priority work](#highest-priority-work)
- [Coverage against requested targets](#coverage-against-requested-targets)
- [Source and verification gaps](#source-and-verification-gaps)
- [Known limits of the current build](#known-limits-of-the-current-build)

## Highest-priority work

1. **Finish seed reconciliation.** Split all 19 extracted page blocks into atomic concepts, formulas, course titles/codes, readings, laws, standards and numeric claims. Give each claim a stable ID and page reference; mark kept, corrected, removed or unresolved with a reason.
2. **Verify seed bibliography.** The 20 seed book records remain Seed-only. Check authors, year, edition and publisher/catalogue evidence; verify school assignments separately. Do not count a publisher record as evidence that a school teaches a book.
3. **Expand institute audit.** Only 14 profiles have been created from the 75-name candidate queue. Reach 45 only through an official programme page or dated curriculum, and record programme, department, units/credits, course evidence, studio information and limits individually.
4. **Grow concepts and readings carefully.** Current structured coverage is 47 concepts and 58 reading/source records. Add sourced, deduplicated records by domain and map each new item to its source and a stable ID.
5. **Check laws and standards by jurisdiction and edition.** Audit the current amendment/consolidation status of the Madhya Pradesh planning law and each relevant state act. Add edition-specific sources for National Building Code, Indian Roads Congress, Bureau of Indian Standards, CPHEEO and locally adopted development-control rules before repeating numeric values.
6. **Improve course crosswalk depth.** Current crosswalk has 20 rows and limited year/version coverage. Verify course codes and credits against adopted, current syllabi; separate required courses, electives, catalogue options and historical offerings.
7. **Complete source and reading quality checks.** Confirm publisher, DOI or library catalogue metadata, lawful access and stable URLs; identify dead links and replacement official URLs; add reading assignment evidence only where a syllabus names the item.

## Coverage against requested targets

| Target | Present | Gap |
|---|---:|---:|
| Concepts | 47 | 1,453 below the requested 1,500 target |
| Readings | 58 | 1,142 below the requested 1,200 target |
| Audited institute profiles | 14 | 31 below the requested 45 target |
| Department/domain pages | 28 | Page count met; content depth and seed mapping remain incomplete |
| Course crosswalk rows | 20 | Not a complete course inventory |
| Seed claim ledger | 19 page blocks | Not atomic; no claim-by-claim completeness guarantee |

These are explicit coverage gaps, not a claim that the larger targets are inherently unattainable. Do not add placeholder or invented records to close them.

## Source and verification gaps

- All 20 supplied-book records are Seed-only; their metadata and course assignment status remain unchecked.
- 14 reading/source records and 31 concepts are Partly verified; their source pages establish only some fields.
- Several concept origins, global case examples and institute teaching claims are intentionally left general or open because source evidence was not checked.
- SPA Vijayawada course structure is tied to a 2019-20 onward document and needs a current-version check.
- Institute credit systems use unlike units. The repository does not convert ECTS, US semester units and Indian credits.
- URDPFI, service benchmarks and manuals must be distinguished from binding local regulations and adopted standards.
- The 2026 India NDC is used as the currently listed UNFCCC filing; 2022 is retained as historical. Future filings may supersede it.
- The national legal reference for the Madhya Pradesh planning statute is not yet established; current amendment status is open.

## Known limits of the current build

The PDF binary and extracted page text are retained, but layout-dependent tables and code lists need visual reconciliation. The extraction utility found no separate table objects. The seed ledger therefore preserves every page block but does not yet prove that every item in the seed was separately represented. Department pages contain initial concept selections, not exhaustive syllabi. Reading shelves include official plans, laws, curriculum sources and reports as well as books; not every item is a conventional academic reading. The institute comparison must not be interpreted as a ranking or accreditation assessment.

Continue the next audit from this file and the detailed notes in SEED_RECONCILIATION.md.
