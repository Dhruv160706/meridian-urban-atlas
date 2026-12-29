#!/usr/bin/env python3
"""Snapshot the official Google Earth Engine STAC catalog into the master JSON.

Uses only Python's standard library. The resulting records are leads for planning
research; source-specific licences and access constraints remain explicit.
"""
from __future__ import annotations

import concurrent.futures
import csv
import datetime as dt
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = "https://storage.googleapis.com/earthengine-stac/catalog/catalog.json"
BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "data" / "master_catalog.json"
CURATED = BASE / "data" / "curated_sources.json"
CSV_OUT = BASE / "data" / "master_catalog.csv"
TODAY = dt.date.today().isoformat()
FIELDS = ["id","name","provider_custodian","category","sub_category","description","spatial_resolution","temporal_resolution_and_coverage","spatial_coverage","data_type","format","access_method","access_url","gee_catalog_id","licence_and_cost","access_conditions","typical_planning_uses","known_limitations_accuracy_caveats","india_relevance","last_verified_date","confidence","source_metadata_url"]

CATS = {
    1: ("01_remote_sensing_optical", "Optical satellite imagery"),
    2: ("02_remote_sensing_radar_sar", "Radar / SAR"),
    3: ("03_remote_sensing_thermal_hyperspectral_lidar", "Thermal, hyperspectral or LiDAR"),
    4: ("04_very_high_resolution_and_cm_scale_imagery", "Very-high-resolution imagery"),
    5: ("05_elevation_terrain_bathymetry", "Elevation, terrain or bathymetry"),
    6: ("06_land_use_land_cover_and_change", "Land use, land cover or change"),
    7: ("07_climate_weather_atmosphere", "Climate, weather or atmosphere"),
    8: ("08_hydrology_water_quality_groundwater", "Hydrology, water quality or groundwater"),
    9: ("09_soil_geology_agriculture", "Soil, geology or agriculture"),
    10: ("10_vegetation_forest_biodiversity_protected_areas", "Vegetation, forest or biodiversity"),
    11: ("11_population_demography_census_socioeconomic", "Population or socioeconomic"),
    12: ("12_housing_poverty_deprivation_health_education", "Housing, health or education"),
    13: ("13_built_environment_buildings_footprints_settlements", "Built environment or settlements"),
    14: ("14_transport_mobility_traffic_gps_trajectory", "Transport or mobility"),
    15: ("15_commercial_and_proprietary_mobility_data", "Commercial mobility"),
    16: ("16_crowdsourced_and_vgi", "Crowdsourced / volunteered data"),
    17: ("17_street_level_and_ground_imagery", "Street-level / ground imagery"),
    18: ("18_night_lights_emissions_air_quality_pollution", "Night lights, emissions or pollution"),
    19: ("19_disaster_hazard_risk_emergency_response", "Disaster or hazard"),
    20: ("20_climate_risk_flood_cyclone_heat_landslide_earthquake_drought", "Climate risk"),
    21: ("21_economic_activity_industry_employment_markets", "Economic activity or employment"),
    22: ("22_infrastructure_utilities_energy_telecom", "Infrastructure or utilities"),
    23: ("23_cadastral_land_records_property_tax_zoning", "Cadastre, land records or zoning"),
    24: ("24_administrative_boundaries_gazetteers_geocoding", "Administrative boundaries / gazetteers"),
    25: ("25_government_open_data_portals_by_country", "Government data portal"),
    26: ("26_india_specific_portals_and_schemes", "India-specific portal or scheme"),
    27: ("27_survey_and_field_data_methods_and_tools", "Survey / field method"),
    28: ("28_sdg_indicators_global_indices_and_reports", "SDG indicator or global index"),
    29: ("29_historical_archives_and_time_series", "Historical archive / time series"),
    30: ("30_apis_apps_and_access_tools", "API, app or access tool"),
    31: ("31_ai_ready_datasets_and_pretrained_models", "AI-ready dataset / model"),
}


def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "spatial-data-repository/1.0"})
    with urllib.request.urlopen(req, timeout=45) as response:
        return json.load(response)


def crawl() -> list[dict]:
    queue = [ROOT]
    seen: set[str] = set()
    collections: dict[str, dict] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=24) as pool:
        while queue:
            urls = [u for u in queue if u not in seen]
            queue = []
            seen.update(urls)
            futures = {pool.submit(get_json, u): u for u in urls}
            for future in concurrent.futures.as_completed(futures):
                url = futures[future]
                try:
                    doc = future.result()
                except Exception as exc:
                    print(f"Could not retrieve {url}: {exc}", file=sys.stderr)
                    continue
                if doc.get("type") == "Collection":
                    collections[doc.get("id", url)] = doc
                else:
                    queue.extend(
                        link["href"] for link in doc.get("links", [])
                        if link.get("rel") in ("child", "item")
                        and link.get("href", "").startswith("https://storage.googleapis.com/earthengine-stac/")
                    )
    return list(collections.values())


def compact(value: str, limit: int = 480) -> str:
    value = (value or "").replace("\ufffd", " ")
    value = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", value or "")
    value = re.sub(r"\s+", " ", value).strip()
    if len(value) > limit:
        value = value[:limit].rsplit(" ", 1)[0] + "…"
    return value or "Description not stated in catalog metadata."


def category(doc: dict) -> int:
    text = " ".join([
        str(doc.get("id", "")), str(doc.get("title", "")),
        str(doc.get("description", "")), " ".join(doc.get("keywords", [])),
        " ".join(doc.get("gee:categories", [])),
    ]).lower()
    def has(*terms: str) -> bool:
        return any(term in text for term in terms)

    if has("foundation model", "embedding", "spacenet", "xview", "bigearthnet", "sen12ms", "open cities ai", "radiant mlhub", "benchmark", "pretrained", "machine learning model"):
        return 31
    if has("orthophoto", "orthophotos", "aerial photo", "aerial imagery"):
        return 4
    if has("fishing hours", "vessel hours", "ship track", "ship tracks", "drifter"):
        return 14
    if has("ocean colour", "ocean color", "ocean reflectance", "ocean current", "ocean currents"):
        return 8
    if has("snow cover", "snowpack", "cryosphere"):
        return 7
    if has("leaf area index", "net primary production", "plant productivity", "fpar"):
        return 10
    if has("cadastr", "parcel boundary", "land record", "property tax", "zoning", "land tenure"):
        return 23
    if has("population", "census", "demograph", "household", "socioeconomic", "poverty", "worldpop", "hrsl", "landscan", "gpw", "ghs-pop"):
        return 11
    if has("health", "hospital", "disease", "mortality", "education", "school", "housing", "deprivation", "slum", "dwelling"):
        return 12
    if has("street view", "streetview", "ground-level image", "street-level image", "mapillary", "kartaview"):
        return 17
    if has("openstreetmap", "volunteered geographic", "crowdsourc", "mapillary", "wikimapia", "overture", "foursquare"):
        return 16
    if has("traffic", "mobility", "transport", "road network", "road density", "transit", "trajectory", "gps track", "ship track", "ais data"):
        return 14
    if has("nighttime light", "night-time light", "night light", "emission", "air quality", "particulate matter", "pm2.5", "aerosol", "pollution", "methane", "carbon dioxide"):
        return 18
    if has("boundary", "boundaries", "gazetteer", "administrative unit", "geocod", "gaul", "gadm", "geoboundaries"):
        return 24
    if has("power plant", "power station", "electricity", "energy", "telecom", "cell tower", "infrastructure", "utility", "substation"):
        return 22
    if has("employment", "industry", "economic", "market", "gross domestic", "gdp", "business activity"):
        return 21
    if has("sdg indicator", "sustainable development goal", "human development index", "global index"):
        return 28
    if has("flood", "landslide", "cyclone", "earthquake", "drought", "hazard", "disaster", "fire", "burned area", "wildfire", "emergency response"):
        if has("climate change", "future climate", "projection", "heatwave", "extreme heat", "climate risk"):
            return 20
        return 19
    if has("temperature", "thermal", "hyperspectral", "lidar", "land surface temperature", "sea surface temperature", "ecostress", "prisma", "enmap"):
        return 3
    if has("dem ", "digital elevation", "elevation", "bathymetr", "terrain", "srtm", "gedi", "icesat", "altimetry", "geoid"):
        return 5
    if has("urban", "built-up", "built up", "building footprint", "building height", "settlement", "impervious surface", "urbanization", "urbanisation"):
        return 13
    if has("land cover", "land-cover", "landcover", "land use", "land-use", "worldcover", "world cover", "change detection", "deforestation", "surface water extent"):
        return 6
    if has("water", "hydrology", "river", "lake", "groundwater", "aquifer", "water quality", "precipitation runoff", "hydrograph"):
        return 8
    if has("soil", "geology", "geological", "crop", "cropland", "agricultur", "irrigation", "yield", "harvest"):
        return 9
    if has("forest", "vegetation", "biodiversity", "species", "protected area", "habitat", "ecosystem", "tree cover", "biomass", "mangrove", "coral reef"):
        return 10
    if has("climate", "weather", "meteorolog", "reanalysis", "forecast", "atmospher", "precipitation", "rainfall", "wind speed", "humidity"):
        return 7
    if has("sar", "synthetic aperture radar", "radar", "palsar", "sentinel-1", "sentinel 1", "risat", "nisar", "sentinel-1"):
        return 2
    if has("landsat", "sentinel-2", "sentinel 2", "sentinel-3", "sentinel 3", "sentinel-5", "modis", "viirs", "optical", "multispectral", "satellite imagery", "satellite image"):
        return 1
    if has("historical", "archive", "time series", "chronology", "historical map", "old maps"):
        return 29
    return 1


def human_time(doc: dict) -> str:
    temporal = doc.get("extent", {}).get("temporal", {}).get("interval", [[None, None]])[0]
    start, end = temporal if len(temporal) == 2 else (None, None)
    start = (start or "Unknown")[:10]
    end = (end or "ongoing / end not stated")[:10] if end else "ongoing / end not stated"
    interval = doc.get("gee:interval") or {}
    revisit = ""
    if interval.get("type") == "revisit_interval":
        revisit = f"; revisit {interval.get('interval')} {interval.get('unit', 'units')}"
    elif interval.get("interval"):
        revisit = f"; interval {interval.get('interval')} {interval.get('unit', 'units')}"
    return f"Catalog coverage {start} to {end}{revisit}; see provider page for updates."


def resolution(doc: dict) -> str:
    bands = doc.get("summaries", {}).get("eo:bands", [])
    gsds = sorted({b.get("gsd") for b in bands if isinstance(b.get("gsd"), (int, float))})
    if gsds:
        vals = ", ".join(f"{int(g)} m" if float(g).is_integer() else f"{g} m" for g in gsds)
        return f"Band ground-sampling distances stated in catalog: {vals}."
    return "Not stated in the official catalog metadata."


def bounds(doc: dict) -> str:
    bboxes = doc.get("extent", {}).get("spatial", {}).get("bbox", [])
    if not bboxes:
        return "Not stated in catalog metadata."
    return "Catalog WGS84 bounding box(es): " + "; ".join(", ".join(str(x) for x in b) for b in bboxes) + ". Bounding boxes may overstate valid data coverage."


def uses(cat: int) -> str:
    values = {
        1: "Baseline mapping; land-cover change; vegetation/water/built-up indices; visual interpretation.",
        2: "Flood extent; deformation and landslide screening; crop/forest structure; all-weather change detection.",
        3: "Surface temperature and heat screening; mineral/vegetation spectral studies; canopy/biomass analysis where relevant.",
        5: "Slope and terrain derivatives; drainage screening; watershed delineation; relief context.",
        6: "Land-cover baselines; urban expansion; habitat conversion; change screening.",
        7: "Climate baselines; drought/heat/rainfall analysis; climate covariates for regional plans.",
        8: "Watershed and water-body analysis; flood/drought context; water availability and quality screening.",
        9: "Crop and irrigation planning; soil suitability; agricultural drought; agro-ecological assessment.",
        10: "Forest monitoring; ecological sensitivity; habitat/connectivity screening; protected-area context.",
        11: "Population exposure; service catchments; settlement prioritization; demographic denominators.",
        12: "Facility access and coverage; vulnerability screening; housing/health/education planning.",
        13: "Built-up growth; building exposure; density and settlement morphology; infrastructure gap screening.",
        14: "Road/transit accessibility; network context; travel-demand or corridor screening.",
        18: "Pollution/emissions screening; night-light economic proxies; fire and air-quality context.",
        19: "Hazard exposure; emergency planning; event footprints; post-disaster assessment.",
        20: "Climate hazard screening; future exposure; adaptation prioritization; compound-risk context.",
        21: "Economic geography; employment and market access; regional investment context.",
        22: "Infrastructure inventory; energy access; facility siting; network gap screening.",
        24: "Administrative joins; area summaries; geocoding context; boundary harmonization.",
        28: "Indicator reporting; SDG localization; benchmarking and monitoring.",
        31: "Model pretraining/fine-tuning; benchmark evaluation; feature extraction and transfer learning.",
    }
    return values.get(cat, "Exploratory mapping and planning analysis; confirm local suitability and scale before use.")


def to_record(doc: dict) -> dict:
    ident = doc.get("id", "unknown")
    cat = category(doc)
    cat_id, cat_name = CATS[cat]
    slug = re.sub(r"[^a-z0-9]+", "-", ident.lower()).strip("-")
    page_id = ident.replace("/", "_")
    page = f"https://developers.google.com/earth-engine/datasets/catalog/{page_id}"
    providers = doc.get("providers", [])
    producers = [p.get("name") for p in providers if "producer" in p.get("roles", []) or "licensor" in p.get("roles", [])]
    custodian = "; ".join(dict.fromkeys(x for x in producers if x)) or "Original provider not stated; Google Earth Engine hosts the collection."
    desc = compact(doc.get("description", ""))
    terms = compact(doc.get("gee:terms_of_use", ""), 360)
    license_link = next((x.get("href") for x in doc.get("links", []) if x.get("rel") == "license"), page + "#terms-of-use")
    license_text = f"Catalog SPDX field: {doc.get('license', 'not stated')}; asset-specific terms: {terms} See [terms]({license_link}). Dataset access does not itself grant unrestricted redistribution."
    cat_text = ", ".join(doc.get("gee:categories", [])) or "Earth science data"
    bbox = doc.get("extent", {}).get("spatial", {}).get("bbox", [])
    india_hit = False
    for b in bbox:
        if len(b) == 4 and b[0] <= 68.0 and b[2] >= 97.5 and b[1] <= 6.0 and b[3] >= 37.5:
            india_hit = True
    india_relevance = ("High — catalog bounds cover India; verify pixel-level coverage." if india_hit
                       else "Medium — India overlaps catalog bounds; coverage may be partial." if any(
                           len(b) == 4 and b[0] < 97.5 and b[2] > 68 and b[1] < 37.5 and b[3] > 6 for b in bbox
                       ) else "Low — catalog bounds do not cover India.")
    kind = doc.get("gee:type", "")
    data_type = "Raster" if kind in ("image", "image_collection") else "Vector" if kind in ("table", "feature_collection") else "Cataloged Earth Engine dataset; type not stated."
    if "image_collection" in kind:
        data_type = "Raster image collection"
    elif "feature_collection" in kind or kind == "table":
        data_type = "Vector feature collection / table"
    caveats = "Earth Engine copy may have provider-specific omissions, processing choices, masks, and delayed updates; inspect the collection page and source documentation. Catalog footprint is a bounding box, not a data-validity mask."
    caveat_sentences = re.findall(r"(?:WARNING|NOTE|Caution|Important|limitations?)[^.!?]*(?:[.!?]|$)", doc.get("description", ""), flags=re.I)
    if caveat_sentences:
        caveats = compact(" ".join(caveat_sentences), 500) + " " + caveats
    status = doc.get("gee:status", "not stated")
    conditions = ("Requires a Google account and a Cloud project with the Earth Engine API enabled and registered for noncommercial or commercial use. Noncommercial projects require eligibility verification and have tiered quotas; commercial use requires a paid plan. Dataset-specific terms may add restrictions. See https://developers.google.com/earth-engine/guides/access and https://developers.google.com/earth-engine/guides/noncommercial_tiers. Catalog status: " + status + ".")
    return {
        "id": "gee-" + slug,
        "name": doc.get("title") or ident,
        "provider_custodian": custodian,
        "category": f"{cat:02d} {cat_name}",
        "sub_category": cat_text,
        "description": desc,
        "spatial_resolution": resolution(doc),
        "temporal_resolution_and_coverage": human_time(doc),
        "spatial_coverage": bounds(doc),
        "data_type": data_type,
        "format": "Cloud-hosted Google Earth Engine asset; export formats depend on product and workflow.",
        "access_method": "Google Earth Engine catalog / API; use the asset ID in the Code Editor or client libraries.",
        "access_url": page,
        "gee_catalog_id": ident,
        "licence_and_cost": license_text + " Earth Engine noncommercial compute is quota-limited; commercial platform use is paid.",
        "access_conditions": conditions,
        "typical_planning_uses": uses(cat),
        "known_limitations_accuracy_caveats": caveats,
        "india_relevance": india_relevance,
        "last_verified_date": TODAY,
        "confidence": "Partly verified" if terms else "Partly verified",
        "source_metadata_url": next((x.get("href", "") for x in doc.get("links", []) if x.get("rel") == "self"), ""),
    }


def main() -> None:
    print("Crawling official Google Earth Engine STAC catalog…", file=sys.stderr)
    docs = crawl()
    records = [to_record(doc) for doc in docs]
    if CURATED.exists():
        supplemental = json.loads(CURATED.read_text(encoding="utf-8"))
        records.extend(supplemental)
    records.sort(key=lambda row: (row["category"], row["name"].casefold(), row["id"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with CSV_OUT.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)
    print(f"Wrote {len(records)} distinct collection records to {OUT}")


if __name__ == "__main__":
    main()
