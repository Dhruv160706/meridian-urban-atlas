# Scope and taxonomy

**Project:** Practitioner-grade catalogue of openly usable, conditionally accessible, academic, and commercial geospatial data for planning.  
**Audience:** Planning students and practitioners in India and South Asia using GIS, remote sensing, Google Earth Engine, QGIS, statistical tools, and field surveys.  
**Scope baseline written:** 2026-10-24  
**Cataloguing begins only after this scope is established.**

## Geographic and access scope

- Give India and South Asia priority while maintaining a global baseline.
- Include openly downloadable data, APIs, portals, research-only and request-based sources, conditional emergency access, and commercial products. Label access conditions plainly.
- Prefer official custodians and authoritative catalogues. A catalogue entry is a dataset, product, portal, service, or method only when it has a distinct practical access point or data product; avoid counting mirrors and individual map tiles as separate datasets.
- Keep live service status, licence, access route, and verification date distinct. A portal being reachable does not verify every layer it hosts.

## Taxonomy

The 31 requested catalog files are the primary taxonomy. Cross-cutting additions to include where applicable: (a) uncertainty, validation and reference data; (b) geospatial APIs, identifiers and gazetteers; (c) indigenous/community data governance and sensitive data; (d) metadata standards, discovery and preservation; and (e) field methods and ethical/privacy safeguards. These additions should be placed in the closest catalog and called out in the scope; they do not replace the requested files.

1. Optical satellite remote sensing
2. Radar/SAR remote sensing
3. Thermal, hyperspectral and LiDAR remote sensing
4. Very-high-resolution and centimetre-scale imagery, including conditional and emergency programs
5. Elevation, terrain and bathymetry
6. Land use, land cover and change
7. Climate, weather and atmosphere
8. Hydrology, water quality and groundwater
9. Soil, geology and agriculture
10. Vegetation, forests, biodiversity and protected areas
11. Population, demography, census and socioeconomic data
12. Housing, poverty, deprivation, health and education
13. Built environment, buildings and settlements
14. Transport, mobility, traffic, GPS and trajectories
15. Commercial/proprietary mobility data
16. Crowdsourcing and volunteered geographic information
17. Street-level and ground imagery
18. Night lights, emissions, air quality and pollution
19. Disaster, hazard, risk and emergency response
20. Climate risks: flood, cyclone, heat, landslide, earthquake and drought
21. Economic activity, industry, employment and markets
22. Infrastructure, utilities, energy and telecommunications
23. Cadastre, land records, property tax and zoning
24. Administrative boundaries, gazetteers and geocoding
25. Government open-data portals by country
26. India-specific portals and schemes, including state and union-territory sources
27. Survey and field-data methods and tools
28. SDG indicators, global indices and reports
29. Historical archives and time series
30. APIs, apps, discovery and access tools
31. AI-ready datasets, benchmarks and pretrained models

## Required record schema

Every structured record will carry all requested fields: `id`, `name`, `provider / custodian`, `category and sub-category`, `description`, `spatial resolution`, `temporal resolution and coverage`, `spatial coverage`, `data type`, `format`, `access method`, `access URL`, `GEE catalog ID if available`, `licence and cost`, `access conditions`, `typical planning uses`, `known limitations / accuracy caveats`, `India relevance`, `last verified date`, and `confidence`. Unknowns will be explicit (`Not stated`, `Not applicable`, or `Unknown`) and lower confidence, never guessed. Official-source links are the evidence trail.

## Verification and counting rules

- “Verified” means an official/provider page was opened on the stated date and supports the entry’s identity and the claims made. Each field may still be marked not stated.
- “Partly verified” means the provider confirms the product/access point but one or more required properties (e.g. licence, exact resolution, dates, or current status) were not confirmed.
- “Unverified” means the access point or material claims could not be confirmed. Such records belong in gaps or explicitly unverified subsets and do not count toward verified coverage.
- Count one distinct product/platform per stable provider offering. A family with materially different product collections can have multiple records; related bands or tiles do not.
- For commercial products, record only official product pages and label academic paths as “contact/request” unless an official program documents more.
- For portals, do not imply every hosted dataset has the portal’s overall licence.

## Incremental phases

1. Establish this scope before cataloguing.
2. Harvest by category, writing each category after researching it.
3. Verify provider pages, resolution, coverage, licence, and access; validate URLs and flag uncertain claims.
4. Build planning-task cross-indexes from the catalog.
5. Audit for special-access, regional, academic, emergency, request-only, and newly launched sources; record unresolved gaps.
6. Check schema completeness, deduplication, counts, links, and repository navigation.

## Planned output

See the user-requested 31 category files, planning-task indexes, CSV and JSON master catalogs, link validator, index builder, README, master index, changelog, and gaps log. A progress log will record completed phases and actual record counts. The final count is the number of distinct records actually entered, never an aspirational estimate.
