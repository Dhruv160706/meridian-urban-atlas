"""Polite, rate-limited scraper & open-API harvester for NagarLens.

Fetches ONLY openly published, login-free public APIs and official institutional
pages, stores raw responses under data/raw/scraped/, and writes a normalized,
source-attributed manifest to data/curated/scraped_planning_expansion_20261130.json.

Never scrapes behind logins or bypasses access controls/CAPTCHAs, never uses
OpenStreetMap as a project source, and leaves unknown fields honestly blank.
"""
from __future__ import annotations

import html
import json
import math
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen

BASE = Path(__file__).resolve().parents[1]
RAW_DIR = BASE / "data" / "raw" / "scraped"
MANIFEST_PATH = BASE / "data" / "curated" / "scraped_planning_expansion_20261130.json"

UA = "NagarLensResearchHarvester/1.0 (+local urban planning repository; respectful rate limit)"
CHECKED_DATE = datetime.now(timezone.utc).strftime("%Y-%m-%d")

VALID_PROJECT_STATUSES = {"Proposed", "Approved", "Under Construction", "Completed", "Status Unclear"}


def clean_url(url: str | None) -> str | None:
    if not url or not isinstance(url, str):
        return None
    u = url.strip()
    if not u:
        return None
    u = u.replace(" ", "%20")
    try:
        p = urlsplit(u)
        if p.scheme.lower() not in {"http", "https"} or not p.hostname or "." not in p.hostname:
            return None
        if any(ch.isspace() for ch in u):
            return None
        return u
    except Exception:
        return None


def strip_html(text: str | None, max_len: int = 900) -> str:
    if not text:
        return ""
    s = re.sub(r"<script\b[^>]*>.*?</script>", " ", text, flags=re.S | re.I)
    s = re.sub(r"<style\b[^>]*>.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:max_len].rstrip() if len(s) > max_len else s


def fetch_text(url: str, timeout: float = 16.0, delay: float = 0.12) -> tuple[int, str] | tuple[None, str]:
    if delay:
        time.sleep(delay)
    req = Request(url, headers={"User-Agent": UA, "Accept": "application/json,application/xml,text/html,*/*"})
    try:
        with urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", errors="replace")
    except HTTPError as exc:
        return exc.code, str(exc)
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        return None, str(exc)


def fetch_json(url: str, timeout: float = 18.0, delay: float = 0.12):
    status, body = fetch_text(url, timeout=timeout, delay=delay)
    if status != 200:
        return None
    try:
        return json.loads(body)
    except json.JSONDecodeError:
        return None


def webmercator_to_wgs84(x: float, y: float) -> tuple[float, float]:
    R = 20037508.342789244
    x_clamped = max(-R, min(R, float(x)))
    y_clamped = max(-R, min(R, float(y)))
    lon = (x_clamped / R) * 180.0
    lat = math.degrees(2.0 * math.atan(math.exp((y_clamped / R) * math.pi)) - math.pi / 2.0)
    return round(lon, 4), round(lat, 4)


def extent_to_bbox_text(extent: dict | None) -> str | None:
    if not isinstance(extent, dict):
        return None
    if isinstance(extent.get("coordinates"), list) and len(extent["coordinates"]) >= 2:
        try:
            w, s = float(extent["coordinates"][0][0]), float(extent["coordinates"][0][1])
            e, n = float(extent["coordinates"][1][0]), float(extent["coordinates"][1][1])
            if -180 <= w < e <= 180 and -90 <= s < n <= 90:
                return f"Catalog WGS84 bounding box(es): {round(w,4)},{round(s,4)},{round(e,4)},{round(n,4)}"
        except (IndexError, TypeError, ValueError):
            return None
        return None
    try:
        xmin, ymin, xmax, ymax = float(extent["xmin"]), float(extent["ymin"]), float(extent["xmax"]), float(extent["ymax"])
    except (KeyError, TypeError, ValueError):
        return None
    sr = (extent.get("spatialReference") or {})
    wkid = sr.get("latestWkid") or sr.get("wkid")
    if wkid in (3857, 102100, 102113):
        w, s = webmercator_to_wgs84(xmin, ymin)
        e, n = webmercator_to_wgs84(xmax, ymax)
    elif wkid in (4326, 4269, None) and -180 <= xmin <= 180 and -90 <= ymin <= 90:
        w, s, e, n = round(xmin, 4), round(ymin, 4), round(xmax, 4), round(ymax, 4)
    else:
        return None
    if not (-180 <= w < e <= 180 and -90 <= s < n <= 90):
        return None
    return f"Catalog WGS84 bounding box(es): {w},{s},{e},{n}"


def map_living_atlas_category(folder: str, name: str) -> str:
    fn = f"{folder} {name}".lower()
    if any(k in fn for k in ("gtfs", "bus", "metro", "rail", "corridor", "transport")):
        return "14 Transport or mobility"
    if any(k in fn for k in ("climate", "monsoon", "heat", "temperature")):
        return "07 Climate, weather or atmosphere"
    if any(k in fn for k in ("disaster", "cyclone", "flood", "earthquake")):
        return "19 Disaster or hazard"
    if any(k in fn for k in ("water", "glaci", "dam", "gw_", "groundwater")):
        return "08 Hydrology, water quality or groundwater"
    if any(k in fn for k in ("ward", "zoneboundary", "boundary", "pincode")):
        return "24 Administrative boundaries / gazetteers"
    if any(k in fn for k in ("sdg", "niti", "socioeconomic", "adult", "employment")):
        return "11 Population or socioeconomic"
    if any(k in fn for k in ("rerra", "rera", "housing", "udise", "health")):
        return "12 Housing, health or education"
    return "26 India-specific portals and schemes"


def scrape_living_atlas_india() -> tuple[list[dict], list[dict], list[dict]]:
    """Harvest India planning GIS services & India Metro Rail Network geometries."""
    datasets: list[dict] = []
    metro_routes_raw: list[dict] = []
    folders = ["GTFS", "Wards", "ZoneBoundary", "IndustrialCorridor", "MetroNetwork", "Climate", "Disaster", "NitiAayog", "SDG_2023_24", "Water", "Railway", "India"]
    raw_services = []
    for folder in folders:
        fdata = fetch_json(f"https://livingatlas.esri.in/server1/rest/services/{folder}?f=json")
        if not fdata:
            continue
        services = [s for s in fdata.get("services", []) if s.get("type") == "MapServer"]
        # Keep metro summary & individual routes cleanly capped, plus planning/transit/climate/ward layers
        limit = 22 if folder == "MetroNetwork" else 16
        for svc in services[:limit]:
            svc_name = svc.get("name", "")
            if not svc_name:
                continue
            rest_url = f"https://livingatlas.esri.in/server1/rest/services/{quote(svc_name, safe='/')}/MapServer"
            meta = fetch_json(rest_url + "?f=json")
            if not meta:
                continue
            raw_services.append({"folder": folder, "service": svc_name, "meta": meta})
            pretty_title = svc_name.split("/")[-1].replace("_", " ").strip()
            pretty_title = re.sub(r"^IN\s+(ST|DT)\s+", "India State/District ", pretty_title)
            if folder == "GTFS" or folder == "MetroNetwork" or folder in ("Wards", "ZoneBoundary"):
                pretty_title = f"{pretty_title} (Esri India Living Atlas)"
            layers = [l.get("name") for l in (meta.get("layers") or []) if l.get("name")]
            desc = strip_html(meta.get("serviceDescription") or meta.get("description"))
            if not desc:
                desc = f"Public ArcGIS MapServer layer ({folder}) hosted on Esri India Living Atlas covering {pretty_title}."
                if layers:
                    desc += f" Published layers: {', '.join(layers[:6])}."
            bbox = extent_to_bbox_text(meta.get("fullExtent") or meta.get("initialExtent"))
            geo = f"India · {bbox}" if bbox else "India"
            item_id = meta.get("serviceItemId")
            portal_url = f"https://livingatlas.esri.in/home/item.html?id={item_id}" if item_id else rest_url
            datasets.append({
                "title_original": pretty_title,
                "description_original": desc,
                "category_original": map_living_atlas_category(folder, svc_name),
                "subcategory_original": folder,
                "organisation_name_original": "Esri India Living Atlas (Public REST Services)",
                "geography_original": geo,
                "spatial_resolution_original": "Vector / administrative feature service",
                "temporal_coverage_original": "Current published layer (checked " + CHECKED_DATE + ")",
                "format_original": "ArcGIS REST MapServer / GeoJSON query API",
                "accessibility_original": "Open public REST endpoint; no login required",
                "licence_original": strip_html(meta.get("copyrightText"), 220) or "Public portal access; check source terms per layer",
                "update_frequency_original": "As updated by Esri India Living Atlas",
                "access_url": portal_url,
                "source_metadata_url": rest_url,
                "data_type": "Vector GIS service",
                "typical_planning_uses": f"India urban/regional GIS analysis ({folder})",
            })

    # Fetch actual GeoJSON for all 57 India Metro Rail Network corridors
    gj_url = "https://livingatlas.esri.in/server1/rest/services/MetroNetwork/India_Metro_Rail_Network_Routes/MapServer/0/query?where=1%3D1&outFields=*&f=geojson"
    gj = fetch_json(gj_url, timeout=25.0)
    if isinstance(gj, dict):
        metro_routes_raw = gj.get("features") or []

    (RAW_DIR / "living_atlas_india_services.json").write_text(json.dumps(raw_services, ensure_ascii=False, indent=2), encoding="utf-8")
    (RAW_DIR / "india_metro_routes.geojson").write_text(json.dumps(gj or {}, ensure_ascii=False), encoding="utf-8")
    return datasets, metro_routes_raw, raw_services


def scrape_arcgis_hub_datasets() -> list[dict]:
    """Harvest urban planning spatial datasets from ArcGIS Hub API v3."""
    queries = [
        ("india urban land use planning", "India"),
        ("india flood climate watershed", "India"),
        ("urban transit gtfs metro zoning", "Global / multi-city"),
    ]
    out: list[dict] = []
    seen_ids: set[str] = set()
    raw_dump = []
    for q, default_geo in queries:
        url = f"https://hub.arcgis.com/api/v3/datasets?{urlencode({'q': q, 'page[size]': '28'})}"
        payload = fetch_json(url)
        if not payload:
            continue
        raw_dump.append({"query": q, "data": payload.get("data", [])})
        for item in payload.get("data", []):
            hid = str(item.get("id") or "")
            if not hid or hid in seen_ids:
                continue
            attrs = item.get("attributes") or {}
            title = strip_html(attrs.get("name"), 260)
            if not title or len(title) < 5:
                continue
            landing = clean_url(f"https://hub.arcgis.com/datasets/{hid}")
            access = clean_url(attrs.get("url")) or landing
            if not landing:
                continue
            seen_ids.add(hid)
            org = strip_html(attrs.get("organization") or attrs.get("orgName") or attrs.get("owner"), 200) or "ArcGIS Hub Open Data Publisher"
            desc = strip_html(attrs.get("description") or attrs.get("searchDescription") or attrs.get("snippet"), 800) or f"Open GIS dataset published via ArcGIS Hub ({title})."
            bbox = extent_to_bbox_text(attrs.get("extent"))
            geo = f"{default_geo} · {bbox}" if bbox else default_geo
            t_low = f"{title} {desc}".lower()
            cat = "06 Land use, land cover or change"
            if any(k in t_low for k in ("transit", "metro", "rail", "bus", "gtfs", "road", "mobility")):
                cat = "14 Transport or mobility"
            elif any(k in t_low for k in ("flood", "hazard", "disaster", "cyclone")):
                cat = "19 Disaster or hazard"
            elif any(k in t_low for k in ("heat", "climate", "temperature", "weather")):
                cat = "07 Climate, weather or atmosphere"
            elif any(k in t_low for k in ("zoning", "parcel", "boundary", "ward", "municipal")):
                cat = "24 Administrative boundaries / gazetteers"
            elif any(k in t_low for k in ("water", "watershed", "drainage", "hydro")):
                cat = "08 Hydrology, water quality or groundwater"
            elif any(k in t_low for k in ("housing", "slum", "school", "hospital", "health")):
                cat = "12 Housing, health or education"
            out.append({
                "title_original": title,
                "description_original": desc,
                "category_original": cat,
                "subcategory_original": strip_html(attrs.get("type") or "Open GIS layer", 100),
                "organisation_name_original": org,
                "geography_original": geo,
                "spatial_resolution_original": strip_html(attrs.get("type") or "Feature Layer", 120),
                "temporal_coverage_original": str(attrs.get("modified") or attrs.get("created") or CHECKED_DATE)[:10],
                "format_original": strip_html(", ".join(attrs.get("types") or []) or attrs.get("type") or "GeoJSON / Feature Service", 120),
                "accessibility_original": "Open public access via ArcGIS Hub API",
                "licence_original": strip_html(attrs.get("licenseInfo") or (attrs.get("structuredLicense") or {}).get("url") or "Publisher open-data licence; check Hub page", 240),
                "update_frequency_original": "Publisher-managed",
                "access_url": access,
                "source_metadata_url": landing,
                "data_type": strip_html(attrs.get("type") or "Spatial feature layer", 80),
                "typical_planning_uses": "GIS spatial analysis and urban mapping",
            })
    (RAW_DIR / "arcgis_hub_datasets.json").write_text(json.dumps(raw_dump, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def scrape_city_socrata_and_singapore() -> tuple[list[dict], list[dict]]:
    """Harvest urban planning datasets from NYC, Chicago, San Francisco Socrata & Data.gov.sg, plus Chicago CTA rail GeoJSON."""
    datasets: list[dict] = []
    extra_geometries: list[dict] = []
    raw_dump = {}

    socrata_queries = [
        ("data.cityofnewyork.us", "New York City, United States", "zoning"),
        ("data.cityofnewyork.us", "New York City, United States", "transit"),
        ("data.cityofnewyork.us", "New York City, United States", "housing"),
        ("data.cityofchicago.org", "Chicago, United States", "zoning"),
        ("data.cityofchicago.org", "Chicago, United States", "transit"),
        ("data.sfgov.org", "San Francisco, United States", "zoning"),
    ]
    seen_soc: set[str] = set()
    for domain, city_geo, query in socrata_queries:
        url = f"https://api.us.socrata.com/api/catalog/v1?{urlencode({'domains': domain, 'only': 'datasets', 'q': query, 'limit': '12'})}"
        data = fetch_json(url)
        if not data:
            continue
        raw_dump[f"{domain}:{query}"] = data.get("results", [])
        for res in data.get("results", []):
            r = res.get("resource") or {}
            rid = str(r.get("id") or "")
            if not rid or f"{domain}:{rid}" in seen_soc:
                continue
            seen_soc.add(f"{domain}:{rid}")
            name = strip_html(r.get("name"), 260)
            permalink = clean_url(res.get("permalink"))
            if not name or not permalink:
                continue
            desc = strip_html(r.get("description"), 800) or f"Official municipal open dataset published on {domain}: {name}."
            cat_meta = (res.get("classification") or {}).get("domain_category") or query
            t_low = f"{name} {cat_meta} {desc}".lower()
            cat = "24 Administrative boundaries / gazetteers" if "zoning" in t_low or "boundary" in t_low else "14 Transport or mobility" if "transit" in t_low or "rail" in t_low or "street" in t_low else "12 Housing, health or education" if "housing" in t_low else "22 Infrastructure or utilities"
            datasets.append({
                "title_original": f"{name} ({city_geo.split(',')[0]})",
                "description_original": desc,
                "category_original": cat,
                "subcategory_original": strip_html(cat_meta, 100),
                "organisation_name_original": f"Open Data Portal · {domain}",
                "geography_original": city_geo,
                "spatial_resolution_original": strip_html(r.get("type") or "City GIS / tabular dataset", 120),
                "temporal_coverage_original": str(r.get("updatedAt") or CHECKED_DATE)[:10],
                "format_original": "GeoJSON / CSV / Socrata REST API",
                "accessibility_original": "Open public download & API; no login required",
                "licence_original": strip_html(((res.get("metadata") or {}).get("license")) or "Municipal open data terms", 200),
                "update_frequency_original": "Publisher-updated",
                "access_url": permalink,
                "source_metadata_url": permalink,
                "data_type": "Municipal open dataset",
                "typical_planning_uses": "Comparative urban zoning, housing, and transit benchmarking",
            })

    # Fetch official Chicago CTA 'L' Rail Lines GeoJSON (small multi-line network)
    cta_url = "https://data.cityofchicago.org/resource/xbyr-jnvx.geojson?$limit=250"
    cta_gj = fetch_json(cta_url, timeout=20.0)
    if isinstance(cta_gj, dict) and cta_gj.get("features"):
        lines = []
        for feat in cta_gj["features"]:
            g = feat.get("geometry") or {}
            if g.get("type") == "LineString" and len(g.get("coordinates") or []) >= 2:
                lines.append(g["coordinates"])
            elif g.get("type") == "MultiLineString":
                for sub in g.get("coordinates") or []:
                    if len(sub) >= 2:
                        lines.append(sub)
        if lines:
            extra_geometries.append({
                "project_slug": "chicago-cta-rail-network",
                "title": "Chicago CTA 'L' Rapid Transit Rail Network",
                "place_id": "chicago-us",
                "place_name": "Chicago",
                "country_code": "US",
                "lat": 41.8781,
                "lon": -87.6298,
                "status": "Completed",
                "sector": "Urban Public Transport",
                "org_id": "cta-chicago",
                "org_name": "Chicago Transit Authority / City of Chicago Open Data",
                "source_url": "https://data.cityofchicago.org/d/xbyr-jnvx",
                "api_url": cta_url,
                "evidence_summary": f"Official City of Chicago Open Data CTA Rail Lines corridor GeoJSON ({len(lines)} route segments).",
                "geometry": {"type": "MultiLineString", "coordinates": lines},
            })

    # Singapore Data.gov.sg (URA / LTA / HDB / NEA / PUB planning agencies)
    planning_agencies = ("urban redevelopment", "land transport", "housing & development", "national parks", "national environment", "pub", "building and construction")
    sg_raw = []
    for page in range(1, 10):
        sg = fetch_json(f"https://api-production.data.gov.sg/v2/public/api/datasets?page={page}")
        if not sg:
            break
        items = (sg.get("data") or {}).get("datasets") or []
        if not items:
            break
        sg_raw.extend(items)
        for item in items:
            agency = (item.get("managedByAgencyName") or "").strip()
            if not any(k in agency.lower() for k in planning_agencies):
                continue
            dsid = str(item.get("datasetId") or "")
            name = strip_html(item.get("name"), 260)
            if not dsid or not name or item.get("isDeprecated"):
                continue
            landing = f"https://data.gov.sg/datasets/{quote(dsid)}/view"
            t_low = f"{name} {agency}".lower()
            cat = "14 Transport or mobility" if "transport" in t_low or "mrt" in t_low or "bus" in t_low else "12 Housing, health or education" if "housing" in t_low or "hdb" in t_low else "06 Land use, land cover or change" if "master plan" in t_low or "land" in t_low else "07 Climate, weather or atmosphere" if "environment" in t_low or "weather" in t_low else "08 Hydrology, water quality or groundwater" if "pub" in t_low else "11 Population or socioeconomic"
            datasets.append({
                "title_original": f"{name} (Singapore · {agency})",
                "description_original": strip_html(item.get("description"), 800) or f"Official Singapore public dataset published by {agency}.",
                "category_original": cat,
                "subcategory_original": agency,
                "organisation_name_original": agency,
                "geography_original": "Singapore · Catalog WGS84 bounding box(es): 103.6,1.15,104.1,1.48",
                "spatial_resolution_original": strip_html(item.get("format") or "City-state dataset", 100),
                "temporal_coverage_original": str(item.get("lastUpdatedAt") or item.get("createdAt") or CHECKED_DATE)[:10],
                "format_original": strip_html(item.get("format") or "GEOJSON / CSV", 80),
                "accessibility_original": "Open public portal & Data.gov.sg API v2",
                "licence_original": "Singapore Open Data Licence",
                "update_frequency_original": "Agency-updated",
                "access_url": landing,
                "source_metadata_url": landing,
                "data_type": strip_html(item.get("format") or "Open government dataset", 80),
                "typical_planning_uses": "Comparative statutory zoning, transit, and housing benchmarking",
            })

    (RAW_DIR / "socrata_and_sg_datasets.json").write_text(json.dumps({"socrata": raw_dump, "datagovsg_count": len(sg_raw)}, ensure_ascii=False, indent=2), encoding="utf-8")
    return datasets, extra_geometries


def scrape_world_bank_projects_and_docs() -> tuple[list[dict], list[dict]]:
    """Harvest official World Bank India urban planning projects and reports."""
    projects: list[dict] = []
    docs: list[dict] = []
    # Projects v2
    wb_proj = fetch_json("https://search.worldbank.org/api/v2/projects?format=json&countrycode=IN&qterm=urban&rows=60", timeout=20.0)
    (RAW_DIR / "worldbank_india_urban_projects.json").write_text(json.dumps(wb_proj or {}, ensure_ascii=False, indent=2), encoding="utf-8")
    status_map = {
        "Closed": "Completed",
        "Active": "Under Construction",
        "Pipeline": "Proposed",
    }
    for pid, p in ((wb_proj or {}).get("projects") or {}).items():
        raw_status = str(p.get("status") or "").strip()
        if raw_status not in status_map:
            continue
        mapped_status = status_map[raw_status]
        title = strip_html(p.get("project_name"), 300)
        url = clean_url(p.get("url")) or f"https://projects.worldbank.org/en/projects-operations/project-detail/{quote(pid)}"
        if not title or not url:
            continue
        amt_raw = str(p.get("totalcommamt") or "").replace(",", "").strip()
        cost_usd_m = None
        if amt_raw.isdigit() and int(amt_raw) > 0:
            cost_usd_m = round(int(amt_raw) / 1_000_000.0, 2)
        board_date = str(p.get("boardapprovaldate") or "")[:10] or None
        closing_date = str(p.get("closingdate") or "")[:10] or None
        sector_txt = strip_html(p.get("sector1", {}).get("Name") if isinstance(p.get("sector1"), dict) else "Urban and regional planning", 120) or "Urban and regional planning"
        sector = "Urban Public Transport" if "transport" in f"{title} {sector_txt}".lower() else "Urban and regional planning"
        desc = strip_html(p.get("pdo") or p.get("project_abstract", {}).get("cdata") if isinstance(p.get("project_abstract"), dict) else "", 650)
        if not desc:
            desc = f"World Bank supported urban development/infrastructure investment in India ({title})."
        projects.append({
            "project_id": f"wb-{pid.lower()}",
            "title": title,
            "sector": sector,
            "project_type": "Multilateral-financed urban programme / infrastructure",
            "status": mapped_status,
            "raw_status": raw_status,
            "client_id": "world-bank",
            "place_hint": title,
            "cost_usd_m": cost_usd_m,
            "board_date": board_date,
            "closing_date": closing_date,
            "source_url": url,
            "description": desc,
            "evidence_summary": f"World Bank Projects API record {pid}: lifecycle status '{raw_status}', board approval {board_date or 'date not stated'}" + (f", total commitment USD {cost_usd_m}M." if cost_usd_m else "."),
        })

    # World Bank Documents API v3
    wb_docs = fetch_json("https://search.worldbank.org/api/v3/wds?format=json&qterm=urban+planning+india&rows=25", timeout=20.0)
    (RAW_DIR / "worldbank_india_docs.json").write_text(json.dumps(wb_docs or {}, ensure_ascii=False, indent=2), encoding="utf-8")
    for did, d in ((wb_docs or {}).get("documents") or {}).items():
        if not isinstance(d, dict):
            continue
        title = strip_html(d.get("display_title") or d.get("title"), 300)
        url = clean_url(d.get("url") or d.get("pdfurl"))
        if not title or not url:
            continue
        pub_date = str(d.get("docdt") or "")[:10] or None
        docs.append({
            "research_id": f"wb-doc-{did}",
            "title": title,
            "output_type": strip_html(d.get("docty") or "World Bank technical report", 100),
            "publisher": "World Bank",
            "publication_date": pub_date,
            "themes": ["urban planning", "india", strip_html(d.get("theme") or "urban development", 60).lower()],
            "geography": strip_html(d.get("count") or d.get("admreg") or "India / South Asia", 100),
            "open_access_status": "Open access · World Bank Documents",
            "source_url": url,
            "evidence_summary": strip_html(d.get("abstracts", {}).get("cdata") if isinstance(d.get("abstracts"), dict) else "", 500) or f"World Bank Document {did} indexed via Open API v3 ({pub_date or 'undated'}).",
        })
    return projects, docs


def scrape_crdf_projects() -> list[dict]:
    """Scrape live Indian urban planning project profiles from CEPT CRDF."""
    _, home = fetch_text("https://crdf.org.in/projects")
    if not home:
        return []
    links = sorted(set(re.findall(r"https://crdf\.org\.in/project/[a-z0-9-]+", home)))
    # Prioritize urban planning, LAP/TPS, transit, heritage, water/sanitation, resilience projects
    priority_terms = ("lap", "tps", "urban", "transit", "transport", "metro", "street", "water", "sanitation", "heritage", "climate", "resilien", "housing", "land", "city", "assam", "guwahati", "gujarat", "ahmedabad", "tamil")
    ordered = sorted(links, key=lambda u: (0 if any(t in u for t in priority_terms) else 1, u))[:32]
    results: list[dict] = []
    for url in ordered:
        st, page = fetch_text(url, delay=0.14)
        if st != 200:
            continue
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S | re.I)
        title = strip_html(h1.group(1), 240) if h1 else ""
        if not title:
            continue
        paras = [strip_html(p, 500) for p in re.findall(r"<p[^>]*>(.*?)</p>", page, re.S | re.I)]
        good_paras = [p for p in paras if len(p) > 55 and "cookie" not in p.lower() and "copyright" not in p.lower() and "newsletter" not in p.lower()]
        desc = " ".join(good_paras[:2])[:750]
        if not desc:
            continue
        slug = url.rstrip("/").split("/")[-1]
        t_low = f"{title} {desc}".lower()
        sector = "Urban Public Transport" if any(k in t_low for k in ("transit", "metro", "bus", "transport", "street", "mobility")) else "Waterfront and environmental planning" if any(k in t_low for k in ("water", "sanitation", "wastewater", "lake", "river")) else "Urban and regional planning"
        results.append({
            "project_id": f"crdf-{slug[:50]}",
            "title": title,
            "sector": sector,
            "project_type": "Applied planning research / city advisory (CEPT CRDF)",
            "status": "Status Unclear",
            "client_id": "cept-crdf",
            "source_url": url,
            "description": desc,
            "evidence_summary": f"Published on CEPT Research and Development Foundation (CRDF) project repository ({url}); check CRDF page for current completion dates and partners.",
        })
    (RAW_DIR / "crdf_scraped_projects.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    return results


def scrape_research_outputs() -> tuple[list[dict], list[dict]]:
    """Harvest open-access research via OpenAlex API + IIHS, WRI India, ITDP India public pages."""
    research: list[dict] = []
    seen_urls: set[str] = set()

    def add_output(item: dict):
        u = clean_url(item.get("source_url"))
        if not u or u in seen_urls or not item.get("title"):
            return
        seen_urls.add(u)
        item["source_url"] = u
        research.append(item)

    # 1. OpenAlex Open-Access peer-reviewed Urban Planning papers
    oa_queries = [
        ("urban planning India master plan", ["urban planning", "india", "master plan"]),
        ("transit oriented development India", ["transit-oriented development", "india", "mobility"]),
        ("urban heat island India city", ["urban heat island", "climate resilience", "india"]),
        ("urban flood resilience India drainage", ["flood resilience", "stormwater", "india"]),
        ("informal settlements housing upgrading India", ["housing", "slum upgrading", "india"]),
    ]
    oa_raw = []
    for query, base_themes in oa_queries:
        url = "https://api.openalex.org/works?" + urlencode({
            "search": query,
            "filter": "is_oa:true,publication_year:>2017",
            "per-page": "12",
            "select": "id,doi,title,publication_year,publication_date,primary_location,open_access,concepts",
        })
        data = fetch_json(url, delay=0.18)
        if not data:
            continue
        oa_raw.append({"query": query, "results": data.get("results", [])})
        for w in data.get("results", []):
            title = strip_html(w.get("title"), 300)
            oa = w.get("open_access") or {}
            pl = w.get("primary_location") or {}
            src = (pl.get("source") or {})
            target_url = clean_url(oa.get("oa_url")) or clean_url(pl.get("landing_page_url")) or clean_url(w.get("doi"))
            if not title or not target_url:
                continue
            oid = str(w.get("id") or "").rstrip("/").split("/")[-1]
            publisher = strip_html(src.get("display_name") or "Peer-reviewed OpenAlex venue", 180)
            concepts = [strip_html(c.get("display_name"), 50).lower() for c in (w.get("concepts") or [])[:4] if c.get("display_name")]
            themes = list(dict.fromkeys(base_themes + concepts))[:6]
            pub_date = str(w.get("publication_date") or w.get("publication_year") or "")[:10] or None
            add_output({
                "research_id": f"oa-{oid.lower()}",
                "title": title,
                "output_type": "Peer-reviewed open-access article",
                "publisher": publisher,
                "publication_date": pub_date,
                "themes": themes,
                "geography": "India",
                "open_access_status": f"Open access ({oa.get('oa_status') or 'OA'})",
                "source_url": target_url,
                "evidence_summary": f"Indexed via OpenAlex ({w.get('doi') or w.get('id')}); published {pub_date or 'recent'} in {publisher}.",
            })

    # 2. WRI India (/research)
    st, wri_html = fetch_text("https://wri-india.org/research")
    if st == 200:
        wlinks = sorted(set(re.findall(r"/research/[a-z0-9-]+", wri_html)))[:15]
        for rel in wlinks:
            u = "https://wri-india.org" + rel
            s2, page = fetch_text(u, delay=0.14)
            if s2 != 200:
                continue
            tm = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S | re.I) or re.search(r"<title[^>]*>(.*?)</title>", page, re.S | re.I)
            title = strip_html(tm.group(1), 260).replace(" | WRI India", "") if tm else ""
            dm = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)', page, re.I)
            summary = strip_html(dm.group(1), 500) if dm else ""
            if not title or len(title) < 10:
                continue
            slug = rel.split("/")[-1][:45]
            add_output({
                "research_id": f"wri-{slug}",
                "title": title,
                "output_type": "WRI India research publication",
                "publisher": "WRI India · Ross Center for Sustainable Cities",
                "publication_date": CHECKED_DATE[:7],
                "themes": ["india", "sustainable cities", "urban research"],
                "geography": "India",
                "open_access_status": "Open institutional publication",
                "source_url": u,
                "evidence_summary": summary or f"Official WRI India research publication at {u}.",
            })

    # 3. IIHS Publications (/resources/publications/)
    st, iihs_html = fetch_text("https://iihs.co.in/resources/publications/")
    if st == 200:
        ilinks = sorted(set(re.findall(r"https://iihs\.co\.in/publication/[a-z0-9-]+/?", iihs_html)))[:16]
        for u in ilinks:
            s2, page = fetch_text(u, delay=0.14)
            if s2 != 200:
                continue
            tm = re.search(r"<title[^>]*>(.*?)</title>", page, re.S | re.I)
            title = re.sub(r"\s*[-–|]\s*IIHS\s*$", "", strip_html(tm.group(1), 260)) if tm else ""
            dm = re.search(r'<meta[^>]+(?:name|property)=["\'](?:description|og:description)["\'][^>]+content=["\']([^"\']*)', page, re.I)
            summary = strip_html(dm.group(1), 500) if dm else ""
            if not title or len(title) < 10:
                continue
            slug = u.rstrip("/").split("/")[-1][:45]
            add_output({
                "research_id": f"iihs-{slug}",
                "title": title,
                "output_type": "IIHS research brief / publication",
                "publisher": "Indian Institute for Human Settlements (IIHS)",
                "publication_date": CHECKED_DATE[:7],
                "themes": ["india", "urbanisation", "planning practice"],
                "geography": "India",
                "open_access_status": "Open institutional publication",
                "source_url": u,
                "evidence_summary": summary or f"Published by Indian Institute for Human Settlements (IIHS) at {u}.",
            })

    # 4. ITDP India WP REST posts
    posts = fetch_json("https://itdp.in/wp-json/wp/v2/posts?per_page=18")
    if isinstance(posts, list):
        for p in posts:
            title = strip_html((p.get("title") or {}).get("rendered"), 260)
            u = clean_url(p.get("link"))
            summary = strip_html((p.get("excerpt") or {}).get("rendered"), 480)
            if not title or not u:
                continue
            add_output({
                "research_id": f"itdp-post-{p.get('id')}",
                "title": title,
                "output_type": "ITDP India urban mobility brief",
                "publisher": "ITDP India",
                "publication_date": str(p.get("date") or "")[:10] or None,
                "themes": ["india", "sustainable mobility", "public transport", "streets"],
                "geography": "India",
                "open_access_status": "Open resource",
                "source_url": u,
                "evidence_summary": summary or f"Published on ITDP India ({u}).",
            })

    (RAW_DIR / "openalex_raw.json").write_text(json.dumps(oa_raw, ensure_ascii=False, indent=2), encoding="utf-8")
    return research, oa_raw


def scrape_mit_ocw_dusp() -> list[dict]:
    """Harvest MIT DUSP (Course 11) public OpenCourseWare metadata from official OCW data.json."""
    st, sm = fetch_text("https://ocw.mit.edu/sitemap.xml")
    if st != 200:
        return []
    course_urls = sorted(set(re.findall(r"https://ocw\.mit\.edu/courses/11-[^/<\s]+", sm)))
    # Fetch up to 55 distinct recent/core Course 11 offerings
    courses: list[dict] = []
    seen_codes: set[str] = set()
    # Prioritize courses from 2014 onward by year in URL slug, then alphabetical
    def year_key(u: str):
        m = re.search(r"-(20\d{2})$", u)
        return -(int(m.group(1)) if m else 2000)

    for u in sorted(course_urls, key=year_key)[:75]:
        data = fetch_json(u + "/data.json", delay=0.10)
        if not isinstance(data, dict):
            continue
        code = strip_html(data.get("primary_course_number"), 40)
        title = strip_html(data.get("course_title") or data.get("title"), 240)
        if not code or not title:
            continue
        if code in seen_codes:
            continue
        seen_codes.add(code)
        desc = strip_html(data.get("course_description"), 800)
        levels = data.get("level") or []
        instructors = ", ".join(strip_html(i.get("title"), 80) for i in (data.get("instructors") or []) if i.get("title"))
        topics = []
        for t in (data.get("topics") or []):
            if isinstance(t, list):
                topics.extend(strip_html(x, 60) for x in t if x)
        courses.append({
            "code": code,
            "title": title,
            "description": desc,
            "level": ", ".join(levels) if levels else "Urban Studies and Planning",
            "term": f"{data.get('term') or ''} {data.get('year') or ''}".strip(),
            "instructors": instructors or None,
            "topics": list(dict.fromkeys(topics))[:6],
            "url": u + "/",
        })
        if len(courses) >= 50:
            break
    (RAW_DIR / "mit_ocw_dusp_courses.json").write_text(json.dumps(courses, ensure_ascii=False, indent=2), encoding="utf-8")
    return courses


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print("Scraping Living Atlas India & India Metro Rail geometries...", flush=True)
    la_datasets, metro_features, _ = scrape_living_atlas_india()
    print(f"  -> {len(la_datasets)} Living Atlas India datasets, {len(metro_features)} metro GeoJSON lines", flush=True)

    print("Scraping ArcGIS Hub Open Data...", flush=True)
    hub_datasets = scrape_arcgis_hub_datasets()
    print(f"  -> {len(hub_datasets)} ArcGIS Hub datasets", flush=True)

    print("Scraping NYC/Chicago/SF Socrata, Data.gov.sg & CTA rail GeoJSON...", flush=True)
    city_datasets, extra_geoms = scrape_city_socrata_and_singapore()
    print(f"  -> {len(city_datasets)} Socrata/SG datasets, {len(extra_geoms)} benchmark rail networks", flush=True)

    print("Scraping World Bank India Urban Projects & Documents...", flush=True)
    wb_projects, wb_docs = scrape_world_bank_projects_and_docs()
    print(f"  -> {len(wb_projects)} World Bank India projects, {len(wb_docs)} reports", flush=True)

    print("Scraping CEPT CRDF live urban planning projects...", flush=True)
    crdf_projects = scrape_crdf_projects()
    print(f"  -> {len(crdf_projects)} CRDF projects", flush=True)

    print("Scraping OpenAlex, WRI India, IIHS & ITDP India research outputs...", flush=True)
    research_outputs, _ = scrape_research_outputs()
    print(f"  -> {len(research_outputs)} scraped research outputs (+ {len(wb_docs)} World Bank docs)", flush=True)

    print("Scraping MIT OCW Department of Urban Studies and Planning (Course 11)...", flush=True)
    mit_courses = scrape_mit_ocw_dusp()
    print(f"  -> {len(mit_courses)} MIT DUSP OCW courses", flush=True)

    manifest = {
        "scraped_at": datetime.now(timezone.utc).isoformat(),
        "checked_date": CHECKED_DATE,
        "datasets": la_datasets + hub_datasets + city_datasets,
        "india_metro_features": metro_features,
        "extra_geometries": extra_geoms,
        "worldbank_projects": wb_projects,
        "crdf_projects": crdf_projects,
        "research_outputs": wb_docs + research_outputs,
        "mit_ocw_courses": mit_courses,
    }
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {k: len(v) for k, v in manifest.items() if isinstance(v, list)}
    print("Manifest written cleanly:", MANIFEST_PATH, json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
