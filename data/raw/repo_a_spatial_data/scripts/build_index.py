#!/usr/bin/env python3
"""Regenerate the JSON mirror, 31 category files, task indexes and master index from CSV."""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
CSV_PATH = BASE / "data" / "master_catalog.csv"
JSON_PATH = BASE / "data" / "master_catalog.json"
DATE = "2026-10-24"

FIELDS = [
    "id", "name", "provider_custodian", "category", "sub_category", "description",
    "spatial_resolution", "temporal_resolution_and_coverage", "spatial_coverage",
    "data_type", "format", "access_method", "access_url", "gee_catalog_id",
    "licence_and_cost", "access_conditions", "typical_planning_uses",
    "known_limitations_accuracy_caveats", "india_relevance", "last_verified_date",
    "confidence", "source_metadata_url",
]

CATS = [
 (1,"01_remote_sensing_optical.md","Optical satellite remote sensing","Use for spectral, multispectral and optical-image baselines; check cloud, acquisition date, pixel size and original sensor product.", ["landsat-archive","copernicus-data-space"]),
 (2,"02_remote_sensing_radar_sar.md","Radar / SAR remote sensing","Use when cloud, darkness or surface deformation matters; distinguish amplitude, coherence, polarimetry and derived products.", ["iceye-open-data","capella-open-data","sentinel-asia"]),
 (3,"03_remote_sensing_thermal_hyperspectral_lidar.md","Thermal, hyperspectral and LiDAR remote sensing","Use for temperature, material spectra, canopy structure and point-cloud products; sensor physics and acquisition conditions shape interpretation.", ["firms-active-fire","nasa-power"]),
 (4,"04_very_high_resolution_and_cm_scale_imagery.md","Very-high-resolution and centimetre-scale imagery","Use for detailed site and building interpretation when the area, date and access terms support it; emergency and program imagery is conditional.", ["planet-nicfi","vantor-open-data","international-charter","copernicus-ems","unosat","sentinel-asia","nasa-disasters-portal","noaa-ngs-emergency-imagery","openaerialmap","svamitva","bhuvan-disaster","iceye-open-data","umbra-open-data","capella-open-data"]),
 (5,"05_elevation_terrain_bathymetry.md","Elevation, terrain and bathymetry","Use for terrain, slope, catchments and bathymetric context; grid spacing is not vertical accuracy.", ["srtm","copernicus-dem","cartodem","icesat-2-atl08","gedi-l2a","gebco","opentopography"]),
 (6,"06_land_use_land_cover_and_change.md","Land use, land cover and change","Use for regional cover baselines and change screening; classification legends, epochs and validation differ by product.", ["gee-alphaearth","bhuvan","vedas"]),
 (7,"07_climate_weather_atmosphere.md","Climate, weather and atmosphere","Use for climate covariates and hazard context; separate observed station records, satellite products, reanalysis, forecasts and scenarios.", ["imd-grid-data","imd-rainfall-quarter-degree","nasa-power","mosdac"]),
 (8,"08_hydrology_water_quality_groundwater.md","Hydrology, water quality and groundwater","Use for watersheds, water bodies, groundwater and water-service context; monitoring density and model assumptions vary.", ["india-wris","nwdp","cgwb-groundwater","india-wetlands-atlas","jrc-global-surface-water","hydrosheds","hydrolakes","aqueduct-water-risk"]),
 (9,"09_soil_geology_agriculture.md","Soil, geology and agriculture","Use for soil, mineral and crop-suitability screening; national and global mapping scales may be too coarse for parcel decisions.", ["gsi-bhukosh","gsi-ngdr"]),
 (10,"10_vegetation_forest_biodiversity_protected_areas.md","Vegetation, forests, biodiversity and protected areas","Use for habitat and forest screening; distinguish remote-sensing indicators from species observations and legal protected-area boundaries.", ["inaturalist","ebird","vedas"]),
 (11,"11_population_demography_census_socioeconomic.md","Population, demography, census and socioeconomic data","Use for population denominators and socioeconomic context; year, boundary vintage and privacy protection matter.", ["census-population-finder","census-library","mission-antyodaya","worldpop","meta-high-resolution-population","ghsl-pop","ipums"]),
 (12,"12_housing_poverty_deprivation_health_education.md","Housing, poverty, deprivation, health and education","Use for household, service and facility planning; protect sensitive records and distinguish dashboards from downloadable microdata.", ["udise-plus","pmay-urban"]),
 (13,"13_built_environment_buildings_footprints_settlements.md","Built environment, buildings and settlements","Use for building and settlement morphology screening; automated footprints need local QA and may be incomplete.", ["microsoft-buildings","google-open-buildings","overture-buildings","bhuvan-panchayat"]),
 (14,"14_transport_mobility_traffic_gps_trajectory.md","Transport, mobility, traffic, GPS and trajectories","Use for transport networks, public-transit feeds and traffic context; completeness, representativeness and feed currency vary.", ["osm","gtfs-standard","mobility-database","transitland","gtfs-india","telraam"]),
 (15,"15_commercial_and_proprietary_mobility_data.md","Commercial and proprietary mobility data","Use when project budgets, procurement, research eligibility and privacy safeguards support access; most products are not open bulk datasets.", ["tomtom-traffic-stats","tomtom-od","here-traffic-analytics","inrix-analytics","streetlight","mapbox-movement","google-popular-times","google-places-insights","google-environmental-insights","strava-metro","uber-movement-status","placer-ai","veraset","safegraph","cuebiq","ola-mobility-public","fastag-nhai-public"]),
 (16,"16_crowdsourced_and_vgi.md","Crowdsourcing and volunteered geographic information","Use for flexible, detailed map features and observations; document contributor bias, source history, and database-level licence obligations.", ["osm","overture-maps","wikimapia","foursquare-places","inaturalist","ebird"]),
 (17,"17_street_level_and_ground_imagery.md","Street-level and ground imagery","Use for streetscape audits and visual inspection; image dates, coverage, privacy and reuse terms vary by contributor.", ["mapillary","kartaview"]),
 (18,"18_night_lights_emissions_air_quality_pollution.md","Night lights, emissions, air quality and pollution","Use for emissions and pollution context; modeled inventories, satellite proxies and in-situ monitor readings are different evidence types.", ["firms-active-fire","cpcb-namp","cpcb-caaqms","safar-air-quality","openaq","wustl-pm25","climate-trace","edgar-emissions","odiac"]),
 (19,"19_disaster_hazard_risk_emergency_response.md","Disaster, hazard, risk and emergency response","Use for event mapping, exposure and response; check activation eligibility, publication lag, event footprint and source-image rights.", ["international-charter","copernicus-ems","unosat","sentinel-asia","nasa-disasters-portal","bhuvan-disaster","ndem","sachet-ndma","india-flood-forecasting","firms-active-fire","global-flood-database","glofas","coolr"]),
 (20,"20_climate_risk_flood_cyclone_heat_landslide_earthquake_drought.md","Climate risks and climate hazards","Use for early-stage climate-risk screening; modeled or coarse products are not local engineering assessments.", ["thinkhazard","glofas","global-flood-database","aqueduct-water-risk","nasa-power"]),
 (21,"21_economic_activity_industry_employment_markets.md","Economic activity, industry, employment and markets","Use for regional economic baselines and access studies; statistical definitions, geography and release years must align.", ["world-bank-open-data","data-gov-india"]),
 (22,"22_infrastructure_utilities_energy_telecom.md","Infrastructure, utilities, energy and telecommunications","Use for asset and service coverage screening; verify location accuracy, update date and operational status.", ["pmgsy-geosadak","jal-jeevan-mission","vedas","bhuvan"]),
 (23,"23_cadastral_land_records_property_tax_zoning.md","Cadastre, land records, property tax and zoning","Use for legal and planning context only after confirming authority, parcel vintage and access; portal display does not establish legal status.", ["survey-of-india-online-maps","indiamaps","bhuvan-panchayat","svamitva"]),
 (24,"24_administrative_boundaries_gazetteers_geocoding.md","Administrative boundaries, gazetteers and geocoding","Use to join indicators and geocode places; boundary vintage and official status are essential.", ["natural-earth","geonames","census-library","survey-of-india-online-maps"]),
 (25,"25_government_open_data_portals_by_country.md","Government open-data portals by country","Use as discovery gateways; verify licence, data level and update status on each dataset record.", ["data-gov-india","data-gov-us","data-europa","data-canada","data-uk","data-australia","data-brazil","data-nz","data-singapore"]),
 (26,"26_india_specific_portals_and_schemes.md","India-specific portals and schemes","Use as a first stop for India-held data; each portal has separate access, download, privacy and licence conditions.", ["bhuvan","bhoonidhi","mosdac","vedas","ndem","bhuvan-panchayat","survey-of-india-online-maps","indiamaps","nsdi","stategis-directory","bharat-maps","gsi-bhukosh","gsi-ngdr","india-wris","nwdp","cgwb-groundwater","imd-grid-data","cpcb-namp","census-library","mission-antyodaya","udise-plus","pmgsy-geosadak","pmay-urban","jal-jeevan-mission","gram-manchitra","sachet-ndma","india-wetlands-atlas","india-flood-forecasting"]),
 (27,"27_survey_and_field_data_methods_and_tools.md","Survey and field-data methods and tools","Use when existing sources do not resolve local questions; choose a sampling frame, permissions, QA plan, privacy safeguards and field method before collection.", ["irc-traffic-census","irc-traffic-surveys","ihmcl-traffic-survey","kobo-toolbox","odk","survey123","drone-field-survey","gtfs-standard"]),
 (28,"28_sdg_indicators_global_indices_and_reports.md","SDG indicators, global indices and reports","Use for benchmarking and monitoring; inspect indicator definitions, uncertainty and geographic comparability before combining.", ["sdg-global-database","world-bank-open-data","un-habitat-guo","who-gis-health","faostat","unep-data","undp-hdi","oecd-regional","ihme-gbd","our-world-in-data","hdx","emdat","gar-atlas"]),
 (29,"29_historical_archives_and_time_series.md","Historical archives and time series","Use for long-run change analysis; georeferencing, boundary change and acquisition date limit direct comparison.", ["landsat-archive","corona-archive","soi-old-maps","census-historical","david-rumsey"]),
 (30,"30_apis_apps_and_access_tools.md","APIs, apps, discovery and access tools","Use to discover and operationalize data; access tools are not datasets, and API quotas and provider terms still apply.", ["earthdata-search","copernicus-data-space","planetary-computer","aws-open-data","stac-index","data-gov-india","mobility-database","transitland"]),
 (31,"31_ai_ready_datasets_and_pretrained_models.md","AI-ready datasets, benchmarks and pretrained models","Use for model training and transfer only after reviewing dataset licences, label quality, geographic bias, benchmark split and model card.", ["google-alphaearth","prithvi-model","clay-model","satmae-benchmark"]),
]

TASKS = [
 ("urban_sprawl.md","Urban sprawl and urban growth",[6,13,24,11,5,1,3], ["worldcover","dynamic world","ghsl","built","impervious","landsat","sentinel-2","population","dem","natural-earth"], ["census-population-finder","census-library","google-open-buildings","microsoft-buildings","overture-buildings","natural-earth"]),
 ("lake_and_water_vulnerability.md","Lake and water vulnerability",[8,19,7,6,24,11], ["surface water","hydrolakes","hydrosheds","wetland","groundwater","rainfall","flood","water quality"], ["jrc-global-surface-water","hydrosheds","hydrolakes","india-wris","nwdp","cgwb-groundwater","india-wetlands-atlas","imd-grid-data"]),
 ("landslide_and_hazard.md","Landslide and hazard assessment",[19,20,5,2,7,9,24,11], ["landslide","hazard","elevation","dem","rainfall","geology","soil","sar"], ["gsi-bhukosh","gsi-ngdr","coolr","global-landslide-catalog","thinkhazard","international-charter","sentinel-asia","bhuvan-disaster"]),
 ("village_development_plan.md","Village development plan",[26,11,12,22,13,24,5,8,6], ["mission antyodaya","census","gram manchitra","bhuvan panchayat","road","water","school","settlement","boundary"], ["mission-antyodaya","census-population-finder","gram-manchitra","bhuvan-panchayat","pmgsy-geosadak","jal-jeevan-mission","udise-plus","svamitva","india-state-gis-karnataka"]),
 ("transport_and_traffic_study.md","Transport and traffic study",[14,15,16,27,13,11,24], ["traffic","transport","mobility","gtfs","road","movement","survey","count"], ["irc-traffic-census","irc-traffic-surveys","ihmcl-traffic-survey","osm","gtfs-standard","mobility-database","transitland","telraam","here-traffic-analytics","tomtom-traffic-stats","streetlight"]),
 ("heat_island.md","Urban heat island",[3,7,13,18,11,6,22], ["land surface temperature","thermal","ecostress","heat","nighttime light","vegetation","population","building"], ["nasa-power","imd-grid-data","cpcb-caaqms","safar-air-quality","google-environmental-insights"]),
 ("flood_risk.md","Flood risk and exposure",[19,20,8,5,7,11,13,24], ["flood","surface water","rainfall","elevation","dem","river","population","building"], ["india-flood-forecasting","global-flood-database","glofas","jrc-global-surface-water","india-wris","imd-rainfall-quarter-degree","hydrosheds","international-charter","copernicus-ems","ndem"]),
 ("land_suitability.md","Land suitability",[9,5,7,8,6,10,22,24], ["soil","agriculture","crop","terrain","slope","rainfall","land cover","water","energy"], ["cartodem","imd-grid-data","india-wris","bhoonidhi","vedas"]),
 ("slum_and_housing.md","Slum and housing assessment",[12,11,13,26,6,14,24], ["housing","slum","deprivation","population","building","settlement","census","health","school"], ["census-library","census-population-finder","pmay-urban","mission-antyodaya","google-open-buildings","microsoft-buildings","overture-buildings","udise-plus"]),
 ("ecological_sensitivity.md","Ecological sensitivity",[10,6,8,7,19,24,16], ["biodiversity","protected area","forest","vegetation","wetland","species","land cover","fire"], ["inaturalist","ebird","india-wetlands-atlas","vedas","firms-active-fire","osm"]),
 ("infrastructure_gap_analysis.md","Infrastructure gap analysis",[22,13,11,12,14,26,24,5,8], ["infrastructure","utility","road","school","health","water","building","population","facility"], ["pmgsy-geosadak","jal-jeevan-mission","udise-plus","pmay-urban","gram-manchitra","mission-antyodaya","census-population-finder"]),
 ("economic_base_analysis.md","Economic base analysis",[21,11,14,18,22,25], ["economic","employment","industry","gdp","night light","mobility","population","market"], ["world-bank-open-data","data-gov-india","google-environmental-insights","google-places-insights"]),
 ("disaster_response_mapping.md","Disaster response mapping",[19,20,4,8,5,11,13,24,26], ["disaster","emergency","rapid mapping","fire","flood","charter","satellite","population","building"], ["international-charter","copernicus-ems","unosat","sentinel-asia","nasa-disasters-portal","vantor-open-data","noaa-ngs-emergency-imagery","bhuvan-disaster","ndem","sachet-ndma","firms-active-fire"]),
]

def md(s):
    s = str(s or "")
    return s.replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()

def read_records():
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write_catalogs(records):
    bycat = defaultdict(list)
    for rec in records:
        try: n = int(rec["category"][:2])
        except Exception: continue
        bycat[n].append(rec)
    for n, filename, title, when, gems in CATS:
        rows = sorted(bycat[n], key=lambda x: (x["sub_category"].casefold(),x["name"].casefold(),x["id"]))
        lines = [f"# {n:02d}. {title}", "", f"**When to use this category.** {when}", "", f"Records: **{len(rows)}**. All dates below are verification dates, not guarantees of current availability.", "", "## Hidden gems and conditional routes", ""]
        selected = [r for k in gems for r in records if r["id"] == k]
        if not selected:
            selected = rows[:3]
        if selected:
            for r in selected:
                lines.append(f"- [{md(r['name'])}]({r['access_url']}) — {md(r['access_method'])} **{r['confidence']}**, checked {r['last_verified_date']}.")
        else:
            lines.append("- No records catalogued in this category yet; see [GAPS_AND_TODO.md](../GAPS_AND_TODO.md).")
        lines += ["", "## Catalog by sub-category", ""]
        groups = defaultdict(list)
        for r in rows: groups[r["sub_category"] or "Unclassified"].append(r)
        for sub in sorted(groups, key=str.casefold):
            lines += [f"### {md(sub)}", "", "| Dataset | Resolution | Temporal coverage | Spatial coverage | Type / format | Access and cost | India relevance | Confidence / verified |", "|---|---|---|---|---|---|---|---|"]
            for r in groups[sub]:
                link = f"[{md(r['name'])}]({r['access_url']})"
                lines.append("| " + " | ".join([
                    f"{link} · `{md(r['id'])}`", md(r["spatial_resolution"]), md(r["temporal_resolution_and_coverage"]),
                    md(r["spatial_coverage"]), md(r["data_type"]) + "; " + md(r["format"]),
                    md(r["access_method"]) + "; " + md(r["licence_and_cost"]), md(r["india_relevance"]),
                    md(r["confidence"]) + "; " + md(r["last_verified_date"]),
                ]) + " |")
            lines.append("")
        lines += ["## Record detail and caveats", "", "The full required schema is in [`../data/master_catalog.csv`](../data/master_catalog.csv) and [`../data/master_catalog.json`](../data/master_catalog.json). Confirm product-level metadata and terms before acquisition or publication.", ""]
        (BASE / "catalog" / filename).write_text("\n".join(lines), encoding="utf-8")

def score_task(r, cats, keywords, preferred):
    score = 100 if r["id"] in preferred else 0
    if int(r["category"][:2]) in cats: score += 15
    text = " ".join((r["name"],r["description"],r["sub_category"],r["typical_planning_uses"])).casefold()
    score += min(50, sum(12 for k in keywords if k.casefold() in text))
    if r["confidence"] == "Verified": score += 4
    return score

def write_tasks(records):
    for filename, title, cats, keywords, preferred in TASKS:
        ranked = sorted(records,key=lambda r:(-score_task(r,cats,keywords,preferred),r["name"].casefold(),r["id"]))
        chosen = [r for r in ranked if score_task(r,cats,keywords,preferred)>0][:30]
        lines = [f"# {title}", "", "This is a starting stack, not a substitute for a local data audit. Match spatial scale and reference dates; record the source version, processing choices and licence in your project metadata.", "", "## Suggested data stack", "", "| Dataset | Planning role | Scale / coverage | Access and caveat | Confidence |", "|---|---|---|---|---|"]
        for r in chosen:
            lines.append(f"| [{md(r['name'])}]({r['access_url']}) (`{md(r['id'])}`) | {md(r['typical_planning_uses'])} | {md(r['spatial_resolution'])}; {md(r['spatial_coverage'])} | {md(r['access_method'])}; {md(r['known_limitations_accuracy_caveats'])} | {md(r['confidence'])} · {md(r['last_verified_date'])} |")
        lines += ["", "## Practical sequence", "", "1. Define the study boundary, planning question, reference date and minimum useful scale.", "2. Start with official administrative boundaries and the closest available India-specific records; add global layers as context.", "3. Validate a sample against current imagery, field observations or an authoritative local source before using modelled/crowdsourced layers for decisions.", "4. Record access permission, licence, transformations, uncertainty and data vintage; keep sensitive or personal information out of public outputs.", "", "## Coverage notes", "", "The cross-index is generated from the master catalog. It prioritizes explicit matches and category relevance; it may omit a useful record when the provider's title or description uses different terminology. Search the full catalog and category file before finalizing a study design.", ""]
        (BASE / "by_planning_task" / filename).write_text("\n".join(lines),encoding="utf-8")

def write_index(records):
    counts = Counter(int(r["category"][:2]) for r in records)
    confidence = Counter(r["confidence"] for r in records)
    lines = ["# Master index", "", f"Snapshot and verification date: **{DATE}**", "", f"Distinct catalog records: **{len(records)}** · Verified: **{confidence['Verified']}** · Partly verified: **{confidence['Partly verified']}** · Unverified: **{confidence['Unverified']}**", "", "The counts below are records, not a claim that each product remains live or is fully open. Confidence definitions and counting rules are in [SCOPE.md](SCOPE.md).", "", "## Catalog files", "", "| # | Category | Records | File |", "|---:|---|---:|---|"]
    for n, filename, title, _, _ in CATS:
        lines.append(f"| {n:02d} | {title} | {counts[n]} | [catalog/{filename}](catalog/{filename}) |")
    lines += ["", "## Planning-task cross-indexes", "", "| Planning task | File |", "|---|---|"]
    for filename,title,*_ in TASKS: lines.append(f"| {title} | [by_planning_task/{filename}](by_planning_task/{filename}) |")
    lines += ["", "## Data and scripts", "", "- [Master catalog CSV](data/master_catalog.csv) — all schema fields, one record per row.", "- [Master catalog JSON](data/master_catalog.json) — structured mirror.", "- [Curated source layer](data/curated_sources.json) — manually curated complementary records.", "- [Scope and taxonomy](SCOPE.md)", "- [Gaps and TODO](GAPS_AND_TODO.md)", "- [Progress log](PROGRESS.md)", "- [Link validator](scripts/validate_links.py)", "- [Index builder](scripts/build_index.py)", "- [Earth Engine catalog harvester](scripts/harvest_earth_engine.py)", "- [Curated-source builder](scripts/curate_sources.py)", "", "## Hidden gems: top 30 planning leads", "", "These are special-access, underused, or non-obvious sources among the records. Access descriptions are summarized; follow the source link for current terms.", ""]
    gem_ids = ["svamitva","planet-nicfi","international-charter","copernicus-ems","unosat","sentinel-asia","nasa-disasters-portal","noaa-ngs-emergency-imagery","bhuvan-disaster","iceye-open-data","umbra-open-data","capella-open-data","vedas","bhoonidhi","ndem","mission-antyodaya","gram-manchitra","india-wetlands-atlas","imd-rainfall-quarter-degree","cpcb-namp","sachet-ndma","irc-traffic-census","ihmcl-traffic-survey","telraam","openaq","coolr","global-flood-database","worldpop","google-alphaearth","opentopography"]
    byid = {r["id"]:r for r in records}
    for i,k in enumerate(gem_ids,1):
        r = byid.get(k)
        if r: lines.append(f"{i}. [{md(r['name'])}]({r['access_url']}) — {md(r['access_conditions'])}")
    (BASE / "00_MASTER_INDEX.md").write_text("\n".join(lines)+"\n",encoding="utf-8")

def main():
    records = read_records()
    if not records: raise SystemExit("Master CSV is empty")
    ids = [r.get("id","") for r in records]
    dup = [k for k,v in Counter(ids).items() if not k or v>1]
    if dup: raise SystemExit(f"Duplicate or blank IDs: {dup[:12]}")
    missing = [(r.get("id"),f) for r in records for f in FIELDS[:-1] if not r.get(f)]
    if missing: raise SystemExit(f"Missing required values: {missing[:12]}")
    # Rewrite CSV in stable schema order, retaining only documented auxiliary fields.
    with CSV_PATH.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS,extrasaction="ignore")
        w.writeheader(); w.writerows(records)
    JSON_PATH.write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    write_catalogs(records)
    write_tasks(records)
    write_index(records)
    print(f"Indexed {len(records)} distinct records across {len(CATS)} categories and {len(TASKS)} planning tasks.")
    print("Category counts: " + ", ".join(f"{n:02d}={sum(1 for r in records if int(r['category'][:2])==n)}" for n,*_ in CATS))
    print("Confidence counts: " + json.dumps(dict(Counter(r['confidence'] for r in records)),ensure_ascii=False))

if __name__ == "__main__": main()
