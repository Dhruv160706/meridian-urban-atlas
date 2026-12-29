# Planning-school curriculum source register

Reviewed 12 November 2026. This register records the source-backed SPA Delhi B.Plan and SPA Bhopal B.Plan, MURP and integrated B.Plan–M.Plan URP curricula, with source vintage and scope limits.

## SPA New Delhi - Bachelor of Planning

| Source | Publisher | Use in NagarLens | Source detail |
|---|---|---|---|
| [Physical Planning course-curriculum listing](https://www.spa.ac.in/en/academics/departments/department-of-physical-planning/course-curriculum) | School of Planning and Architecture, New Delhi | Official curriculum landing page; lists B.Plan and integrated B.Planning-M.Planning files | Checked 12 November 2026. The page states it was last updated 7 October 2026. |
| [Undergraduate Planning Syllabus: 2022](https://spa.ac.in/sites/default/files/2024-05/B.Planning-Course-Curriculum.pdf) | SPA Delhi, Department of Physical Planning | 58 course and option rows across eight semesters; source titles, codes, credits, categories, evaluations, term totals and studio labels | The PDF identifies itself as the 2022 syllabus revision. It records revisions approved in 2015, 2016, 2018, 2019 and 2022; the PDF is hosted in a May 2024 path. Its examination scheme gives 223 credits total. |
| [Department of Physical Planning profile](https://www.spa.ac.in/department-of-physical-planning) | SPA Delhi | Programme context, duration and studio/internship description | The department page describes a four-year, eight-semester course with eight studios and field exercises, around forty theory subjects and two six-week internships. It also describes a separate five-year integrated programme. |

### SPA Delhi source scope

- The department curriculum page lists the syllabus PDF. The imported data follows the PDF revision 2022 and is not represented as a new 2026 syllabus.
- The eight published term totals are 30, 30, 30, 30, 28, 28, 25 and 22 credits. Three two-credit elective pools list multiple alternatives under shared codes; the PDF does not state how many alternatives students select. One selection in each pool is inferred from the published term totals and is labelled in the app.
- Five older SPA Delhi profile entries were updated to the official BPC/BPS codes while retaining their stable course IDs and previous profile codes in metadata. The 58 course/option rows link to editorial subject reading routes; those routes are not official assigned-reading lists.
- Local source copy: `artifacts/staging/spa-delhi-bplan-2022/B.Planning-Course-Curriculum.pdf`.
- Manifest and repeatable import: `data/curated/spa_delhi_bplan_2022.json` and `pipeline/apply_spa_delhi_bplan_2022.py`.
- Import provenance: 295 course-field records, three official links, eight semester records and 59 inferred domain tags. Pre-import backup: `data/backups/knowledge-before-spa-delhi-bplan-2022-20261112_045720.sqlite3`.

## SPA Bhopal · Bachelor of Planning

| Source | Publisher | Use in NagarLens | Source detail |
|---|---|---|---|
| [URP Department syllabus page](https://urp.spab.ac.in/academics/course-structure/syllabus) | Department of Urban and Regional Planning, SPA Bhopal | Current curriculum catalogue landing page; labels the file “B.Plan 2026 onwards” | Checked 12 November 2026. The page also lists separate B.Plan (5th-semester onwards), integrated B.Plan–M.Plan, and MURP documents; this import uses only the named B.Plan 2026-onward file. |
| [B.Plan 2026-onward syllabus PDF](https://drive.google.com/file/d/10cjL5sGrVw1gOewR4rcsvyuT9uB6TEZq/view) | SPA Bhopal | 62 course/option rows across eight semesters; titles, codes, source credits, categories, evaluation methods and semester labels; selected studio descriptions | The document is titled “B. Plan Scheme and Syllabus”, dated April 2025, and states approval at the 55th Board of Governors meeting on 3 February 2025. It assigns 20 total credits per semester and marks BPLN1107 as extra credit. |
| [SPA Bhopal undergraduate programme page](https://www.spabhopal.ac.in/Undergraduate.aspx) | SPA Bhopal | Cross-check of the four-year/eight-semester structure and core planning studio in each semester | Page describes progressive studio work, electives, GIS, and internships. This page describes the programme broadly; course rows come from the department's 2026-onward PDF. |

## Curation and uncertainty

- The official departmental page's “2026 onwards” label is retained. The syllabus itself is dated April 2025 and records Board of Governors approval on 3 February 2025.
- The older, separately hosted 2018 Senate-approved B.Plan syllabus is not mixed into the imported course records.
- The database stores every elective as an option because the syllabus lists alternatives. It also stores both thesis routes as alternatives and marks the semester 1 Universal Human Values course as extra credit; option credits are not summed as if all options were taken.
- Six studio descriptions are concise paraphrases of their detailed course pages. Other entries retain the published title, code, category, credit string and evaluation method; no missing outcome, instructor, fee, workload or cohort information is invented.
- The 12 subject reading routes in Digital Learning are editorial recommendations assembled from the existing publisher-linked library. They are not represented as SPA Bhopal's required course readings.
- This file covers the B.Plan curriculum only. It does not claim to capture the M.Plan or the integrated dual-degree curriculum, the actual courses taken by an individual student, or changes after the cited source.

## School facilities, research groups and student-work explorer · 12 November 2026

These image-led cards are supplementary source-linked discovery records, separate from curriculum verification. A research cluster is not described as a physical lab; city-context photography is labelled as such and is not presented as campus or student work.

| Institution | Official source | Explorer content |
|---|---|---|
| SPA Bhopal | [GIS laboratory](https://spabhopal.ac.in/GIS.aspx), [Graphics Laboratory](https://spabhopal.ac.in/GraphicsLab.aspx), [Centre for Geoinformatics](https://www.spabhopal.ac.in/Centers_GEOIC.aspx) | Geospatial lab, graphics/visualisation lab, geoinformatics research and training centre; official lab imagery where available |
| SPA New Delhi | [Labs](https://spa.ac.in/en/resources/labs), [Student Work](https://spa.ac.in/student-work), [Academic Projects PDF](https://spa.ac.in/sites/default/files/2024-05/Academic-Projects-List.pdf) | GIS, surveying/materials and conservation lab pages; numbered student-work gallery and academic-project archive. Numbered captions are preserved without inventing authors or topics. |
| CEPT University | [Faculty of Planning](https://cept.ac.in/faculty-of-planning), [Student portfolio platform](https://portfolio.cept.ac.in/), [2025 BUD programme brochure](https://cept.ac.in/media/docs/Programs-Brochure/Program-BUD_brochure2025.pdf) | CUPP, CWAS and Centre of Excellence in Urban Transport as research/programme partners; portfolio platform linking academic work. |
| MIT DUSP | [Labs directory](https://dusp.mit.edu/labs), [City Design and Development](https://dusp.mit.edu/city-design-and-development) | City Form Lab, Civic Data Design Lab and VIA Learning Lab; enTwine and Condor Street as published student/practicum work examples. |
| UCL Bartlett | [Research clusters](https://www.ucl.ac.uk/bartlett/planning/research/research-clusters), [Virtual BSP Expo 2020](https://www.ucl.ac.uk/bartlett/planning/about/virtual-bsp-expo-2020) | Research clusters are labelled as groups, not facilities; Expo is identified as a historical student-work archive. |

The explorer has 13 facility/centre/group cards and 10 student-work/portfolio links. Local city photographs are credited in `frontend/assets/city-media.json`; sourced lab/gallery previews link back to the originating institution. Card entry does not imply a facility is publicly accessible, currently equipped as described, or open to visitors. Student work remains subject to the institution's and authors' attribution and reuse terms.

## Local provenance

- Local source copy: `artifacts/staging/spab-bhopal-curriculum-2026/B-Plan-2026-onwards.pdf` (8,501,108 bytes when downloaded).
- Curated import manifest: `data/curated/spab_bhopal_bplan_2026.json`.
- Repeatable import and backup: `pipeline/apply_spab_bhopal_curriculum_2026.py`.
- The import adds a raw source record, source links and field provenance for course code, title, credits, source category and semester placement. Planning-domain tags and cross-school overlap leads are marked as inferred and require human review.
- A database backup from before this curriculum import is `data/backups/knowledge-before-spab-bplan-2026-20261112_021706.sqlite3`.

## SPA Bhopal · Master of Planning (Urban and Regional Planning)

| Source | Publisher | Use in NagarLens | Source detail |
|---|---|---|---|
| [URP Department syllabus page](https://urp.spab.ac.in/academics/course-structure/syllabus) | Department of Urban and Regional Planning, SPA Bhopal | Official syllabus index; labels a separate file “MURP 2026_Batch onwards.pdf” | Checked 12 November 2026. The same page distinguishes the MURP, B.Plan, integrated dual-degree and earlier-batch documents. |
| [MURP 2026-batch-onward scheme and syllabus PDF](https://drive.google.com/file/d/1xeX7ycfWOlakjxNh5QzsYjHkXuaiXFTY/view) | SPA Bhopal, Department of Urban and Regional Planning | 37 coded course and elective-option rows across four semesters; source credits, categories, learning domains, evaluation methods, choice groups, exit routes and major fields | The cover dates the document April 2025 and says it was approved at the 55th Board of Governors meeting on 3 February 2025. The official page labels it for the 2026 batch onwards. Semester summary tables list 20 credits each; all options are preserved separately and not summed together. |
| [SPA Bhopal JAAP PG 2026 information brochure](https://www.spab.ac.in/Admission2026/SPA_Bhopal_Information_Brochure_JAAP_PG_26.pdf) | SPA Bhopal | Cross-check of the live MURP programme description and cohort context | The brochure describes a four-semester MURP programme but states 25 credits per semester, conflicting with the department syllabus tables' 20 credits. The database transcribes course rows from the MURP syllabus PDF and flags the total-credit difference for confirmation. |
| [URP Department programme overview](https://urp.spab.ac.in/about) | Department of Urban and Regional Planning, SPA Bhopal | Programme-family context | The department describes B.Plan, MURP and an integrated dual-degree as separate offerings; this page is not used to invent individual MURP course rows. |

## MURP source conflicts and limits

- The MURP document's semester tables list four terms of 20 credits (80 by summing those table totals). The separate JAAP PG 2026 brochure states four terms of 25 credits. This conflict remains unresolved; the app highlights it and the rows retain the source-specific credit values from the syllabus PDF.
- The MURP preface describes a major as requiring at least 6 credits in a domain plus a 21-credit thesis in that domain. The semester tables list a 3-credit Pre-Thesis Research Design course and a 12-credit Thesis course. The app records both statements without trying to reconcile them.
- The four major fields and first-year exit route are transcribed from the MURP PDF. Course-by-course major-field assignments are not published in the semester summary tables and are not inferred.
- Twelve subject reading routes now map all 62 B.Plan and 37 MURP course codes exactly once. These publisher-linked routes are editorial recommendations, not required or institution-approved course reading lists.
- The integrated dual-degree is imported as its own programme and remains distinct from the standalone B.Plan/MURP records. Shared course codes are retained under the distinct degree; they do not imply that cohort rules, credits or sequence are interchangeable.

## MURP local provenance

- Local source copy: `artifacts/staging/spab-murp-2026/MURP-2026-batch-onwards.pdf` (4,953,989 bytes when downloaded); extracted working text is retained alongside it.
- Curated import manifest: `data/curated/spab_bhopal_murp_2026.json`.
- Repeatable import and automatic pre-import backup: `pipeline/apply_spab_bhopal_murp_2026.py`.
- The import adds 185 field-provenance rows for course codes, titles, credits, categories and semesters, plus official source links. Rule-derived subject domains and similarity overlaps remain labelled inferred / unreviewed.
- Latest pre-import backup: `data/backups/knowledge-before-spab-murp-2026-20261112_030742.sqlite3`.

## SPA Bhopal · Integrated B.Plan–M.Plan (Urban and Regional Planning)

| Source | Publisher | Use in NagarLens | Source detail |
|---|---|---|---|
| [URP Department syllabus page](https://urp.spab.ac.in/academics/course-structure/syllabus) | Department of Urban and Regional Planning, SPA Bhopal | Official syllabus index; lists “BPlan-MPlan Dual Degree (2026 onwards).pdf” | Checked 12 November 2026. The landing page distinguishes this integrated degree from the B.Plan and MURP files. |
| [Integrated B.Plan–M.Plan scheme and syllabus PDF](https://drive.google.com/file/d/1TZsUYALNe29FkXJO5GM7SuDgCZiP-dht/view) | SPA Bhopal, Department of Urban and Regional Planning | 80 unique course/option rows across ten semesters; term totals, source choice rules, five cumulative exit milestones and the detailed URP stream | The PDF cover is dated April 2025 and records approval at the 55th Board of Governors meeting on 3 February 2025. The department labels it “2026 onwards”. It lists 20 credits per term (200 total). |

### Integrated curriculum scope and choices

- The detailed sequence captured is the Urban and Regional Planning stream only. The PDF also names Environmental Planning and Transport Planning and Logistics Management as possible specializations, but this import does not invent their advanced-term courses.
- The document lists cumulative exits after years 1–5 at 40, 80, 120, 160 and 200 credits. Its 2025 JEE Paper 2B eligibility description is source-era information, not a current admissions promise.
- Semesters 1–6 match the separately listed B.Plan 2026-onward codes, titles and credits and are stored again under this distinct programme. Semesters 8–10 match the MURP titles and credits. Semester 7 is source-specific: select one 10-credit 7A research or extended internship route, then complete the 1B shared courses.
- Semester choice groups remain separate options rather than being summed as if all choices were taken. Term totals validate to 20 credits after applying each source-defined choice rule. The 7A/1B calendar dates are described by the PDF as tentative.
- The department file label is retained as “2026 onwards”; the document itself is dated April 2025. Do not present source-era admissions requirements or tentative dates as current without a newer official source.

### Integrated local provenance

- Local PDF: `artifacts/staging/spab-integrated-2026/BPlan-MPlan-Dual-Degree-2026.pdf` (11,354,452 bytes).
- Curated manifest: `data/curated/spab_bhopal_integrated_dual_2026.json`.
- Repeatable import: `pipeline/apply_spab_bhopal_integrated_dual_2026.py`; it records source-page provenance, course links, editorial reading routes and inferred domain tags.
- Applied to the live catalogue with 80 course rows, ten semester records and 411 provenance rows. Pre-import backup: `data/backups/knowledge-before-spab-integrated-dual-2026-20261112_040110.sqlite3`.
