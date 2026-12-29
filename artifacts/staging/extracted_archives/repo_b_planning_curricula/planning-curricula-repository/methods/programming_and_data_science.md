# Programming and data science

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified. This guide is methodological advice; institution-specific and legal claims require dated primary sources.

## Table of contents

- [Tool choices](#tool-choices)
- [Reproducible workflow](#reproducible-workflow)
- [Spatial data stack](#spatial-data-stack)
- [Machine learning safeguards](#machine-learning-safeguards)

## Tool choices

| Tool | Typical planning role | Start with |
|---|---|---|
| Python | Data cleaning, automation, modelling, notebooks | pandas, GeoPandas, rasterio, scikit-learn where suitable |
| R | Statistics, survey analysis, visualization | tidy data, explicit scripts, package/session record |
| SQL | Query structured records | SELECT/JOIN/GROUP BY, constraints, explain plans |
| PostGIS | Store and query spatial data in PostgreSQL | geometry types, spatial indexes, SRID and validity checks |
| PySAL | Spatial analysis in Python | weights definition and spatial assumptions |
| Git | Track code and analysis changes | small commits, README, data access instructions |

Packages and interfaces change; verify the version and official documentation for the task. Keep personal data, credentials and restricted datasets out of public repositories.

## Reproducible workflow

Create a project with separate raw, interim and derived data; write a README and data dictionary; script each transformation; pin or record package versions; set random seeds where relevant; add assertions for row counts, ranges, coordinate systems and missing values. A notebook should tell a complete story and run from a clean state. Store large or restricted data separately and document how to obtain it legally.

## Spatial data stack

Use GeoPandas for vector workflows, raster libraries for imagery, PostGIS for shared spatial storage and PySAL for selected spatial statistics. Confirm geometry validity, coordinate reference systems, units and join keys. A working pipeline can still produce invalid results if the inputs or unit of analysis are wrong.

## Machine learning safeguards

Define a prediction target and decision use before fitting. Split data by time or geography when random splits would leak neighbouring or future information. Compare against simple baselines, inspect subgroup error, calibration and class imbalance, and explain the cost of false positives and negatives. Feature importance is not causal explanation. Avoid facial recognition or sensitive profiling for planning decisions; assess privacy, bias, contestability and human oversight.

**Practice exercise:** build an auditable pipeline for a small public dataset and include a source note, validation checks, limitations and one reproducible chart or map.
