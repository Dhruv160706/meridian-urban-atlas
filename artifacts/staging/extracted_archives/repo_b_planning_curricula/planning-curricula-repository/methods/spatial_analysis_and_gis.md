# Spatial analysis and GIS

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified. This guide is methodological advice; institution-specific and legal claims require dated primary sources.

## Table of contents

- [Set up a defensible analysis](#set-up-a-defensible-analysis)
- [Workflow](#workflow)
- [Methods](#methods)
- [Reproducibility and limits](#reproducibility-and-limits)

## Set up a defensible analysis

Geographic information systems (GIS) store, inspect and analyse spatial data. Before opening a project, define the question, geographic extent, coordinate reference system, scale, date and smallest unit that can be responsibly reported. Keep raw inputs read-only and record source, licence, access date and transformations.

## Workflow

1. Inventory layers and metadata; check geometry, coordinate reference system, dates and licence.
2. Align projections and units; inspect topology, duplicates, gaps and geocoding uncertainty.
3. Join using documented keys; validate unmatched records and many-to-many joins.
4. Choose the analysis scale and method to fit the question; test alternate boundaries or distance assumptions.
5. Map missingness and uncertainty with the result; export a legend, source note and reproducible steps.

## Methods

- **Overlay and suitability:** state each criterion, weight, exclusion and constraint; run sensitivity cases.
- **Network access:** use a routable network, mode, barriers, speed assumptions and destination definition; straight-line buffers are only a rough proxy.
- **Spatial joins and rates:** check denominators and boundary mismatch; avoid comparing unstable small-area rates without uncertainty.
- **Spatial autocorrelation:** distinguish global clustering from local hot spots; correct interpretation for multiple testing and neighbourhood definition.
- **Spatial interpolation:** use only where a defensible sampling and spatial process support it; do not treat a smooth surface as observed fact.

## Reproducibility and limits

Preserve a project file, layer manifest, coordinate system, processing history and derived-data lineage. QGIS and ArcGIS Pro are suitable GIS platforms; Python/R can automate workflows. Tool availability does not establish data quality. Follow dataset licences and protect sensitive coordinates.

The modifiable areal unit problem (MAUP) means patterns can change with the size or shape of zones. Administrative wards are not neutral analytical units. In India, urban boundaries and ward vintages may change; document the boundary source and crosswalk if comparing time periods.

**Common mistakes:** measuring distances in geographic degrees; using current boundaries for historical data without crosswalks; joining on names alone; presenting a visually precise map from uncertain inputs.
