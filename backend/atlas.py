"""Evidence-first Atlas tables and local API helpers.

All seed rows are curated metadata snapshots. The application never fetches an
external source automatically; source URLs are shown for human verification.
"""
from __future__ import annotations

import json
import csv
import hashlib
import io
import math
import re
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit


PROJECT_STATUSES = {
    "Proposed", "Tendered", "Approved", "Under Construction", "Completed",
    "Cancelled", "Stalled", "Status Unclear",
}
VERIFY_STATUSES = {"Verified Official", "Company-Reported", "Single-Source", "Needs Review"}
NOW_DATE = "2026-11-14"


def _upgrade_atlas_v2(conn: sqlite3.Connection, base=None) -> None:
    """Add a small, source-backed global research-centre seed and cached city refs."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=2").fetchone():
        return
    root = Path(base) if base else Path(__file__).resolve().parents[1]
    point_file = root / "data" / "raw" / "research_lab_city_points.json"
    city_rows = json.loads(point_file.read_text(encoding="utf-8-sig"))
    stamp = utcnow()
    city_by_id = {row["id"]: row for row in city_rows}
    city_specs = [
        ("cambridge-ma", "Cambridge, Massachusetts", "US", None),
        ("london-uk", "London", "GB", None),
        ("berkeley-ca", "Berkeley, California", "US", None),
        ("los-angeles-ca", "Los Angeles", "US", None),
        ("delft-nl", "Delft", "NL", None),
        ("toronto-ca", "Toronto", "CA", None),
        ("ahmedabad-in", "Ahmedabad", "IN", "india"),
        ("bengaluru-in", "Bengaluru", "IN", "india"),
    ]
    for cid, name, country_code, parent in city_specs:
        point = city_by_id[cid]
        osm_kind = point["osm_type"]
        osm_url = f"https://www.openstreetmap.org/{osm_kind}/{point['osm_id']}"
        conn.execute("""INSERT OR IGNORE INTO atlas_places
          (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
           evidence_summary,license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (cid,name,"City",parent,country_code,float(point["lat"]),float(point["lon"]),
           "City reference point · approximate (OpenStreetMap geocoder)",osm_url,None,NOW_DATE,NOW_DATE,
           "Single-Source",f"One-time cached city search for {point['query']}; this is a city reference point, not a campus coordinate. OSM record: {point['display_name']}.",
           "© OpenStreetMap contributors; ODbL. Coordinates were geocoded once and cached locally; no live geocoding occurs in the app.",stamp,stamp))

    centres = [
      ("mit-dusp","MIT Department of Urban Studies and Planning","University planning department","United States","https://dusp.mit.edu/",["urban planning","city design","housing","transport","environment"],"cambridge-ma","https://dusp.mit.edu/","MIT describes DUSP as an urban planning department focused on place-making and urban and environmental problems."),
      ("ucl-bartlett-planning","The Bartlett School of Planning, UCL","University planning school","United Kingdom","https://www.ucl.ac.uk/bartlett/planning/",["spatial planning","housing","regeneration","transport","sustainability"],"london-uk","https://www.ucl.ac.uk/bartlett/planning/about","UCL describes the school as a research-led planning school based in London with research spanning planning, governance, regeneration, transport and sustainability."),
      ("lse-cities","LSE Cities","Urban research centre","United Kingdom","https://www.lse.ac.uk/cities",["urban governance","city research","urban policy","comparative cities"],"london-uk","https://www.lse.ac.uk/Cities/about/contact-us","LSE describes LSE Cities as an international centre investigating contemporary cities; its contact page gives a London address."),
      ("berkeley-iurd","Institute of Urban and Regional Development, UC Berkeley","Urban research institute","United States","https://ced.berkeley.edu/iurd",["urban equity","regional development","climate adaptation","health"],"berkeley-ca","https://ced.berkeley.edu/iurd/about","UC Berkeley describes IURD as an interdisciplinary research hub working on urban equity and climate adaptation."),
      ("ucla-lewis-center","Ralph & Goldy Lewis Center for Regional Policy Studies, UCLA","Regional policy research centre","United States","https://lewis.ucla.edu/",["regional policy","housing affordability","transport equity"],"los-angeles-ca","https://lewis.ucla.edu/about/","UCLA states that the Lewis Center advances research on housing affordability and transportation equity in the Los Angeles region."),
      ("tudelft-urbanism","TU Delft Department of Urbanism","University research department","Netherlands","https://www.tudelft.nl/en/architecture-and-the-built-environment/about-the-faculty/departments/urbanism",["urban design","spatial planning","delta urbanism","urban data science"],"delft-nl","https://www.tudelft.nl/en/architecture-and-the-built-environment/about-the-faculty/departments/urbanism/research","TU Delft describes Urbanism as a multidisciplinary research programme with themes including delta, inclusive, green and data-supported urbanism."),
      ("utoronto-school-cities","University of Toronto School of Cities","Urban research institute","Canada","https://schoolofcities.utoronto.ca/",["urban research","cities","climate","equity","migration"],"toronto-ca","https://schoolofcities.utoronto.ca/about-us/","The School of Cities describes itself as a multidisciplinary hub for urban research, education and engagement based at the University of Toronto."),
      ("cept-crdf","CEPT Research and Development Foundation (CRDF)","Urban research and advisory foundation","India","https://crdf.org.in/",["urban planning","urban transport","applied geomatics","urban policy","water and sanitation"],"ahmedabad-in","https://crdf.org.in/","CRDF describes its research and advisory work and lists domain centres including Urban Planning and Policy, Applied Geomatics and Urban Transport."),
      ("iihs-research","Indian Institute for Human Settlements (IIHS) Research","Urban research institute","India","https://iihs.co.in/what-we-do/research/",["urbanisation","governance","housing","climate","infrastructure"],"bengaluru-in","https://iihs.co.in/what-we-do/research/","IIHS describes interdisciplinary urban research for and in the Global South across interconnected urban themes."),
    ]
    for oid,name,kind,country,website,sectors,cid,url,evidence in centres:
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (oid,name,kind,country,website,json.dumps(sectors),url,None,NOW_DATE,NOW_DATE,
           "Verified Official",evidence,"Institutional metadata and source link only; follow publisher terms.",stamp,stamp))
        rel_id = uuid.uuid5(uuid.NAMESPACE_URL,f"organization|{oid}|active_in|place|{cid}").hex
        point = city_by_id[cid]
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
          (rel_id,"organization",oid,"active_in","place",cid,
           point.get("source_url") or f"https://www.openstreetmap.org/{point['osm_type']}/{point['osm_id']}",
           "Official institutional source identifies this centre; map marker is an approximate city reference point from cached OSM geocoding, not the institution's building coordinates.","Verified Official",stamp))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(2,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v3(conn: sqlite3.Connection) -> None:
    """Add a small consultancy directory and company-reported urban planning cases."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=3").fetchone():
        return
    stamp = utcnow()
    firms = [
      ("aecom", "AECOM", "Planning consultancy", "International", "https://aecom.com/markets/cities/", ["urban planning", "master planning", "cities", "transport", "climate resilience"], "AECOM's official Cities and Urbanism + Planning pages describe its planning, master-planning, city advisory and resilience work. Portfolio claims are labelled company-reported."),
      ("arup", "Arup", "Planning and design consultancy", "International", "https://www.arup.com/en-us/markets/cities/", ["city planning", "masterplanning", "urban design", "transport", "resilience"], "Arup's official Cities page describes city planning, masterplanning, urban design and transport consulting services. Portfolio claims are labelled company-reported."),
      ("wsp", "WSP", "Planning consultancy", "International", "https://www.wsp.com/en-us/services/planning-community-development-and-environmental-assessment", ["regional planning", "master planning", "community development", "transport", "environment"], "WSP's official Planning service page describes policy planning, comprehensive plans, master planning and infrastructure corridors. Portfolio claims are labelled company-reported."),
      ("arcadis", "Arcadis", "Planning and design consultancy", "International", "https://www.arcadis.com/en/projects", ["urban design", "planning", "landscape architecture", "cities", "climate resilience"], "Arcadis' official project directory includes Planning, Landscape Architecture and Urban Design work and provides project-level public sources."),
    ]
    for oid,name,kind,country,url,sectors,evidence in firms:
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (oid,name,kind,country,url,json.dumps(sectors),url,None,NOW_DATE,NOW_DATE,
           "Company-Reported",evidence,"Company profile metadata and links only; project claims retain their original source and attribution.",stamp,stamp))

    clients = [
      ("andhra-pradesh-government", "Government of Andhra Pradesh", "State government", "India", "https://aecom.com/projects/vizag-smart-city/", ["urban development", "smart cities"], "AECOM's project page names the Government of Andhra Pradesh as its partner for the Visakhapatnam planning framework; client attribution is company-reported."),
      ("jeddah-municipality", "Jeddah Municipality", "Municipal government", "Saudi Arabia", "https://aecom.com/sa/projects/jeddah-city-plans/", ["city planning", "governance"], "AECOM's project page identifies Jeddah Municipality as its partner on the Jeddah Plans; client attribution is company-reported."),
    ]
    for oid,name,kind,country,url,sectors,evidence in clients:
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (oid,name,kind,country,None,json.dumps(sectors),url,None,NOW_DATE,NOW_DATE,
           "Company-Reported",evidence,"Attribution metadata only; see original company page.",stamp,stamp))

    # These are approximate city reference points, not project boundaries or site coordinates.
    places = [
      ("visakhapatnam-in", "Visakhapatnam", "IN", 17.6868, 83.2185, "https://www.openstreetmap.org/?mlat=17.6868&mlon=83.2185#map=10/17.6868/83.2185", "AECOM's portfolio identifies Visakhapatnam as the project city. The displayed point is an approximate city reference only; it is not a project footprint."),
      ("jeddah-sa", "Jeddah", "SA", 21.4858, 39.1925, "https://www.openstreetmap.org/?mlat=21.4858&mlon=39.1925#map=10/21.4858/39.1925", "AECOM's portfolio identifies Jeddah as the project city. The displayed point is an approximate city reference only; it is not a project footprint."),
    ]
    for pid,name,cc,lat,lon,osm,evidence in places:
        conn.execute("""INSERT OR IGNORE INTO atlas_places
          (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
           evidence_summary,license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,NULL,?,?,?,?,?,NULL,?,?,?,?,?,?,?)""",
          (pid,name,"City",cc,lat,lon,"City reference point · approximate",osm,NOW_DATE,NOW_DATE,
           "Single-Source",evidence,"© OpenStreetMap contributors; ODbL. Approximate city point only.",stamp,stamp))

    firm_cases = [
      ("aecom-vizag-smart-city", "Visakhapatnam Smart City Framework Plan", "Urban planning", "Smart-city framework and regional plan", "visakhapatnam-in", "andhra-pradesh-government", "2016", "AECOM reports that its team prepared a framework plan for Visakhapatnam and its surrounding 5,500 km² region, including strategic planning, sector plans and infrastructure priorities. The source is a company portfolio; this Atlas does not treat it as an independently verified current project status.", "https://aecom.com/projects/vizag-smart-city/", "2016", "https://aecom.com/projects/vizag-smart-city/"),
      ("aecom-jeddah-city-plans", "Jeddah City Plans", "Urban and regional planning", "Strategic city plan", "jeddah-sa", "jeddah-municipality", None, "AECOM reports a 30-month strategic planning programme with Jeddah Municipality, covering city growth, spatial planning, governance, public realm and access to transit and amenities. The Atlas records the company-reported portfolio claim and does not infer present delivery status.", "https://aecom.com/sa/projects/jeddah-city-plans/", None, "https://aecom.com/sa/projects/jeddah-city-plans/"),
    ]
    for pid,title,sector,ptype,place,client,date,evidence,url,reported,loc_url in firm_cases:
        conn.execute("""INSERT OR IGNORE INTO atlas_projects
          (project_id,title,sector,project_type,place_id,status,client_organization_id,
           delivery_organizations_json,description,milestones_json,cost_amount,currency,cost_date,
           expected_completion_date,source_reported_date,date_accessed,last_checked_date,
           verification_status,evidence_summary,source_url,secondary_urls_json,license_or_reuse_terms,
           claim_type,location_precision,location_source_url,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (pid,title,sector,ptype,place,"Status Unclear",client,json.dumps(["aecom"]),evidence,"[]",
           None,None,None,None,reported,NOW_DATE,NOW_DATE,"Company-Reported",evidence,url,"[]",
           "Metadata and link only; respect source terms.","Company-Reported",
           "City reference point · approximate; not project geometry",loc_url,stamp,stamp))
        for rel,typ,target,source,summary in [
          ("reported_by","organization","aecom",url,"Company portfolio identifies AECOM's role; this is a company-reported claim."),
          ("client","organization",client,url,"Company portfolio identifies the client/partner; attribution is company-reported."),
          ("located_in","place",place,url,"Official portfolio names the project city; map location is city-level approximate, not a site or project boundary."),
        ]:
          conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
            (uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|{rel}|{typ}|{target}").hex,"project",pid,rel,typ,target,source,summary,"Company-Reported",stamp))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(3,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v4(conn: sqlite3.Connection) -> None:
    """Add auditable monthly PAIMANA sector snapshots for the infrastructure pulse."""
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS atlas_pulse_imports(
      import_id TEXT PRIMARY KEY, report_month TEXT NOT NULL, source_url TEXT NOT NULL,
      file_name TEXT, file_sha256 TEXT NOT NULL, sector_count INTEGER NOT NULL,
      imported_at TEXT NOT NULL, imported_by TEXT NOT NULL DEFAULT 'Local user');
    CREATE TABLE IF NOT EXISTS atlas_pulse_sector_rows(
      import_id TEXT NOT NULL REFERENCES atlas_pulse_imports(import_id),
      sector_name TEXT NOT NULL, project_count INTEGER NOT NULL,
      original_cost REAL, revised_cost REAL, expenditure REAL,
      PRIMARY KEY(import_id,sector_name));
    CREATE INDEX IF NOT EXISTS idx_atlas_pulse_month ON atlas_pulse_imports(report_month,imported_at DESC);
    """)
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=4").fetchone():
        return
    source = "https://ipm.mospi.gov.in/Content/PDF/FlashReport_March_2026.pdf"
    stamp = utcnow()
    rows = [
      ("Roads & Highways",1120,1034561,1060740,351917),
      ("Railways",246,690683,841907,571255),
      ("Aviation & Aviation Infrastructure",26,21601,22815,10583),
      ("Urban Public Transport",26,299557,320189,180184),
      ("Shipping",7,14726,14767,9771),
      ("Inland Waterways",2,5546,5258,4340),
      ("Logistics Infrastructure",1,763,763,430),
    ]
    digest = hashlib.sha256(b"PAIMANA-FlashReport-March-2026-sector-overview").hexdigest()
    import_id = "paimana-seed-2026-03"
    conn.execute("""INSERT OR IGNORE INTO atlas_pulse_imports
      (import_id,report_month,source_url,file_name,file_sha256,sector_count,imported_at,imported_by)
      VALUES(?,?,?,?,?,?,?,?)""",
      (import_id,"2026-03",source,"Official MoSPI Flash Report · March 2026",digest,len(rows),stamp,"Curated official report snapshot"))
    for row in rows:
        conn.execute("INSERT OR IGNORE INTO atlas_pulse_sector_rows VALUES(?,?,?,?,?,?)",(import_id,*row))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(4,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v5(conn: sqlite3.Connection, base=None) -> None:
    """Seed the official May 2026 national urban public-transport project cohort."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=5").fetchone():
        return
    root=Path(base) if base else Path(__file__).resolve().parents[1]
    payload=json.loads((root/"data"/"raw"/"paimana_urban_transport_may_2026.json").read_text(encoding="utf-8-sig"))
    stamp=utcnow(); month=payload["report_month"]; source=payload["source_url"]
    conn.execute("""INSERT OR IGNORE INTO atlas_organizations
      (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
       source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
       license_or_reuse_terms,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      ("mohua","Ministry of Housing and Urban Affairs (MoHUA)","National ministry","India",
       "https://mohua.gov.in/",json.dumps(["urban development","public transport","urban infrastructure"]),source,
       month,NOW_DATE,NOW_DATE,"Verified Official",
       "Named as the Line Ministry for the PAIMANA Urban Public Transport project cohort reported as of May 2026. Individual project delivery arrangements are not inferred.",
       "Institutional metadata and links only; check publisher terms.",stamp,stamp))
    conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
      (uuid.uuid5(uuid.NAMESPACE_URL,"organization|mohua|active_in|place|india").hex,
       "organization","mohua","active_in","place","india",source,
       "National ministry named as Line Ministry for this cohort. Map point is country-level only.","Verified Official",stamp))
    for item in payload["rows"]:
        project_id="paimana-"+str(item["code"])
        original=item.get("original_cost"); revised=item.get("revised_cost"); expenditure=item.get("expenditure")
        chosen_cost=revised if revised is not None else original
        original_target=item.get("original_end_date"); revised_target=item.get("revised_date")
        target=revised_target or original_target
        expected=None
        if target:
            try:expected=datetime.strptime(target,"%d/%m/%Y").date().isoformat()
            except ValueError:expected=None
        evidence=(f"PAIMANA project code {item['code']}. The MoSPI dashboard, as of May 2026, names the Ministry of Housing & Urban Affairs as Line Ministry and lists original cost ₹{original if original is not None else 'not stated'} crore; "
          f"revised cost ₹{revised if revised is not None else 'not stated'} crore; cumulative expenditure ₹{expenditure if expenditure is not None else 'not stated'} crore; "
          f"original end date {original_target or 'not stated'}; revised date {revised_target or 'not stated'}. "
          "This is a dated official monitoring snapshot. It does not by itself establish current lifecycle status or project geometry.")
        conn.execute("""INSERT OR IGNORE INTO atlas_projects
          (project_id,title,sector,project_type,place_id,status,client_organization_id,delivery_organizations_json,
           description,milestones_json,cost_amount,currency,cost_date,expected_completion_date,source_reported_date,
           date_accessed,last_checked_date,verification_status,evidence_summary,source_url,secondary_urls_json,
           license_or_reuse_terms,claim_type,location_precision,location_source_url,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (project_id,item["title"],payload["sector"],"Urban public transport infrastructure project","india",
           "Status Unclear",None,"[]",evidence,"[]",chosen_cost,payload["currency_unit"],month,expected,month,
           NOW_DATE,NOW_DATE,"Verified Official",evidence,source,"[]",
           "Project metadata transcribed from the official dashboard; link to source and follow applicable reuse terms.",
           "Official source","India country-level reference only; city/site location is not supplied by the source row",source,stamp,stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"project|{project_id}|located_in|place|india").hex,"project",project_id,
           "located_in","place","india",source,
           "PAIMANA reports the project under India's national monitoring. The imported row does not supply an authoritative city coordinate, corridor line, or site boundary; this is a country-level reference only.","Verified Official",stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"project|{project_id}|reported_under_ministry|organization|mohua").hex,
           "project",project_id,"reported_under_ministry","organization","mohua",source,
           "The PAIMANA table names the Ministry of Housing & Urban Affairs as Line Ministry.","Verified Official",stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_field_history VALUES(?,?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"project|{project_id}|status|{month}").hex,"project",project_id,
           "status",None,"Status Unclear",stamp,month,source,"Verified Official",evidence))
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"project|{project_id}|source-snapshot|{month}").hex,"project",project_id,
           "new_record","PAIMANA snapshot · May 2026",evidence,source,month,stamp,"Verified Official"))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(5,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v6(conn: sqlite3.Connection) -> None:
    """Add a like-for-like historical transport series and the linked report records."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=6").fetchone():
        return
    stamp=utcnow()
    older_source="https://ipm.mospi.gov.in/Content/pdf/FlashReport_August_2025.pdf"
    older_id="paimana-seed-2025-08-upt"
    older_digest=hashlib.sha256(b"PAIMANA-FlashReport-August-2025-urban-public-transport").hexdigest()
    conn.execute("""INSERT OR IGNORE INTO atlas_pulse_imports
      (import_id,report_month,source_url,file_name,file_sha256,sector_count,imported_at,imported_by)
      VALUES(?,?,?,?,?,?,?,?)""",
      (older_id,"2025-08",older_source,"Official MoSPI Flash Report · August 2025",older_digest,1,stamp,"Curated official report snapshot"))
    conn.execute("INSERT OR IGNORE INTO atlas_pulse_sector_rows VALUES(?,?,?,?,?,?)",
      (older_id,"Urban Public Transport",21,223017,243598,159570))
    outputs=[
      ("mospi-flash-august-2025","MoSPI Monthly Flash Report · August 2025","Monthly infrastructure monitoring report","2025-08",older_source,
       "The official report's sector overview lists 21 Urban Public Transport projects, original cost ₹223,017 crore, revised cost ₹243,598 crore, and cumulative expenditure ₹159,570 crore. This is the August 2025 sector snapshot; project lifecycle status is not implied.",
       ["urban transport","infrastructure finance","project monitoring"]),
      ("mospi-flash-march-2026","MoSPI Monthly Flash Report · March 2026","Monthly infrastructure monitoring report","2026-03",PAIMANA_REPORT_URL,
       "The official report's sector overview includes seven transport and logistics sector rows, including 26 Urban Public Transport projects with original cost ₹299,557 crore, revised cost ₹320,189 crore, and cumulative expenditure ₹180,184 crore. The pulse table transcribes the seven displayed sector rows; this is not a census of all monitored projects.",
       ["urban transport","infrastructure finance","project monitoring"]),
    ]
    for rid,title,kind,month,url,evidence,themes in outputs:
        conn.execute("""INSERT OR IGNORE INTO atlas_research_outputs
          (research_id,title,output_type,publisher,publication_date,themes_json,geography,open_access_status,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (rid,title,kind,"Ministry of Statistics and Programme Implementation · Infrastructure & Project Monitoring Division",
           month,json.dumps(themes),"India","Official government publication; publisher terms apply",url,month,
           NOW_DATE,NOW_DATE,"Verified Official",evidence,
           "Metadata and citation only; check publisher terms before redistributing report material.",stamp,stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"research|{rid}|scope|place|india").hex,"research",rid,"scope","place","india",url,
           "The report covers India's central-sector infrastructure monitoring programme.","Verified Official",stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"research|{rid}|published|{month}").hex,"research",rid,"new_record",
           "MoSPI Flash Report · "+month,evidence,url,month,stamp,"Verified Official"))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(6,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v7(conn: sqlite3.Connection, base=None) -> None:
    """Expand the research atlas with globally distributed, source-backed hubs."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=7").fetchone():
        return
    root=Path(base) if base else Path(__file__).resolve().parents[1]
    points=json.loads((root/"data"/"raw"/"research_lab_city_points.json").read_text(encoding="utf-8-sig"))
    by_id={row["id"]:row for row in points}
    stamp=utcnow()
    city_specs=[
      ("capetown-za","Cape Town","ZA"),("singapore","Singapore","SG"),
      ("brooklyn-us","Brooklyn, New York","US"),("nairobi-ke","Nairobi","KE"),
      ("washington-dc","Washington, DC","US"),
    ]
    for cid,name,cc in city_specs:
        point=by_id[cid]; osm_url=f"https://www.openstreetmap.org/{point['osm_type']}/{point['osm_id']}"
        precision=point.get("precision","City reference point · approximate")+" (OpenStreetMap geocoder)"
        conn.execute("""INSERT OR IGNORE INTO atlas_places
          (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
           evidence_summary,license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (cid,name,"City / city-state reference",None,cc,float(point["lat"]),float(point["lon"]),precision,
           osm_url,None,NOW_DATE,NOW_DATE,"Single-Source",
           f"One-time cached Nominatim city search for {point['query']}; this is an approximate city, borough, or city-state reference, not an institution building coordinate. OSM record: {point['display_name']}.",
           "© OpenStreetMap contributors; ODbL. Coordinates cached once; the app never geocodes at runtime.",stamp,stamp))
    centres=[
      ("wri-ross-center","WRI Ross Center for Sustainable Cities","Urban research and practice centre","International","https://www.wri.org/cities",["urban development","transport","climate","housing","water"],"washington-dc","https://www.wri.org/cities/about","WRI describes the Ross Center as working with city leaders on integrated urban challenges through research and partnerships. WRI lists its Washington, DC office; the map point is a city reference."),
      ("lincoln-institute-land-policy","Lincoln Institute of Land Policy","Land policy research institute","United States","https://www.lincolninst.edu/",["land policy","land use","public finance","urban planning"],"cambridge-ma","https://www.lincolninst.edu/about-lincoln-institute","The Lincoln Institute describes its work as research, policy and education on land use and taxation. The mapped location is approximate Cambridge, Massachusetts."),
      ("african-centre-cities","African Centre for Cities, University of Cape Town","Urban research centre","South Africa","https://www.africancentreforcities.net/",["urban research","African cities","urban governance","climate","informality"],"capetown-za","https://www.africancentreforcities.net/about/acc-at-uct/","The African Centre for Cities describes itself as an interdisciplinary hub at the University of Cape Town. Its contact page identifies the Cape Town location; the map point is city-level."),
      ("centre-liveable-cities","Centre for Liveable Cities, Singapore","Urban policy and research centre","Singapore","https://www.clc.gov.sg/",["urban governance","urban sustainability","city planning","capability development"],"singapore","https://www.clc.gov.sg/who-we-are/what-we-do/","The Centre for Liveable Cities describes research, knowledge and capability work on liveable and sustainable cities. The map uses a Singapore city-state reference, not the office location."),
      ("nyu-marron","NYU Marron Institute of Urban Management","Urban research institute","United States","https://marroninstitute.nyu.edu/",["urban management","transport","land use","civic analytics","urban expansion"],"brooklyn-us","https://marroninstitute.nyu.edu/about","NYU Marron describes applied research addressing urban challenges and identifies its address in Brooklyn, New York. The map marker is an approximate borough reference."),
      ("un-habitat-urban-planning-branch","UN-Habitat Urban Planning and Design Branch","International urban planning research programme","International","https://unhabitat.org/",["urban planning","integrated cities","urban design","regional practice"],"nairobi-ke","https://unhabitat.org/on-compact-integrated-connected-cities-raf-tuts-un-habitat","UN-Habitat's official page identifies its Regional Office for Africa Urban Planning and Design Branch coordinator in Nairobi. The marker is a city reference, not an office coordinate."),
      ("singapore-eth-fcl-global","Singapore-ETH Centre · Future Cities Laboratory Global","Urban research laboratory","Singapore / Switzerland","https://sec.ethz.ch/",["urban sustainability","urban design","resilience","climate","spatial science"],"singapore","https://sec.ethz.ch/research.html","Singapore-ETH Centre describes its research programmes, including Future Cities Laboratory Global, based at CREATE in Singapore. The map uses a city-state reference, not a campus coordinate."),
    ]
    for oid,name,kind,country,website,sectors,cid,url,evidence in centres:
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (oid,name,kind,country,website,json.dumps(sectors),url,None,NOW_DATE,NOW_DATE,
           "Verified Official",evidence,"Institutional metadata and source links only; follow publisher terms.",stamp,stamp))
        point=by_id[cid]; osm_url=f"https://www.openstreetmap.org/{point['osm_type']}/{point['osm_id']}"
        rel_id=uuid.uuid5(uuid.NAMESPACE_URL,f"organization|{oid}|active_in|place|{cid}").hex
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
          (rel_id,"organization",oid,"active_in","place",cid,osm_url,
           "Official institutional source supports the profile and location; mapped point is an approximate cached OSM city reference.","Verified Official",stamp))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(7,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v8(conn: sqlite3.Connection) -> None:
    """Add representative, official research outputs connected to their publishers."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=8").fetchone():
        return
    stamp=utcnow()
    rows=[
      ("wri-citymetrics","CityMetrics","Interactive urban data dashboard","World Resources Institute · WRI Ross Center","2025-10-30",["urban climate risk","heat","flooding","air quality","equity"],"60 cities worldwide","Open interactive tool","https://www.wri.org/data/citymetrics","Verified Official","WRI describes CityMetrics as a dashboard for exploring city climate and equity data, mapped within cities and compared across cities. The page says its initial release covers 60 cities and can expand over time.","wri-ross-center"),
      ("lincoln-planning-polycrisis","Planning in a Polycrisis: Equitable Urban Strategies for a Changing Climate","Policy focus report","Lincoln Institute of Land Policy","2026-03",["climate planning","housing","urban equity","local government"],"Boston; Denver; Portland; Vancouver; Washington, DC","Official report page; publisher terms apply","https://www.lincolninst.edu/publications/land-lines-magazine/articles/lincoln-institute-releases-new-report-outlining-cities-tackle-housing-climate-economic-issues-concurrently/","Verified Official","The Lincoln Institute announcement describes a framework for cities addressing climate adaptation, housing affordability and economic inclusion together, drawing on interviews across five North American cities.","lincoln-institute-land-policy"),
      ("acc-rebuilt-cape-town","ReBuilt Cape Town Roadmap: Transformation Pathways Towards a Regenerative Built Environment","Urban research roadmap","African Centre for Cities with Bauhaus Earth","2025",["regenerative built environment","climate resilience","spatial justice","housing","circular materials"],"Cape Town and Western Cape, South Africa","Official research page; link to roadmap","https://www.africancentreforcities.net/rebuilt-cape-town-roadmap/","Verified Official","The African Centre for Cities describes a collaborative roadmap for regenerative construction and spatial justice, with pathways covering community-led construction, housing, circular materials and long-term capacity.","african-centre-cities"),
      ("clc-neighbourhood-centres","Urban Systems Studies: Neighbourhood Centres","Urban systems study","Centre for Liveable Cities","2025",["neighbourhood planning","community facilities","urban systems","Singapore"],"Singapore","Official publication catalogue; confirm edition terms","https://knowledgehub.clc.gov.sg/publications/2025-message-from-the-executive-director-clc/","Single-Source","CLC's 2025 executive director message identifies Neighbourhood Centres as a recent Urban Systems Study and describes it as a source of insight on community-centred urban planning.","centre-liveable-cities"),
      ("marron-urban-expansion-annual-2025","Urban Expansion Program Annual Letter 2025","Research programme annual letter","NYU Marron Institute of Urban Management","2025-12-12",["urban expansion","urban growth","land use","global city data"],"Global; urban growth programme","Official programme page","https://marroninstitute.nyu.edu/blog/urban-expansion-program-annual-letter-2025","Verified Official","NYU Marron reports progress on the Atlas of Urban Growth, a collaboration with WRI intended to map and provide metrics for cities with populations of at least 100,000 in 2020.","nyu-marron"),
      ("eth-fcl-global-book-2026","Future Cities Laboratory Global","Research book / programme synthesis","Singapore-ETH Centre · ETH Zurich","2026-08-26",["urban sustainability","urban design","interdisciplinary research","future cities"],"Global; research based in Singapore","Publisher announcement; book access varies","https://sec.ethz.ch/news-events.html","Verified Official","The Singapore-ETH Centre announced that the book summarises five years of interdisciplinary research and international collaboration at Future Cities Lab Global.","singapore-eth-fcl-global"),
      ("unhabitat-safe-inclusive-public-space-palestine","Design Guidelines for Safe and Inclusive Public Space in Palestine","Urban design guidelines","UN-Habitat","2025",["public space","inclusive design","gender responsive planning","accessibility","urban design"],"Palestine","Official publication page; publisher terms apply","https://unhabitat.org/design-guidelines-for-safe-and-inclusive-public-space-in-palestine","Single-Source","UN-Habitat describes a practical reference for local governments covering safe, inclusive and accessible public spaces, developed with the Ministry of Local Government under the HAYA Joint Programme.","un-habitat-urban-planning-branch"),
    ]
    for rid,title,kind,publisher,pubdate,themes,geog,access,url,verify,evidence,oid in rows:
        conn.execute("""INSERT OR IGNORE INTO atlas_research_outputs
          (research_id,title,output_type,publisher,publication_date,themes_json,geography,open_access_status,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (rid,title,kind,publisher,pubdate,json.dumps(themes),geog,access,url,pubdate,NOW_DATE,NOW_DATE,verify,evidence,
           "Metadata and source link only; check the publisher's page for access and reuse terms.",stamp,stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"research|{rid}|produced_by|organization|{oid}").hex,
           "research",rid,"produced_by","organization",oid,url,
           "Publisher page identifies this institution or its programme as producer, publisher, or source of the research output.",verify,stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"research|{rid}|publication-snapshot|{pubdate}").hex,"research",rid,
           "new_record","Institutional research output · "+pubdate,evidence,url,pubdate,stamp,verify))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(8,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v9(conn: sqlite3.Connection, base=None) -> None:
    """Add a small consultant-portfolio cohort with approximate sourced city pins."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=9").fetchone():
        return
    root=Path(base) if base else Path(__file__).resolve().parents[1]
    points=json.loads((root/"data"/"raw"/"research_lab_city_points.json").read_text(encoding="utf-8-sig"))
    by_id={row["id"]:row for row in points}; stamp=utcnow()
    for cid,name,cc in [("nagpur-in","Nagpur","IN"),("indore-in","Indore","IN")]:
        point=by_id[cid]; osm_url=f"https://www.openstreetmap.org/{point['osm_type']}/{point['osm_id']}"
        conn.execute("""INSERT OR IGNORE INTO atlas_places
          (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
           evidence_summary,license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (cid,name,"City", "india",cc,float(point["lat"]),float(point["lon"]),"City reference point · approximate (OpenStreetMap geocoder)",
           osm_url,None,NOW_DATE,NOW_DATE,"Single-Source",
           f"One-time cached Nominatim search for {point['query']}; city reference only, not a station, TOD zone or project boundary. OSM record: {point['display_name']}.",
           "© OpenStreetMap contributors; ODbL. Coordinates cached once; the app never geocodes at runtime.",stamp,stamp))
    orgs=[
      ("adb","Asian Development Bank","International development bank","International","https://www.adb.org/","The Arup source identifies the Asian Development Bank as the lead of technical assistance for the Nagpur and Indore TOD Zone Plans.","https://www.arup.com/news/arup-appointed-to-support-transit-oriented-development-tod-for-nagpur-and-indore-india/"),
      ("jtc-corporation","JTC Corporation","Public development agency","Singapore","https://www.jtc.gov.sg/","Arup identifies JTC Corporation as its collaborator/client for the Yishun Innovation District concept masterplan.","https://www.arup.com/en-us/projects/yishun-innovation-district/"),
      ("singapore-mnd","Ministry of National Development, Singapore","National government ministry","Singapore","https://www.mnd.gov.sg/","AECOM identifies Singapore's Ministry of National Development among the client authorities for its Marina Bay Master Plan work.","https://publications.aecom.com/social-infrastructure/projects/marina-bay-master-plan/"),
      ("singapore-ura","Urban Redevelopment Authority, Singapore","National planning authority","Singapore","https://www.ura.gov.sg/","AECOM identifies the Urban Redevelopment Authority among the client authorities and reports adoption of the Marina Bay master plan.","https://publications.aecom.com/social-infrastructure/projects/marina-bay-master-plan/"),
    ]
    for oid,name,kind,country,website,evidence,source in orgs:
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (oid,name,kind,country,website,json.dumps(["urban development","planning","infrastructure"]),source,None,
           NOW_DATE,NOW_DATE,"Company-Reported",evidence,"Profile attribution is based on the linked project source; see official institutional site for its remit.",stamp,stamp))
    projects=[
      ("arup-tod-nagpur","Transit-Oriented Development Zone Plans · Nagpur","Urban and regional planning","Transit-oriented development plan","nagpur-in","2026-04-22","https://www.arup.com/news/arup-appointed-to-support-transit-oriented-development-tod-for-nagpur-and-indore-india/","Arup reports its appointment to support Nagpur's TOD Zone Plan under an ADB-led technical-assistance programme for MoHUA. The source describes spatial analysis, land-use planning and urban-design guidance around priority corridors and stations. Current plan adoption or implementation status is not established by the announcement.",None),
      ("arup-tod-indore","Transit-Oriented Development Zone Plans · Indore","Urban and regional planning","Transit-oriented development plan","indore-in","2026-04-22","https://www.arup.com/news/arup-appointed-to-support-transit-oriented-development-tod-for-nagpur-and-indore-india/","Arup reports its appointment to support Indore's TOD Zone Plan under an ADB-led technical-assistance programme for MoHUA. The source describes spatial analysis, land-use planning and urban-design guidance around priority corridors and stations. Current plan adoption or implementation status is not established by the announcement.",None),
      ("arup-yishun-innovation-district","Yishun Innovation District · Concept Masterplan","Urban and regional planning","Innovation district concept masterplan","singapore",None,"https://www.arup.com/en-us/projects/yishun-innovation-district/","Arup reports that it collaborated with JTC Corporation on a concept masterplan for Singapore's Yishun Innovation District. Its page describes a 72-hectare brownfield site and proposals for integrated industry, academia, community, nature and sustainable transport; this is a company portfolio claim and does not establish current delivery status.","jtc-corporation"),
      ("aecom-marina-bay-master-plan","Marina Bay Master Plan","Urban and regional planning","Strategic city and waterfront master plan","singapore",None,"https://publications.aecom.com/social-infrastructure/projects/marina-bay-master-plan/","AECOM reports planning and sustainability work for Marina Bay and the Greater Southern Waterfront with Singapore's Ministry of National Development and URA. The company page says the work resulted in adoption of a new master plan; this profile records that portfolio attribution without independently auditing implementation.","singapore-ura"),
    ]
    for pid,title,sector,ptype,place,reported,url,evidence,partner in projects:
        place_row=conn.execute("SELECT geometry_precision,source_url FROM atlas_places WHERE place_id=?",(place,)).fetchone()
        delivery=["arup"] if pid.startswith("arup-") else ["aecom"]
        conn.execute("""INSERT OR IGNORE INTO atlas_projects
          (project_id,title,sector,project_type,place_id,status,client_organization_id,delivery_organizations_json,
           description,milestones_json,cost_amount,currency,cost_date,expected_completion_date,source_reported_date,
           date_accessed,last_checked_date,verification_status,evidence_summary,source_url,secondary_urls_json,
           license_or_reuse_terms,claim_type,location_precision,location_source_url,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (pid,title,sector,ptype,place,"Status Unclear",None,json.dumps(delivery),evidence,"[]",None,None,None,None,
           reported,NOW_DATE,NOW_DATE,"Company-Reported",evidence,url,"[]",
           "Company project metadata and link only; verify current project status with the client or public authority.",
           "Company-Reported","Approximate city/city-state reference only; project boundary and exact site geometry are not represented.",place_row["source_url"],stamp,stamp))
        rel_specs=[
          ("located_in","place",place,place_row["source_url"],"The project source names the city/city-state; the map shows an approximate place reference, not the project boundary."),
          ("delivered_by","organization",delivery[0],url,"The consultancy's own portfolio/news page describes its role; attribution is company-reported."),
        ]
        if partner:
            rel_specs.append(("client","organization",partner,url,"The linked company source names this client, partner, or public authority."))
        if pid.startswith("arup-tod-"):
            rel_specs.extend([
              ("program_led_by","organization","adb",url,"Arup's announcement says the technical-assistance programme is led by ADB."),
              ("programme_for","organization","mohua",url,"Arup's announcement says the technical-assistance programme is for India's Ministry of Housing and Urban Affairs."),
            ])
        if pid=="aecom-marina-bay-master-plan":
            rel_specs.append(("client","organization","singapore-mnd",url,"AECOM names Singapore's Ministry of National Development among its client authorities."))
        for relation,otype,oid,source,evidence_rel in rel_specs:
            rid=uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|{relation}|{otype}|{oid}").hex
            conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
              (rid,"project",pid,relation,otype,oid,source,evidence_rel,"Company-Reported",stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|source-snapshot|{reported or 'undated'}").hex,
           "project",pid,"new_record","Consultancy portfolio snapshot",evidence,url,reported,stamp,"Company-Reported"))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(9,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v10(conn: sqlite3.Connection, base=None) -> None:
    """Add a Bhutan city-planning case from the consultancy's project portfolio."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=10").fetchone():
        return
    root=Path(base) if base else Path(__file__).resolve().parents[1]
    point=next(r for r in json.loads((root/"data"/"raw"/"research_lab_city_points.json").read_text(encoding="utf-8-sig")) if r["id"]=="gelephu-bt")
    stamp=utcnow(); place_id="gelephu-bt"; source="https://www.arup.com/en-us/projects/gelephu-mindfulness-city-gmc/"
    osm_url=f"https://www.openstreetmap.org/{point['osm_type']}/{point['osm_id']}"
    conn.execute("""INSERT OR IGNORE INTO atlas_places
      (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
       source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
       evidence_summary,license_or_reuse_terms,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (place_id,"Gelephu","Town",None,"BT",float(point["lat"]),float(point["lon"]),"Town reference point · approximate (OpenStreetMap geocoder)",
       osm_url,None,NOW_DATE,NOW_DATE,"Single-Source",
       "One-time cached Nominatim search for Gelephu, Bhutan; the point is a town reference, not the new-city project boundary or a selected development site.",
       "© OpenStreetMap contributors; ODbL. Coordinates cached once; the app never geocodes at runtime.",stamp,stamp))
    conn.execute("""INSERT OR IGNORE INTO atlas_organizations
      (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
       source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
       license_or_reuse_terms,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      ("royal-government-bhutan","Royal Government of Bhutan","National government","Bhutan","https://www.gov.bt/",
       json.dumps(["national development","urban planning","infrastructure"]),source,None,NOW_DATE,NOW_DATE,
       "Company-Reported","Arup's portfolio page identifies the Royal Government of Bhutan as needing a concept masterplan for Gelephu Mindfulness City. The attribution is retained as a company-reported project relationship.",
       "Government profile link and attribution only; see the official site for current remit.",stamp,stamp))
    pid="arup-gelephu-mindfulness-city"
    evidence="Arup describes a concept masterplan for Gelephu Mindfulness City, requested by the Royal Government of Bhutan, integrating transport, energy, water, waste and digital infrastructure with sustainability and hazard planning. The portfolio source does not establish current adoption or delivery status."
    conn.execute("""INSERT OR IGNORE INTO atlas_projects
      (project_id,title,sector,project_type,place_id,status,client_organization_id,delivery_organizations_json,
       description,milestones_json,cost_amount,currency,cost_date,expected_completion_date,source_reported_date,
       date_accessed,last_checked_date,verification_status,evidence_summary,source_url,secondary_urls_json,
       license_or_reuse_terms,claim_type,location_precision,location_source_url,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (pid,"Gelephu Mindfulness City · Concept Masterplan","Urban and regional planning","New city concept masterplan",
       place_id,"Status Unclear",None,json.dumps(["arup"]),evidence,"[]",None,None,None,None,None,NOW_DATE,NOW_DATE,
       "Company-Reported",evidence,source,"[]","Company project metadata and link only; verify current status with the government source.",
       "Company-Reported","Approximate town reference only; project boundary and exact site geometry are not represented.",osm_url,stamp,stamp))
    for relation,otype,oid,link,detail in [
      ("located_in","place",place_id,osm_url,"The company page names Gelephu; the map shows an approximate town reference, not a project boundary."),
      ("delivered_by","organization","arup",source,"Arup's portfolio page describes its concept masterplanning and integrated infrastructure role."),
      ("client","organization","royal-government-bhutan",source,"Arup identifies the Royal Government of Bhutan as the client needing the concept masterplan."),
    ]:
        rid=uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|{relation}|{otype}|{oid}").hex
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
          (rid,"project",pid,relation,otype,oid,link,detail,"Company-Reported",stamp))
    conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
      (uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|source-snapshot|undated").hex,"project",pid,
       "new_record","Consultancy portfolio snapshot",evidence,source,None,stamp,"Company-Reported"))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(10,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v11(conn: sqlite3.Connection, base=None) -> None:
    """Add a newly announced regional spatial-planning commission in Uzbekistan."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=11").fetchone():
        return
    root=Path(base) if base else Path(__file__).resolve().parents[1]
    point=next(r for r in json.loads((root/"data"/"raw"/"research_lab_city_points.json").read_text(encoding="utf-8-sig")) if r["id"]=="tashkent-region-uz")
    stamp=utcnow(); place_id="tashkent-region-uz"; source="https://www.arup.com/en-us/news/arup-appointed-to-deliver-the-next-generation-of-spatial-plans-for-uzbekistans-tashkent-region/"
    osm_url=f"https://www.openstreetmap.org/{point['osm_type']}/{point['osm_id']}"
    conn.execute("""INSERT OR IGNORE INTO atlas_places
      (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
       source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
       evidence_summary,license_or_reuse_terms,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (place_id,"Tashkent Region","Administrative region",None,"UZ",float(point["lat"]),float(point["lon"]),
       "Administrative region reference point · approximate (OpenStreetMap geocoder)",osm_url,None,NOW_DATE,NOW_DATE,"Single-Source",
       "One-time cached Nominatim search for Tashkent Region. Marker is an approximate regional reference point; it does not show the boundaries or centroids of the four district plans.",
       "© OpenStreetMap contributors; ODbL. Coordinates cached once; the app never geocodes at runtime.",stamp,stamp))
    organizations=[
      ("uzbekistan-mef-piu","Uzbekistan Ministry of Economy and Finance · Project Implementation Unit","Government ministry / project implementation unit","Uzbekistan","https://gov.uz/en/imv","Arup states that the commission was awarded by the project implementation unit within Uzbekistan's Ministry of Economy and Finance.","Company-Reported"),
      ("world-bank","World Bank","International development institution","International","https://www.worldbank.org/","Arup states that the Tashkent region spatial-planning commission is funded by the World Bank.","Company-Reported"),
      ("aiib","Asian Infrastructure Investment Bank (AIIB)","International development bank","International","https://www.aiib.org/","Arup states that the Tashkent region spatial-planning commission is funded by the Asian Infrastructure Investment Bank.","Company-Reported"),
      ("iks-consulting","IKS Consulting","Planning consultancy and local delivery partner","Uzbekistan",None,"Arup identifies IKS Consulting as its local partner on the Tashkent region spatial-planning assignment.","Company-Reported"),
    ]
    for oid,name,kind,country,website,evidence,verify in organizations:
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (oid,name,kind,country,website,json.dumps(["regional planning","spatial planning","urban development"]),source,
           "2026-10-08",NOW_DATE,NOW_DATE,verify,evidence,"Project attribution follows the company announcement; confirm with the relevant institution for current administrative details.",stamp,stamp))
    pid="arup-tashkent-region-spatial-plans"
    evidence="Arup reports an October 2026 commission to prepare an integrated regional strategy, four district spatial plans and associated masterplans for Tashkent Region, working with IKS Consulting. The company says the commission was awarded by the Ministry's project implementation unit and funded by the World Bank and AIIB. Current delivery milestones are not stated."
    conn.execute("""INSERT OR IGNORE INTO atlas_projects
      (project_id,title,sector,project_type,place_id,status,client_organization_id,delivery_organizations_json,
       description,milestones_json,cost_amount,currency,cost_date,expected_completion_date,source_reported_date,
       date_accessed,last_checked_date,verification_status,evidence_summary,source_url,secondary_urls_json,
       license_or_reuse_terms,claim_type,location_precision,location_source_url,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (pid,"Tashkent Region · Integrated Spatial Strategy and District Plans","Urban and regional planning","Regional strategy and spatial plans",
       place_id,"Status Unclear",None,json.dumps(["arup","iks-consulting"]),evidence,"[]",None,None,None,None,"2026-10-08",
       NOW_DATE,NOW_DATE,"Company-Reported",evidence,source,"[]","Company project metadata and link only; delivery milestones and current progress need a direct update.",
       "Company-Reported","Approximate regional reference only; district plan extents and project boundaries are not represented.",osm_url,stamp,stamp))
    rels=[
      ("located_in","place",place_id,osm_url,"The commission covers Tashkent Region; the marker is a regional reference point, not the plan extents."),
      ("delivered_by","organization","arup",source,"Arup reports leading the assignment."),
      ("local_partner","organization","iks-consulting",source,"Arup identifies IKS Consulting as local partner."),
      ("commissioned_by","organization","uzbekistan-mef-piu",source,"Arup states that the commission was awarded by the ministry's project implementation unit."),
      ("funded_by","organization","world-bank",source,"Arup states that the World Bank funds the commission."),
      ("funded_by","organization","aiib",source,"Arup states that AIIB funds the commission."),
    ]
    for relation,otype,oid,link,detail in rels:
        rid=uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|{relation}|{otype}|{oid}").hex
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
          (rid,"project",pid,relation,otype,oid,link,detail,"Company-Reported",stamp))
    conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
      (uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|source-snapshot|2026-10-08").hex,"project",pid,
       "new_record","Arup spatial-planning commission · 8 Oct 2026",evidence,source,"2026-10-08",stamp,"Company-Reported"))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(11,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v12(conn: sqlite3.Connection, base=None) -> None:
    """Add two sourced city-redevelopment and green-network planning examples."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=12").fetchone():
        return
    root=Path(base) if base else Path(__file__).resolve().parents[1]
    by_id={r["id"]:r for r in json.loads((root/"data"/"raw"/"research_lab_city_points.json").read_text(encoding="utf-8-sig"))}
    stamp=utcnow()
    for cid,name,cc in [("makati-ph","Makati","PH"),("kuala-lumpur-my","Kuala Lumpur","MY")]:
        point=by_id[cid]; osm_url=f"https://www.openstreetmap.org/{point['osm_type']}/{point['osm_id']}"
        conn.execute("""INSERT OR IGNORE INTO atlas_places
          (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
           evidence_summary,license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (cid,name,"City",None,cc,float(point["lat"]),float(point["lon"]),"City reference point · approximate (OpenStreetMap geocoder)",
           osm_url,None,NOW_DATE,NOW_DATE,"Single-Source",f"One-time cached Nominatim search for {point['query']}; approximate city reference only, not a district plan boundary or project footprint. OSM record: {point['display_name']}.",
           "© OpenStreetMap contributors; ODbL. Coordinates cached once; the app never geocodes at runtime.",stamp,stamp))
    orgs=[
      ("ayala-land","Ayala Land","Property and urban development company","Philippines","https://www.ayalaland.com.ph/","Arup identifies Ayala Land as its client for the Makati CBD strategic framework masterplan."),
      ("think-city","Think City","Urban planning and placemaking organisation","Malaysia","https://thinkcity.com.my/","Arup identifies Think City as a client for the Kuala Lumpur Green Connector Network Guidebook."),
      ("dbkl","Kuala Lumpur City Hall (DBKL)","Municipal government","Malaysia","https://www.dbkl.gov.my/","Arup says it developed the Green Connector Network Guidebook in collaboration with DBKL and Think City."),
    ]
    source_by_id={"ayala-land":"https://www.arup.com/projects/makati-central-business-district-redevelopment/",
                  "think-city":"https://www.arup.com/en-us/projects/green-connector-network-guidebook/",
                  "dbkl":"https://www.arup.com/en-us/projects/green-connector-network-guidebook/"}
    for oid,name,kind,country,website,evidence in orgs:
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (oid,name,kind,country,website,json.dumps(["urban planning","urban design","place-making"]),source_by_id[oid],
           None,NOW_DATE,NOW_DATE,"Company-Reported",evidence,"Institution or client attribution follows the linked consultancy project page; see official institutional site for current remit.",stamp,stamp))
    projects=[
      ("arup-makati-cbd","Makati Central Business District Redevelopment","Urban and regional planning","Strategic framework masterplan","makati-ph","https://www.arup.com/projects/makati-central-business-district-redevelopment/","Ayala Land engaged Arup to develop a strategic framework masterplan for Makati CBD, covering land use, pedestrian-focused mobility, redevelopment and public realm. This is a consultancy portfolio claim; the source does not establish current implementation status.","ayala-land"),
      ("arup-kuala-lumpur-green-connectors","Kuala Lumpur Green Connector Network Guidebook","Urban and regional planning","Green network strategy and concept masterplan","kuala-lumpur-my","https://www.arup.com/en-us/projects/green-connector-network-guidebook/","Arup reports collaborating with Think City and Kuala Lumpur City Hall on a strategic concept masterplan for a 20 km² green connector network. The source describes walkable, shaded corridors; route geometry is not included in this record.","think-city"),
    ]
    for pid,title,sector,ptype,cid,url,evidence,client in projects:
        point=by_id[cid]; osm_url=f"https://www.openstreetmap.org/{point['osm_type']}/{point['osm_id']}"
        place=conn.execute("SELECT * FROM atlas_places WHERE place_id=?",(cid,)).fetchone()
        conn.execute("""INSERT OR IGNORE INTO atlas_projects
          (project_id,title,sector,project_type,place_id,status,client_organization_id,delivery_organizations_json,
           description,milestones_json,cost_amount,currency,cost_date,expected_completion_date,source_reported_date,
           date_accessed,last_checked_date,verification_status,evidence_summary,source_url,secondary_urls_json,
           license_or_reuse_terms,claim_type,location_precision,location_source_url,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (pid,title,sector,ptype,cid,"Status Unclear",None,json.dumps(["arup"]),evidence,"[]",None,None,None,None,None,
           NOW_DATE,NOW_DATE,"Company-Reported",evidence,url,"[]","Company project metadata and link only; verify current project status with the client or public authority.",
           "Company-Reported","Approximate city reference only; project boundary and exact site geometry are not represented.",osm_url,stamp,stamp))
        rels=[("located_in","place",cid,osm_url,"Project source names the city; map marker is an approximate city reference, not project geometry."),
              ("delivered_by","organization","arup",url,"Arup's own project page describes its project role."),
              ("client","organization",client,url,"Arup's project page identifies this client.")]
        if pid=="arup-kuala-lumpur-green-connectors":
            rels.append(("collaborated_with","organization","dbkl",url,"Arup says the work was developed in collaboration with Kuala Lumpur City Hall."))
        for relation,otype,oid,link,detail in rels:
            rid=uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|{relation}|{otype}|{oid}").hex
            conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
              (rid,"project",pid,relation,otype,oid,link,detail,"Company-Reported",stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|source-snapshot|undated").hex,"project",pid,
           "new_record","Consultancy portfolio snapshot",evidence,url,None,stamp,"Company-Reported"))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(12,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v13(conn: sqlite3.Connection, base=None) -> None:
    """Add AECOM and Arcadis urban masterplanning portfolio examples."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=13").fetchone():
        return
    root=Path(base) if base else Path(__file__).resolve().parents[1]
    by_id={r["id"]:r for r in json.loads((root/"data"/"raw"/"research_lab_city_points.json").read_text(encoding="utf-8-sig"))}
    stamp=utcnow()
    for cid,name,cc in [("new-clark-city-ph","New Clark City","PH"),("birmingham-uk","Birmingham","GB")]:
        point=by_id[cid]; osm_url=f"https://www.openstreetmap.org/{point['osm_type']}/{point['osm_id']}"
        precision=point.get("precision","City reference point · approximate")+" (OpenStreetMap geocoder)"
        conn.execute("""INSERT OR IGNORE INTO atlas_places
          (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
           evidence_summary,license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (cid,name,"City / new city",None,cc,float(point["lat"]),float(point["lon"]),precision,osm_url,None,NOW_DATE,NOW_DATE,
           "Single-Source",f"One-time cached Nominatim search for {point['query']}; approximate place reference only, not a project footprint. OSM record: {point['display_name']}.",
           "© OpenStreetMap contributors; ODbL. Coordinates cached once; the app never geocodes at runtime.",stamp,stamp))
    source_by_id={
      "bcda":"https://publications.aecom.com/social-infrastructure/projects/new-clark-city/",
      "birmingham-city-council":"https://www.arcadis.com/en/projects/europe/united-kingdom/digbeth-regeneration%2C-c-%2C-the-canal-corridor",
      "homes-england":"https://www.arcadis.com/en/projects/europe/united-kingdom/digbeth-regeneration%2C-c-%2C-the-canal-corridor",
    }
    orgs=[
      ("bcda","Bases Conversion and Development Authority (BCDA)","National development authority","Philippines","https://bcda.gov.ph/","AECOM identifies the Bases Conversion and Development Authority as its client for the New Clark City Master Plan."),
      ("birmingham-city-council","Birmingham City Council","Municipal government","United Kingdom","https://www.birmingham.gov.uk/","Arcadis says Birmingham City Council appointed it as lead consultant for the Digbeth regeneration framework masterplan."),
      ("homes-england","Homes England","National housing and regeneration agency","United Kingdom","https://www.gov.uk/government/organisations/homes-england","Arcadis says its Digbeth regeneration framework was developed with Birmingham City Council and Homes England."),
    ]
    for oid,name,kind,country,website,evidence in orgs:
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (oid,name,kind,country,website,json.dumps(["urban planning","development","infrastructure"]),source_by_id[oid],
           None,NOW_DATE,NOW_DATE,"Company-Reported",evidence,"Role attribution follows the linked consultancy portfolio page; check current authority status on its official website.",stamp,stamp))
    projects=[
      ("aecom-new-clark-city","New Clark City Master Plan","Urban and regional planning","New city master plan","new-clark-city-ph","https://publications.aecom.com/social-infrastructure/projects/new-clark-city/","AECOM describes a 9,450-hectare integrated new-city plan with 13 walkable neighborhoods, civic and science districts, and transit connections. The page names BCDA as client. Its legacy target dates do not establish present-day completion or delivery status.","bcda","aecom",None),
      ("arcadis-digbeth-regeneration","Digbeth Regeneration Framework Masterplan","Urban and regional planning","Urban regeneration framework masterplan","birmingham-uk","https://www.arcadis.com/en/projects/europe/united-kingdom/digbeth-regeneration%2C-c%2C-the-canal-corridor","Arcadis reports leading a regeneration framework masterplan for Birmingham's Digbeth area in collaboration with Birmingham City Council and Homes England. The source describes the framework and potential homes but does not establish the current implementation status.","birmingham-city-council","arcadis","homes-england"),
    ]
    for pid,title,sector,ptype,cid,url,evidence,client,consultant,partner in projects:
        point=by_id[cid]; osm_url=f"https://www.openstreetmap.org/{point['osm_type']}/{point['osm_id']}"
        conn.execute("""INSERT OR IGNORE INTO atlas_projects
          (project_id,title,sector,project_type,place_id,status,client_organization_id,delivery_organizations_json,
           description,milestones_json,cost_amount,currency,cost_date,expected_completion_date,source_reported_date,
           date_accessed,last_checked_date,verification_status,evidence_summary,source_url,secondary_urls_json,
           license_or_reuse_terms,claim_type,location_precision,location_source_url,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (pid,title,sector,ptype,cid,"Status Unclear",None,json.dumps([consultant]),evidence,"[]",None,None,None,None,None,
           NOW_DATE,NOW_DATE,"Company-Reported",evidence,url,"[]","Company project metadata and link only; verify current status with the client or public authority.",
           "Company-Reported","Approximate city/new-city reference only; project boundary and site geometry are not represented.",osm_url,stamp,stamp))
        rels=[("located_in","place",cid,osm_url,"Project source names the place; map marker is an approximate place reference, not project geometry."),
              ("delivered_by","organization",consultant,url,"The consultancy's own portfolio page describes its role."),
              ("client","organization",client,url,"The consultancy's own project page identifies the client.")]
        if partner:
            rels.append(("collaborated_with","organization",partner,url,"The consultancy's own project page identifies this partner."))
        for relation,otype,oid,link,detail in rels:
            rid=uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|{relation}|{otype}|{oid}").hex
            conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
              (rid,"project",pid,relation,otype,oid,link,detail,"Company-Reported",stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|source-snapshot|undated").hex,"project",pid,
           "new_record","Consultancy portfolio snapshot",evidence,url,None,stamp,"Company-Reported"))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(13,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v14(conn: sqlite3.Connection, base=None) -> None:
    """Add WSP's cited Fishermans Bend smart-city planning framework."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=14").fetchone():
        return
    root=Path(base) if base else Path(__file__).resolve().parents[1]
    point=next(r for r in json.loads((root/"data"/"raw"/"research_lab_city_points.json").read_text(encoding="utf-8-sig")) if r["id"]=="melbourne-au")
    stamp=utcnow(); place_id="melbourne-au"; source="https://www.wsp.com/en-us/projects/fishermans-bend-melbourne"
    osm_url=f"https://www.openstreetmap.org/{point['osm_type']}/{point['osm_id']}"
    conn.execute("""INSERT OR IGNORE INTO atlas_places
      (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
       source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
       evidence_summary,license_or_reuse_terms,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (place_id,"Melbourne","City",None,"AU",float(point["lat"]),float(point["lon"]),"City reference point · approximate (OpenStreetMap geocoder)",
       osm_url,None,NOW_DATE,NOW_DATE,"Single-Source","One-time cached Nominatim search for Melbourne, Victoria; city reference only, not the Fishermans Bend precinct boundary.",
       "© OpenStreetMap contributors; ODbL. Coordinates cached once; the app never geocodes at runtime.",stamp,stamp))
    conn.execute("""INSERT OR IGNORE INTO atlas_organizations
      (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
       source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
       license_or_reuse_terms,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      ("victorian-fishermans-bend-taskforce","Victorian State Government · Fishermans Bend Taskforce","State planning authority","Australia",
       "https://www.vic.gov.au/",json.dumps(["precinct planning","urban renewal","smart city","urban design"]),source,None,
       NOW_DATE,NOW_DATE,"Company-Reported","WSP identifies the Victorian State Government Fishermans Bend Taskforce as its client for the Smart City Framework.",
       "Project attribution follows the linked consultancy portfolio page; see the state government site for current remit.",stamp,stamp))
    pid="wsp-fishermans-bend-smart-city-framework"
    evidence="WSP reports developing a Smart City Framework with the Fishermans Bend Taskforce as part of the wider strategic framework for a five-precinct, approximately 491-hectare urban renewal area in Melbourne. The company page labels project status as Planning; this snapshot preserves that wording without implying a current construction stage. The map uses Melbourne's approximate city reference, not the precinct boundary."
    conn.execute("""INSERT OR IGNORE INTO atlas_projects
      (project_id,title,sector,project_type,place_id,status,client_organization_id,delivery_organizations_json,
       description,milestones_json,cost_amount,currency,cost_date,expected_completion_date,source_reported_date,
       date_accessed,last_checked_date,verification_status,evidence_summary,source_url,secondary_urls_json,
       license_or_reuse_terms,claim_type,location_precision,location_source_url,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (pid,"Fishermans Bend · Smart City Framework","Urban and regional planning","Precinct smart-city and urban renewal framework",
       place_id,"Status Unclear",None,json.dumps(["wsp"]),evidence,"[]",None,None,None,None,None,NOW_DATE,NOW_DATE,
       "Company-Reported",evidence,source,"[]","Company project metadata and link only; confirm current planning and delivery status with the state planning authority.",
       "Company-Reported","Approximate city reference only; the 491-hectare precinct geometry is not represented.",osm_url,stamp,stamp))
    for relation,otype,oid,link,detail in [
      ("located_in","place",place_id,osm_url,"WSP names Melbourne; the map marker is a city reference, not the precinct boundary."),
      ("delivered_by","organization","wsp",source,"WSP describes its role in developing the Smart City Framework."),
      ("client","organization","victorian-fishermans-bend-taskforce",source,"WSP names the Fishermans Bend Taskforce as its client."),
    ]:
        rid=uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|{relation}|{otype}|{oid}").hex
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
          (rid,"project",pid,relation,otype,oid,link,detail,"Company-Reported",stamp))
    conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
      (uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|source-snapshot|undated").hex,"project",pid,
       "new_record","WSP portfolio snapshot",evidence,source,None,stamp,"Company-Reported"))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(14,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v15(conn: sqlite3.Connection) -> None:
    """Add WSP's Greenwich Peninsula regeneration project with its named client."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=15").fetchone():
        return
    stamp=utcnow(); source="https://www.wsp.com/en-gb/projects/greenwich-peninsula-london"; place_id="london-uk"
    conn.execute("""INSERT OR IGNORE INTO atlas_organizations
      (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
       source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
       license_or_reuse_terms,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      ("knight-dragon","Knight Dragon Developments Ltd","Property developer","United Kingdom",
       "https://www.knightdragon.com/",json.dumps(["urban regeneration","mixed-use development","housing"]),source,
       None,NOW_DATE,NOW_DATE,"Company-Reported","WSP identifies Knight Dragon Developments Ltd as client for Greenwich Peninsula.",
       "Client attribution follows WSP's project page; confirm current project details with the client and public authorities.",stamp,stamp))
    pid="wsp-greenwich-peninsula"; evidence=("WSP describes Greenwich Peninsula as a large residential-led regeneration project in the Royal Borough of Greenwich. "
       "Its page lists Knight Dragon as client, reports the project as ongoing with estimated completion in 2040, and names public and transport collaborators. "
       "The Atlas uses an approximate London city reference, not the peninsula boundary or development parcels.")
    conn.execute("""INSERT OR IGNORE INTO atlas_projects
      (project_id,title,sector,project_type,place_id,status,client_organization_id,delivery_organizations_json,
       description,milestones_json,cost_amount,currency,cost_date,expected_completion_date,source_reported_date,
       date_accessed,last_checked_date,verification_status,evidence_summary,source_url,secondary_urls_json,
       license_or_reuse_terms,claim_type,location_precision,location_source_url,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (pid,"Greenwich Peninsula Regeneration","Urban and regional planning","Residential-led mixed-use regeneration",
       place_id,"Status Unclear","knight-dragon",json.dumps(["wsp"]),evidence,"[]",None,None,None,"2040",None,
       NOW_DATE,NOW_DATE,"Company-Reported",evidence,source,"[]",
       "Company project metadata and link only; verify current phasing and delivery with public authorities.",
       "Company-Reported","Approximate London city reference only; project boundary and parcel geometry are not represented.",
       "https://www.openstreetmap.org/relation/175342",stamp,stamp))
    for relation,otype,oid,link,detail in [
      ("located_in","place",place_id,"https://www.openstreetmap.org/relation/175342","WSP identifies the Royal Borough of Greenwich, London; this is a city reference, not project geometry."),
      ("delivered_by","organization","wsp",source,"WSP describes its transport masterplanning and environmental expertise on the project."),
      ("client","organization","knight-dragon",source,"WSP names Knight Dragon Developments Ltd as client.")]:
        rid=uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|{relation}|{otype}|{oid}").hex
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
          (rid,"project",pid,relation,otype,oid,link,detail,"Company-Reported",stamp))
    conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
      (uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|source-snapshot|2026-11-11").hex,"project",pid,
       "new_record","WSP project portfolio snapshot",evidence,source,None,stamp,"Company-Reported"))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(15,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v16(conn: sqlite3.Connection) -> None:
    """Expand the planning research atlas with five official research teams."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=16").fetchone():
        return
    stamp=utcnow()
    conn.execute("""INSERT OR IGNORE INTO atlas_places
      (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
       source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
       evidence_summary,license_or_reuse_terms,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      ("sydney-au","Sydney","City",None,"AU",-33.8698439,151.2082848,
       "City reference point · approximate (OpenStreetMap community coordinate)",
       "https://www.openstreetmap.org/relation/5750005",None,NOW_DATE,NOW_DATE,"Single-Source",
       "Approximate city reference coordinate from the OpenStreetMap Wiki page for Sydney; it is not an institution or project location.",
       "© OpenStreetMap contributors; ODbL. Coordinate is a cached city reference and is not queried at runtime.",stamp,stamp))
    centres=[
      ("nus-urban-analytics-lab","NUS Urban Analytics Lab","Urban research laboratory","Singapore",
       "https://ual.sg/",["urban informatics","geospatial data science","urban AI","digital twins","city analytics"],
       "singapore","https://ual.sg/about/",
       "NUS describes this multidisciplinary research group as working in urban data science, geospatial data, urban informatics and digital twins."),
      ("unsw-city-futures","UNSW City Futures Research Centre","Urban research centre","Australia",
       "https://www.unsw.edu.au/research/city-futures",["urban planning","housing","regional policy","urban analytics","equity"],
       "sydney-au","https://www.unsw.edu.au/research/city-futures/about-us",
       "UNSW describes City Futures as a public-interest research centre working on urban change, housing, planning, equity, resilience and governance."),
      ("rmit-centre-urban-research","RMIT Centre for Urban Research","Urban research centre","Australia",
       "https://www.rmit.edu.au/research/centres-collaborations/centre-for-urban-research",["urban planning","land and housing","healthy cities","climate action","spatial analysis"],
       "melbourne-au","https://www.rmit.edu.au/research/centres-collaborations/centre-for-urban-research",
       "RMIT describes an interdisciplinary centre spanning urban planning, policy, spatial analysis, healthy cities and climate action."),
      ("iitb-cuse","Centre for Urban Science and Engineering · IIT Bombay","Urban research centre","India",
       "https://www.iitb.ac.in/",["urban planning","urban informatics","housing","transport","urban policy"],
       "mumbai","https://www.iitb.ac.in/sites/www.iitb.ac.in/files/basicpagefile/Area%20of%20specialization.pdf",
       "IIT Bombay lists CUSE research specialisations including urban planning, urban informatics, mobility, governance, housing and resilience. The public profile uses the official institute source and an approximate Mumbai city marker."),
      ("ura-design-planning-lab","URA Design and Planning Lab","Government urban planning laboratory","Singapore",
       "https://www.ura.gov.sg/land-planning/planning-strategies/smart-planning/",["digital planning","urban design technology","geospatial planning","planning analytics"],
       "singapore","https://www.ura.gov.sg/land-planning/planning-strategies/smart-planning/",
       "Singapore URA identifies its Design and Planning Lab as leading digital planning and urban-design technology efforts and developing tools for planning challenges."),
    ]
    for oid,name,kind,country,website,sectors,cid,url,evidence in centres:
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (oid,name,kind,country,website,json.dumps(sectors),url,None,NOW_DATE,NOW_DATE,
           "Verified Official",evidence,"Institutional metadata and source links only; follow publisher terms.",stamp,stamp))
        place=conn.execute("SELECT source_url FROM atlas_places WHERE place_id=?",(cid,)).fetchone()
        if place:
            rel_id=uuid.uuid5(uuid.NAMESPACE_URL,f"organization|{oid}|active_in|place|{cid}").hex
            conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
              (rel_id,"organization",oid,"active_in","place",cid,place[0],
               "Institution source and city reference; the marker is approximate and not a campus coordinate.","Verified Official",stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"organization|{oid}|profile-snapshot|2026-11-11").hex,
           "organization",oid,"new_record","Research atlas profile added",evidence,url,None,stamp,"Verified Official"))
    outputs=[
      ("unsw-trustworthy-ai-planning","AI, cities and development assessment: developing trustworthy support tools","Ongoing research project","UNSW City Futures Research Centre",None,
       ["trustworthy AI","development assessment","planning support science","urban governance"],"Australia","Project page; research outputs to follow",
       "https://www.unsw.edu.au/research/city-futures/our-research/projects/ai-cities-and-development-assessment-developing-trustworthy-support-tools","Verified Official",
       "UNSW describes a 2025–2027 ARC Discovery project examining legal, technical and ethical requirements for trustworthy AI in urban development assessment. The record links to the project page; outputs are not copied.","unsw-city-futures"),
      ("rmit-australian-urban-observatory","Australian Urban Observatory","Interactive planning and liveability tool","RMIT Centre for Urban Research",None,
       ["urban liveability","health and wellbeing","spatial indicators","planning analytics"],"Australia · 21 largest cities","Official tool and source page; underlying indicators remain at source",
       "https://www.rmit.edu.au/about/our-values/sustainability/sustainable-development-goals/projects/australian-urban-observatory","Verified Official",
       "RMIT describes the Observatory as a digital liveability planning tool and reports 42 indicators across nine domains for Australia's 21 largest cities. The Atlas links to the source rather than reproducing the underlying measures.","rmit-centre-urban-research"),
      ("nus-urban-analytics-open-resources","Urban Analytics Lab · Open data and code","Research data and software collection","NUS Urban Analytics Lab",None,
       ["urban data science","GeoAI","3D city models","urban informatics","open science"],"Global research resources","Official lab resource index; check the licence on each item",
       "https://ual.sg/data-code/","Verified Official",
       "NUS Urban Analytics Lab lists public research datasets, software and related outputs. The collection page links to individual resources; each dataset or code licence should be checked separately.","nus-urban-analytics-lab"),
    ]
    for rid,title,kind,publisher,pubdate,themes,geog,access,url,verify,evidence,oid in outputs:
        conn.execute("""INSERT OR IGNORE INTO atlas_research_outputs
          (research_id,title,output_type,publisher,publication_date,themes_json,geography,open_access_status,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (rid,title,kind,publisher,pubdate,json.dumps(themes),geog,access,url,pubdate,NOW_DATE,NOW_DATE,verify,evidence,
           "Metadata and source link only; use the publisher's page for content and item-level reuse terms.",stamp,stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"research|{rid}|produced_by|organization|{oid}").hex,
           "research",rid,"produced_by","organization",oid,url,
           "Official research page identifies this centre as the responsible producer or development team.",verify,stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"research|{rid}|source-snapshot|2026-11-11").hex,"research",rid,
           "new_record","Research atlas output added",evidence,url,pubdate,stamp,verify))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(16,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v17(conn: sqlite3.Connection) -> None:
    """Ensure the newly introduced research teams have representative linked outputs."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=17").fetchone():
        return
    stamp=utcnow()
    rows=[
      ("unsw-trustworthy-ai-planning","AI, cities and development assessment: developing trustworthy support tools","Ongoing research project","UNSW City Futures Research Centre",None,
       ["trustworthy AI","development assessment","planning support science","urban governance"],"Australia","Project page; research outputs to follow",
       "https://www.unsw.edu.au/research/city-futures/our-research/projects/ai-cities-and-development-assessment-developing-trustworthy-support-tools","Verified Official",
       "UNSW describes a 2025–2027 ARC Discovery project examining legal, technical and ethical requirements for trustworthy AI in urban development assessment. The record links to the project page; outputs are not copied.","unsw-city-futures"),
      ("rmit-australian-urban-observatory","Australian Urban Observatory","Interactive planning and liveability tool","RMIT Centre for Urban Research",None,
       ["urban liveability","health and wellbeing","spatial indicators","planning analytics"],"Australia · 21 largest cities","Official tool and source page; underlying indicators remain at source",
       "https://www.rmit.edu.au/about/our-values/sustainability/sustainable-development-goals/projects/australian-urban-observatory","Verified Official",
       "RMIT describes the Observatory as a digital liveability planning tool and reports 42 indicators across nine domains for Australia's 21 largest cities. The Atlas links to the source rather than reproducing the underlying measures.","rmit-centre-urban-research"),
      ("nus-urban-analytics-open-resources","Urban Analytics Lab · Open data and code","Research data and software collection","NUS Urban Analytics Lab",None,
       ["urban data science","GeoAI","3D city models","urban informatics","open science"],"Global research resources","Official lab resource index; check the licence on each item",
       "https://ual.sg/data-code/","Verified Official",
       "NUS Urban Analytics Lab lists public research datasets, software and related outputs. The collection page links to individual resources; each dataset or code licence should be checked separately.","nus-urban-analytics-lab"),
    ]
    for rid,title,kind,publisher,pubdate,themes,geog,access,url,verify,evidence,oid in rows:
        conn.execute("""INSERT OR IGNORE INTO atlas_research_outputs
          (research_id,title,output_type,publisher,publication_date,themes_json,geography,open_access_status,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (rid,title,kind,publisher,pubdate,json.dumps(themes),geog,access,url,pubdate,NOW_DATE,NOW_DATE,verify,evidence,
           "Metadata and source link only; use the publisher's page for content and item-level reuse terms.",stamp,stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"research|{rid}|produced_by|organization|{oid}").hex,
           "research",rid,"produced_by","organization",oid,url,
           "Official research page identifies this centre as the responsible producer or development team.",verify,stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"research|{rid}|source-snapshot|2026-11-11").hex,"research",rid,
           "new_record","Research atlas output added",evidence,url,pubdate,stamp,verify))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(17,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v18(conn: sqlite3.Connection) -> None:
    """Broaden the consultancy directory with four planning-led global practices."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=18").fetchone():
        return
    stamp=utcnow()
    firms=[
      ("jacobs","Jacobs","Planning consultancy","International","https://www.jacobs.com/industries/cities-places",
       ["city planning","urban infrastructure","master planning","urban design","resilience"],
       "Jacobs describes integrated planning, infrastructure, master planning and urban design services through its Cities & Places practice."),
      ("mott-macdonald","Mott MacDonald","Planning and design consultancy","International","https://www.mottmac.com/en-us/markets-and-services/engineering/urban-planning-and-design/",
       ["urban planning","masterplanning","place economics","urban design","public realm","urban analytics"],
       "Mott MacDonald describes its Cities Studio as combining town planning, place economics, urban design and public-realm capabilities."),
      ("atkinsrealis","AtkinsRéalis","Planning, design and engineering consultancy","International","https://www.atkinsrealis.com/en/markets-and-services/services/engineering-and-design",
       ["urban planning","masterplanning","architecture","city design","urban development"],
       "AtkinsRéalis describes architecture and masterplanning practices operating across five continents and a people-focused approach to cities and places."),
      ("egis","Egis","Urban planning and infrastructure consultancy","International","https://www.egis-group.com/sectors/cities",
       ["urban planning","sustainable cities","urban regeneration","mobility","public space","mixed-use development"],
       "Egis describes consultancy, design and project-management services across urban development, sustainable city design, regeneration and mobility."),
    ]
    for oid,name,kind,country,url,sectors,evidence in firms:
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (oid,name,kind,country,url,json.dumps(sectors),url,None,NOW_DATE,NOW_DATE,
           "Company-Reported",evidence,"Company profile metadata and links only; verify each project claim against its own source.",stamp,stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"organization|{oid}|profile-snapshot|2026-11-11").hex,
           "organization",oid,"new_record","Consultancy profile added",evidence,url,None,stamp,"Company-Reported"))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(18,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v19(conn: sqlite3.Connection) -> None:
    """Add three internationally recognised urban research teams and linked work."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=19").fetchone():
        return
    stamp=utcnow()
    centres=[
      ("mit-city-form-lab","MIT City Form Lab","Urban planning and design research laboratory","United States",
       "https://cityform.mit.edu/",["urban design","pedestrian mobility","street networks","spatial analytics","land use and transport"],
       "cambridge-ma","https://cityform.mit.edu/",
       "MIT describes City Form Lab research on urban planning, mobility and urban design, with particular focus on pedestrian environments, spatial analysis and sustainable travel."),
      ("mit-senseable-city-lab","MIT Senseable City Lab","Urban technology and city-science research laboratory","United States",
       "https://senseable.mit.edu/",["urban informatics","city sensing","mobility","urban climate","digital urbanism"],
       "cambridge-ma","https://senseable.mit.edu/",
       "MIT describes Senseable City Lab as a transdisciplinary research initiative studying the interface between cities, people and technologies, with collaborations across disciplines and with cities."),
      ("ucl-urban-laboratory","UCL Urban Laboratory","Cross-disciplinary urban research centre","United Kingdom",
       "https://www.ucl.ac.uk/bartlett/urban-lab",["urban studies","urban design","planning","urban history","city policy"],
       "london-uk","https://www.ucl.ac.uk/bartlett/urban-lab/about",
       "UCL describes Urban Laboratory as a cross-disciplinary centre for urban thinking, teaching, research and practice, established in 2005 and working across urban debate and contemporary city challenges."),
    ]
    for oid,name,kind,country,website,sectors,place_id,url,evidence in centres:
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (oid,name,kind,country,website,json.dumps(sectors),url,None,NOW_DATE,NOW_DATE,
           "Verified Official",evidence,
           "Institutional profile metadata and source links only; check each publisher's reuse terms.",stamp,stamp))
        place=conn.execute("SELECT source_url FROM atlas_places WHERE place_id=?",(place_id,)).fetchone()
        if place:
            rel_id=uuid.uuid5(uuid.NAMESPACE_URL,f"organization|{oid}|active_in|place|{place_id}").hex
            conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
              (rel_id,"organization",oid,"active_in","place",place_id,place[0],
               "Approximate city reference only; the marker does not indicate a campus or building location.","Verified Official",stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"organization|{oid}|profile-snapshot-2026-11-11").hex,
           "organization",oid,"new_record","Research atlas profile added",evidence,url,None,stamp,"Verified Official"))

    outputs=[
      ("mit-city-form-nycwalks","NYCWalks: citywide pedestrian volumes for planning","Research dataset and planning model",
       "MIT City Form Lab","2026",["pedestrian planning","active mobility","street networks","transport safety","spatial equity"],"New York City",
       "The lab page links a downloadable citywide GeoJSON and Shapefile; check the paper citation and reuse terms on the source page.",
       "https://cityform.mit.edu/projects/nycwalks",
       "MIT City Form Lab presents a citywide pedestrian-volume model for New York and links a downloadable GeoJSON and Shapefile. The study discusses how foot-traffic and injury-risk patterns can inform pedestrian investment and planning."),
      ("mit-senseable-cooling-path","Cooling Path: shade-oriented walking routes in Dubai","Urban climate and pedestrian-routing research",
       "MIT Senseable City Lab","2025",["urban heat","pedestrian comfort","route choice","shade","urban climate adaptation"],"Dubai, United Arab Emirates",
       "Project page and publication link; follow the linked paper and source page for methods and reuse terms.",
       "https://senseable.mit.edu/cooling-path/",
       "Senseable City Lab describes a method comparing shortest walking routes with shade- and indoor-space-aware paths in Dubai. The project page reports the coolest path averaged 1.3% longer and 8.8% less sun exposure than the shortest path."),
    ]
    for rid,title,kind,publisher,pubdate,themes,geography,access,url,evidence in outputs:
        oid="mit-city-form-lab" if publisher=="MIT City Form Lab" else "mit-senseable-city-lab"
        conn.execute("""INSERT OR IGNORE INTO atlas_research_outputs
          (research_id,title,output_type,publisher,publication_date,themes_json,geography,open_access_status,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (rid,title,kind,publisher,pubdate,json.dumps(themes),geography,access,url,pubdate,NOW_DATE,NOW_DATE,
           "Verified Official",evidence,
           "Metadata and source link only; follow the source page for the publication, downloads and item-level reuse terms.",stamp,stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"research|{rid}|produced_by|organization|{oid}").hex,
           "research",rid,"produced_by","organization",oid,url,
           "The official project page identifies this lab as the research team.","Verified Official",stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"research|{rid}|source-snapshot-2026-11-11").hex,"research",rid,
           "new_record","Research atlas output added",evidence,url,pubdate,stamp,"Verified Official"))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(19,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v20(conn: sqlite3.Connection) -> None:
    """Add two source-backed planning projects and their approximate city references."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=20").fetchone():
        return
    stamp=utcnow()
    places=[
      ("istanbul-tr","Istanbul","City","TR",41.0098,28.9652,
       "https://wiki.openstreetmap.org/wiki/Istanbul",
       "OpenStreetMap Wiki lists this as an approximate city reference, not a project or municipal-office coordinate."),
      ("perth-au","Perth","City","AU",-31.9558964,115.8605801,
       "https://wiki.openstreetmap.org/wiki/Perth",
       "OpenStreetMap Wiki lists this as an approximate city reference, not a campus or project-site coordinate."),
    ]
    for pid,name,kind,country,lat,lon,url,evidence in places:
        conn.execute("""INSERT OR IGNORE INTO atlas_places
          (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
           evidence_summary,license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (pid,name,kind,None,country,lat,lon,"City reference point · approximate (OpenStreetMap community coordinate)",
           url,None,NOW_DATE,NOW_DATE,"Single-Source",evidence,
           "© OpenStreetMap contributors; ODbL. Cached city reference only; not queried at runtime.",stamp,stamp))

    clients=[
      ("istanbul-metropolitan-municipality","Istanbul Metropolitan Municipality","Municipal government","Türkiye",
       "https://www.ibb.istanbul/","https://www.arup.com/en-us/projects/participatory-urban-planning/",
       "Arup identifies Istanbul Metropolitan Municipality as the city authority involved in this participatory-planning work."),
      ("curtin-university","Curtin University","Public university","Australia",
       "https://www.curtin.edu.au/","https://aecom.com/projects/great-curtin-master-plan/",
       "AECOM describes Curtin as the client that selected the firm to develop Greater Curtin's master plan."),
    ]
    for oid,name,kind,country,website,url,evidence in clients:
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (oid,name,kind,country,website,json.dumps(["urban planning","city development"]),url,None,NOW_DATE,NOW_DATE,
           "Company-Reported",evidence,"Institutional profile metadata and link only; verify details with the organization.",stamp,stamp))

    projects=[
      ("arup-istanbul-participatory-planning","Istanbul Participatory Urban Planning Framework","Urban and regional planning",
       "Participatory planning framework","istanbul-tr","istanbul-metropolitan-municipality",["arup"],
       "Arup describes work with Istanbul Metropolitan Municipality under the Global Future Cities Programme Türkiye to develop a model for collective urban-planning decisions. Its project page says 67 municipal and external stakeholder groups were involved and describes a city framework and implementation plan. The Atlas records the consultancy's account; it does not assert current programme status.",
       "https://www.arup.com/en-us/projects/participatory-urban-planning/",
       "Approximate Istanbul city reference only; not the municipality, workshop venue, or project boundary."),
      ("aecom-greater-curtin-master-plan","Great Curtin Master Plan","Urban and regional planning",
       "University-district master plan","perth-au","curtin-university",["aecom"],
       "AECOM describes the Greater Curtin vision as transforming Curtin University's Bentley campus into a mixed-use community hub, with connected movement networks and integrated district infrastructure. The project page identifies Curtin as client and says the plan aligns with the Western Australian Government's strategic plan. The Atlas records a company-reported master-planning profile, not a current delivery-status claim.",
       "https://aecom.com/projects/great-curtin-master-plan/",
       "Approximate Perth city reference only; campus and master-plan boundary geometry are not represented."),
    ]
    for pid,title,sector,ptype,place,client,delivery,evidence,url,precision in projects:
        conn.execute("""INSERT OR IGNORE INTO atlas_projects
          (project_id,title,sector,project_type,place_id,status,client_organization_id,delivery_organizations_json,
           description,milestones_json,cost_amount,currency,cost_date,expected_completion_date,source_reported_date,
           date_accessed,last_checked_date,verification_status,evidence_summary,source_url,secondary_urls_json,
           license_or_reuse_terms,claim_type,location_precision,location_source_url,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (pid,title,sector,ptype,place,"Status Unclear",client,json.dumps(delivery),evidence,"[]",None,None,None,None,
           None,NOW_DATE,NOW_DATE,"Company-Reported",evidence,url,"[]",
           "Portfolio-source summary only; consult the named public authority or client for current status and implementation details.",
           "Company-Reported",precision,conn.execute("SELECT source_url FROM atlas_places WHERE place_id=?",(place,)).fetchone()[0],stamp,stamp))
        relations=[("located_in","place",place,"The source identifies the city; this cached marker is approximate and does not represent a project site."),
                   ("client","organization",client,"The consultancy source identifies this client."),
                   ("delivered_by","organization",delivery[0],"The project page identifies this consultancy as project team.")]
        for rel,otype,oid,detail in relations:
            rid=uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|{rel}|{otype}|{oid}").hex
            conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
              (rid,"project",pid,rel,otype,oid,url,detail,"Company-Reported",stamp))
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid5(uuid.NAMESPACE_URL,f"project|{pid}|source-snapshot-2026-11-11").hex,"project",pid,
           "new_record","Planning project profile added",evidence,url,None,stamp,"Company-Reported"))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(20,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v21(conn: sqlite3.Connection) -> None:
    """Add two carefully dated city-planning datasets from India's Smart Cities portal."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=21").fetchone():
        return
    stamp = utcnow()
    publisher_id = "org-smartcities-data-portal"
    publisher = "Smart Cities Mission Data Portal (MoHUA/NIC)"
    conn.execute("INSERT OR IGNORE INTO organisations VALUES (?,?,?,?,?,?)",
                 (publisher_id, publisher, publisher.casefold(), "Government data portal", "India",
                  "https://smartcities.data.gov.in/"))
    records = [
      {
        "id": "sc-bhubaneswar-buses-2019",
        "title": "Buses in Bhubaneswar · 2019",
        "description": ("The Smart Cities portal describes this CSV as a list of buses available in Bhubaneswar. "
                        "It is a 2019 snapshot, not a current fleet inventory; confirm the source page and data vintage before operational use."),
        "category": "Transport and mobility",
        "subcategory": "Public transport · bus fleet inventory",
        "geography": "Bhubaneswar, Odisha, India",
        "spatial": "City-wide; route or stop-level granularity is not stated on the resource page.",
        "temporal": "2019 snapshot; published 14 February 2019.",
        "format": "CSV (9 KB as shown on the source page when checked).",
        "access": "Official portal record with CSV download and API request controls; verify current availability at the source.",
        "license": "Record states release under NDSAP; the portal identifies Government Open Data License – India. Check the current source-page terms before reuse.",
        "frequency": "Not stated; historical 2019 snapshot.",
        "date": "2019-02-14",
        "url": "https://smartcities.data.gov.in/resources/buses-bhubaneswar-2019",
        "planning": "Transit fleet inventory discovery; do not infer current service, route coverage, frequency, or ridership.",
        "discipline": "Transport and mobility",
        "data_type": "Public transport inventory",
      },
      {
        "id": "sc-panaji-city-profile-2021",
        "title": "City Profile · Panaji · 2021",
        "description": ("The portal describes a CSV of city-profile indicators including area, population, rainfall, workforce participation, and households. "
                        "The profile is labelled 2021 and was published in 2022; it is a historical baseline, not a current estimate."),
        "category": "Settlements and demography",
        "subcategory": "City profile · baseline indicators",
        "geography": "Panaji, Goa, India",
        "spatial": "City-level; sub-city granularity is not stated on the resource page.",
        "temporal": "2021 profile; published 13 May 2022.",
        "format": "CSV (28 KB as shown on the source page when checked).",
        "access": "Official portal record with CSV download and API request controls; verify current availability at the source.",
        "license": "Record states release under NDSAP; the portal identifies Government Open Data License – India. Check the current source-page terms before reuse.",
        "frequency": "Not stated; profile labelled 2021.",
        "date": "2022-05-13",
        "url": "https://smartcities.data.gov.in/resources/city-profile-2021",
        "planning": "City baseline discovery for population, land area, rainfall, workforce, and household context; inspect definitions and source vintage before comparison.",
        "discipline": "Settlements and demography",
        "data_type": "City profile indicators",
      },
    ]
    for item in records:
        did = item["id"]
        extra = {"access_url": item["url"], "source_metadata_url": item["url"],
                 "source_reported_date": item["date"], "planning_relevance": item["planning"],
                 "source_snapshot_checked": NOW_DATE, "record_scope": "Curated metadata and source link; dataset file is not mirrored locally."}
        fields = [item["title"], item["description"], item["category"], item["subcategory"], publisher,
                  item["geography"], item["spatial"], item["temporal"], item["format"], item["access"],
                  item["license"], item["frequency"]]
        completeness = round(100 * sum(bool(v) for v in fields) / len(fields), 2)
        conn.execute("""INSERT OR IGNORE INTO datasets
          (dataset_id,title_original,title_normalised,description_original,category_original,subcategory_original,
           organisation_id,organisation_name_original,geography_original,spatial_resolution_original,
           temporal_coverage_original,format_original,accessibility_original,licence_original,update_frequency_original,
           additional_verified_attributes_json,completeness_score,verified_field_count,inferred_field_count,
           is_soft_deleted,created_at_iso,updated_at_iso,origin)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0,?,?,?)""",
          (did,item["title"],item["title"].casefold(),item["description"],item["category"],item["subcategory"],
           publisher_id,publisher,item["geography"],item["spatial"],item["temporal"],item["format"],item["access"],
           item["license"],item["frequency"],json.dumps(extra,ensure_ascii=False),completeness,11,1,stamp,stamp,"curated-atlas"))
        link_id = uuid.uuid5(uuid.NAMESPACE_URL, "dataset-source|" + did + "|" + item["url"]).hex
        conn.execute("INSERT OR IGNORE INTO resource_links VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                     (link_id,"dataset",did,item["url"],item["url"].rstrip("/"),item["title"],
                      "atlas_curated_official_resource",None,"NOT_YET_CHECKED",None,None))
        conn.execute("INSERT OR IGNORE INTO enrichment_link_classifications VALUES(?,?,?,?,?,?)",
                     (link_id,"Data Portal / Catalog","Verified from official resource page",
                      "atlas_curated_resource_v1",1.0,json.dumps(["smartcities.data.gov.in","CSV","portal resource"],ensure_ascii=False)))
        search_text = " ".join(str(v or "") for v in [item["title"],item["description"],item["category"],publisher,item["geography"],item["planning"]]).casefold()
        conn.execute("INSERT OR REPLACE INTO search_index VALUES(?,?,?)",("dataset",did,search_text))
        tokens = {(token,"dataset",did) for token in re.findall(r"[\w]+",search_text,flags=re.UNICODE) if len(token)>1}
        conn.executemany("INSERT OR IGNORE INTO search_tokens VALUES(?,?,?)",tokens)
        conn.execute("INSERT OR IGNORE INTO enrichment_dataset_attributes VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                     (did,item["discipline"],item["data_type"],item["geography"],"IN","City","Not stated",
                      "Historic snapshot","CSV","Portal download/API request","Verified from official resource page",
                      "atlas_curated_resource_v1",1.0,json.dumps(["official portal record",item["date"],item["planning"]],ensure_ascii=False)))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(21,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v22(conn: sqlite3.Connection) -> None:
    """Add an evidence-bearing store for project line and point geometry."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=22").fetchone():
        return
    stamp = utcnow()
    conn.execute("""CREATE TABLE IF NOT EXISTS atlas_project_geometries(
      geometry_id TEXT PRIMARY KEY, project_id TEXT NOT NULL,
      geometry_type TEXT NOT NULL CHECK(geometry_type IN ('Point','LineString','MultiLineString')),
      geometry_json TEXT NOT NULL, source_url TEXT NOT NULL,
      source_reported_date TEXT, date_accessed TEXT NOT NULL,
      verification_status TEXT NOT NULL, evidence_summary TEXT NOT NULL,
      license_or_reuse_terms TEXT, created_at TEXT NOT NULL,
      FOREIGN KEY(project_id) REFERENCES atlas_projects(project_id))""")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_atlas_project_geometries_project ON atlas_project_geometries(project_id)")
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(22,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v23(conn: sqlite3.Connection) -> None:
    """Remove raw OSM geocoder links from entity-facing source links.

    OSM still receives attribution in cached-location notes and reuse terms. The
    Atlas instead links project and institution relationships to their useful
    project or institutional pages; approximate city points do not get a false
    claim of official coordinate provenance.
    """
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=23").fetchone():
        return
    stamp = utcnow()
    osm = "(lower(COALESCE(source_url,'')) LIKE '%openstreetmap.org%' OR lower(COALESCE(source_url,'')) LIKE '%osm.org%')"

    # Project profiles retain their real project pages. Only the separate
    # coordinate lookup URL is removed; its uncertainty and ODbL attribution stay.
    conn.execute("""UPDATE atlas_projects SET location_source_url=NULL
      WHERE lower(COALESCE(location_source_url,'')) LIKE '%openstreetmap.org%'
         OR lower(COALESCE(location_source_url,'')) LIKE '%osm.org%'""")

    # Make connected-record source links useful: project -> project page and
    # organization -> institutional page. Other OSM-only relation links are
    # cleared because they are not evidence for the relationship itself.
    conn.execute(f"""UPDATE atlas_relations SET source_url=(
        SELECT p.source_url FROM atlas_projects p
        WHERE p.project_id=atlas_relations.from_id AND atlas_relations.from_type='project')
      WHERE {osm} AND from_type='project'""")
    conn.execute(f"""UPDATE atlas_relations SET source_url=COALESCE(
        (SELECT NULLIF(o.website_url,'') FROM atlas_organizations o
         WHERE o.organization_id=atlas_relations.from_id AND atlas_relations.from_type='organization'),
        (SELECT NULLIF(o.source_url,'') FROM atlas_organizations o
         WHERE o.organization_id=atlas_relations.from_id AND atlas_relations.from_type='organization'))
      WHERE {osm} AND from_type='organization'""")
    conn.execute(f"""UPDATE atlas_relations SET source_url=NULL
      WHERE {osm} AND from_type NOT IN ('project','organization')""")

    # The cached points remain, and their approximate precision, evidence note,
    # and OSM licence/attribution remain visible. No geocoder page is presented
    # as useful source evidence for the place itself.
    conn.execute("""UPDATE atlas_places SET source_url=NULL
      WHERE lower(COALESCE(source_url,'')) LIKE '%openstreetmap.org%'
         OR lower(COALESCE(source_url,'')) LIKE '%osm.org%'""")

    # Keep history/review records usable without exposing raw geocoder links.
    conn.execute("""UPDATE atlas_review_queue SET source_url=NULL
      WHERE lower(COALESCE(source_url,'')) LIKE '%openstreetmap.org%'
         OR lower(COALESCE(source_url,'')) LIKE '%osm.org%'""")
    conn.execute("""UPDATE atlas_update_events SET source_url=(
        SELECT p.source_url FROM atlas_projects p
        WHERE p.project_id=atlas_update_events.entity_id AND atlas_update_events.entity_type='project')
      WHERE entity_type='project' AND
       (lower(COALESCE(source_url,'')) LIKE '%openstreetmap.org%' OR lower(COALESCE(source_url,'')) LIKE '%osm.org%')""")
    conn.execute("""UPDATE atlas_field_history SET source_url=(
        SELECT p.source_url FROM atlas_projects p
        WHERE p.project_id=atlas_field_history.entity_id AND atlas_field_history.entity_type='project')
      WHERE entity_type='project' AND
       (lower(COALESCE(source_url,'')) LIKE '%openstreetmap.org%' OR lower(COALESCE(source_url,'')) LIKE '%osm.org%')""")

    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(23,?)", (stamp,))
    conn.commit()


def _upgrade_atlas_v24(conn: sqlite3.Connection) -> None:
    """Add the PMRDA Pune Metro Line 3 profile with dated progress evidence."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=24").fetchone():
        return
    stamp = utcnow()
    checked = stamp[:10]
    source = "https://www.pmrda.gov.in/en/pune-metro-line-3/maan-hinjawadi-shivajinagar-metro-line/"
    conn.execute("""INSERT OR IGNORE INTO atlas_places
      (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
       source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
       evidence_summary,license_or_reuse_terms,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      ("pune-in","Pune","City / municipality","india","IN",18.5204,73.8567,
       "City reference point · approximate; no project route geometry supplied",source,"2026-05-22",
       checked,checked,"Verified Official",
       "PMRDA identifies Pune Metro Line 3 as connecting Maan-Hinjawadi to Shivajinagar. This marker is an approximate city reference only; it does not show the alignment or a project-site coordinate.",
       "Cached city reference point only; © OpenStreetMap contributors, ODbL. The project source link opens PMRDA's official project page. No live geocoding is used.",stamp,stamp))

    conn.execute("""INSERT OR IGNORE INTO atlas_organizations
      (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
       source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
       license_or_reuse_terms,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      ("pmrda","Pune Metropolitan Region Development Authority (PMRDA)",
       "Metropolitan planning and development authority","India","https://www.pmrda.gov.in/en/home/",
       json.dumps(["regional planning","urban transport","metropolitan development"]),source,
       "2026-05-22",checked,checked,"Verified Official",
       "PMRDA's official project page identifies the authority as the project owner for Pune Metro Line 3.",
       "Institutional metadata and source links only; follow the authority's reuse terms.",stamp,stamp))

    conn.execute("""INSERT OR IGNORE INTO atlas_projects
      (project_id,title,sector,project_type,place_id,status,client_organization_id,
       delivery_organizations_json,description,milestones_json,cost_amount,currency,cost_date,
       expected_completion_date,source_reported_date,date_accessed,last_checked_date,
       verification_status,evidence_summary,source_url,secondary_urls_json,license_or_reuse_terms,
       claim_type,location_precision,location_source_url,created_at,updated_at)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      ("pmrda-pune-metro-line-3","Pune Metro Line 3 · Maan–Hinjawadi to Shivajinagar",
       "Urban Public Transport","Elevated metro · PPP / DBFOT","pune-in","Status Unclear","pmrda",
       json.dumps(["TRIL Urban Transport Pvt Ltd","Siemens Project Ventures GmbH"]),
       "PMRDA describes a 23.203 km elevated corridor with 23 stations under a PPP / DBFOT model. The authority lists a project cost of ₹8,313 crore and reports 94.58% physical progress and 97.40% financial progress as at end-January 2026. The live operational position was not confirmed from the reviewed page, so the lifecycle status is kept unclear. No route geometry is supplied in this record.",
       json.dumps([{"date":"2026-01-31","event":"PMRDA progress snapshot","detail":"94.58% physical progress and 97.40% financial progress, as reported by PMRDA for end-January 2026.","source_url":source}],ensure_ascii=False),
       8313,"INR crore","2026-01",None,"2026-05-22",checked,checked,"Verified Official",
       "PMRDA's official project page gives the route length, station count, PPP delivery model, total project cost, and a dated progress snapshot. The progress figures are historical to end-January 2026; current operational status needs re-checking.",
       source,"[]","Link and cite only; verify the authority's reuse terms before republishing.",
       "Official authority source","City reference only · approximate; no route geometry supplied",None,stamp,stamp))

    relation_specs = [
      ("project","pmrda-pune-metro-line-3","located_in","place","pune-in","The PMRDA source names the Maan-Hinjawadi–Shivajinagar project in the Pune metropolitan region."),
      ("project","pmrda-pune-metro-line-3","client","organization","pmrda","PMRDA identifies the authority as undertaking the project."),
    ]
    for ft,fid,rel,tt,tid,note in relation_specs:
        rid=uuid.uuid5(uuid.NAMESPACE_URL,f"{ft}|{fid}|{rel}|{tt}|{tid}").hex
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
                     (rid,ft,fid,rel,tt,tid,source,note,"Verified Official",stamp))
    event_id=uuid.uuid5(uuid.NAMESPACE_URL,"pmrda-pune-metro-line-3|progress|2026-01-31").hex
    conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
                 (event_id,"project","pmrda-pune-metro-line-3","evidence_update",
                  "PMRDA progress snapshot · January 2026",
                  "94.58% physical progress and 97.40% financial progress reported as at end-January 2026; not a live status feed.",
                  source,"2026-01-31",stamp,"Verified Official"))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(24,?)",(stamp,))
    conn.commit()


def _upgrade_atlas_v25(conn: sqlite3.Connection, base=None) -> None:
    """Give Indian project records useful sources and city-scale map references."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=25").fetchone():
        return
    root = Path(base) if base else Path(__file__).resolve().parents[1]
    manifest_path = root / "data" / "curated" / "india_project_link_and_location_refresh_20261114.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    stamp = manifest["last_checked"]
    paimana_url = manifest["paimana_reports_url"]

    # These are discovery-scale city references. Project geometry stays blank
    # unless an official source supplies a route or boundary geometry.
    for city in manifest["cities"]:
        existing = conn.execute("SELECT place_id FROM atlas_places WHERE place_id=?", (city["place_id"],)).fetchone()
        if existing:
            conn.execute("""UPDATE atlas_places SET name=?,place_type='City / municipality',
              parent_place_id=COALESCE(parent_place_id,'india'),country_code=?,geometry_precision=?,
              source_url=CASE WHEN lower(COALESCE(source_url,'')) LIKE '%openstreetmap.org%'
                OR lower(COALESCE(source_url,'')) LIKE '%osm.org%' THEN NULL ELSE source_url END,
              evidence_summary=CASE WHEN evidence_summary LIKE '%not a project location%' THEN evidence_summary
                ELSE evidence_summary || ' Approximate city reference only; not a project location or route geometry.' END,
              date_accessed=?,last_checked_date=?,updated_at=? WHERE place_id=?""",
              (city["name"],city["country_code"],manifest["location_precision"],stamp,stamp,utcnow(),city["place_id"]))
        else:
            conn.execute("""INSERT INTO atlas_places
              (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
               source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
               evidence_summary,license_or_reuse_terms,created_at,updated_at)
              VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
              (city["place_id"],city["name"],"City / municipality","india",city["country_code"],
               city["latitude"],city["longitude"],manifest["location_precision"],None,None,stamp,stamp,
               "Single-Source",manifest["location_note"],
               "Approximate city reference coordinates for discovery-scale mapping only; no project geometry is represented.",
               utcnow(),utcnow()))

    conn.execute("""UPDATE atlas_places SET name='Delhi',place_type='City / metropolitan area',
      geometry_precision=?,evidence_summary=CASE WHEN evidence_summary LIKE '%not a project location%'
        THEN evidence_summary ELSE evidence_summary || ' Approximate city reference only; not a project location or route geometry.' END,
      source_url=CASE WHEN lower(COALESCE(source_url,'')) LIKE '%openstreetmap.org%'
        OR lower(COALESCE(source_url,'')) LIKE '%osm.org%' THEN NULL ELSE source_url END,
      date_accessed=?,last_checked_date=?,updated_at=? WHERE place_id='delhi'""",
      (manifest["location_precision"],stamp,stamp,utcnow()))

    for project_id, item in manifest["projects"].items():
        project = conn.execute("SELECT evidence_summary,secondary_urls_json FROM atlas_projects WHERE project_id=?", (project_id,)).fetchone()
        if not project:
            continue
        source = item["source_url"]
        place_id = item.get("place_id")
        precision = manifest["location_precision"] if place_id else item.get(
            "location_note", "Unmapped · the published record does not identify a city or project location.")
        note = item.get("location_note", manifest["location_note"])
        evidence = project["evidence_summary"] or ""
        if note not in evidence:
            evidence = (evidence + " " + note).strip()
        try:
            extra_sources = json.loads(project["secondary_urls_json"] or "[]")
            if not isinstance(extra_sources, list):
                extra_sources = []
        except (TypeError, json.JSONDecodeError):
            extra_sources = []
        extra_sources = [entry for entry in extra_sources if isinstance(entry, dict)
                         and isinstance(entry.get("url"), str)
                         and "openstreetmap.org" not in entry["url"].lower()
                         and "osm.org" not in entry["url"].lower()]
        if project_id.startswith("paimana-") and not any(entry.get("url") == paimana_url for entry in extra_sources):
            extra_sources.append({
                "label": "MoSPI · monthly project reports · search ID " + project_id.removeprefix("paimana-"),
                "url": paimana_url,
                "context": manifest["paimana_context"],
            })
        conn.execute("""UPDATE atlas_projects SET place_id=?,source_url=?,secondary_urls_json=?,
          location_precision=?,location_source_url=NULL,evidence_summary=?,date_accessed=?,last_checked_date=?,
          verification_status='Verified Official',updated_at=? WHERE project_id=?""",
          (place_id,source,json.dumps(extra_sources,ensure_ascii=False),precision,evidence,stamp,stamp,utcnow(),project_id))

        conn.execute("UPDATE atlas_relations SET source_url=? WHERE from_type='project' AND from_id=?", (source,project_id))
        conn.execute("UPDATE atlas_update_events SET source_url=? WHERE entity_type='project' AND entity_id=?", (paimana_url,project_id))
        conn.execute("UPDATE atlas_field_history SET source_url=? WHERE entity_type='project' AND entity_id=?", (paimana_url,project_id))
        conn.execute("UPDATE atlas_review_queue SET source_url=? WHERE entity_type='project' AND entity_id=?", (source,project_id))

    # A geocoder record is not a valid project-geometry citation. Keep the
    # sourced project page attached if a legacy geometry row uses an OSM URL.
    conn.execute("""UPDATE atlas_project_geometries SET source_url=(
      SELECT p.source_url FROM atlas_projects p WHERE p.project_id=atlas_project_geometries.project_id)
      WHERE lower(COALESCE(source_url,'')) LIKE '%openstreetmap.org%'
         OR lower(COALESCE(source_url,'')) LIKE '%osm.org%'""")
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(25,?)", (utcnow(),))
    conn.commit()


def _upgrade_atlas_v26(conn: sqlite3.Connection, base=None) -> None:
    """Add a source-backed India planning cohort and university research centres."""
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=26").fetchone():
        return
    root = Path(base) if base else Path(__file__).resolve().parents[1]
    manifest = json.loads((root / "data" / "curated" / "india_planning_projects_and_research_labs_20261114.json").read_text(encoding="utf-8-sig"))
    stamp = utcnow()
    checked = manifest["last_checked"]

    for item in manifest.get("organizations", []):
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (item["id"],item["name"],item["type"],item.get("country"),item.get("website"),
           json.dumps(item.get("sectors",[]),ensure_ascii=False),item.get("source"),None,checked,checked,
           "Verified Official",item["evidence"],"Institutional metadata and source links; follow the institution's reuse terms.",stamp,stamp))
        place_id=item.get("place")
        if place_id and conn.execute("SELECT 1 FROM atlas_places WHERE place_id=?",(place_id,)).fetchone():
            relation_id=uuid.uuid5(uuid.NAMESPACE_URL,f"organization|{item['id']}|located_in|place|{place_id}").hex
            conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
              (relation_id,"organization",item["id"],"located_in","place",place_id,item.get("source"),
               "Institutional source identifies the institution's city; map location is city-scale only.","Verified Official",stamp))

    for item in manifest.get("projects", []):
        precision=item.get("location_precision","City reference only · approximate; no project geometry supplied")
        source=item["source_url"]
        conn.execute("""INSERT OR IGNORE INTO atlas_projects
          (project_id,title,sector,project_type,place_id,status,client_organization_id,delivery_organizations_json,
           description,milestones_json,cost_amount,currency,cost_date,expected_completion_date,source_reported_date,
           date_accessed,last_checked_date,verification_status,evidence_summary,source_url,secondary_urls_json,
           license_or_reuse_terms,claim_type,location_precision,location_source_url,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (item["id"],item["title"],item["sector"],item["project_type"],item.get("place_id"),item["status"],
           item.get("client_id"),json.dumps(item.get("delivery_organizations",[]),ensure_ascii=False),
           item["description"],json.dumps(item.get("milestones",[]),ensure_ascii=False),None,None,None,None,
           item.get("reported_date"),checked,checked,"Verified Official",item["evidence_summary"],source,
           json.dumps(item.get("secondary_urls",[]),ensure_ascii=False),
           "Link and cite only; verify the authority's reuse terms before republishing.","Official authority source",
           precision,None,stamp,stamp))
        if item.get("place_id") and conn.execute("SELECT 1 FROM atlas_places WHERE place_id=?",(item["place_id"],)).fetchone():
            rel=uuid.uuid5(uuid.NAMESPACE_URL,f"project|{item['id']}|located_in|place|{item['place_id']}").hex
            conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
              (rel,"project",item["id"],"located_in","place",item["place_id"],source,
               "The cited official plan or project page identifies this city; the point is an approximate city reference only.",
               "Verified Official",stamp))
        if item.get("client_id") and conn.execute("SELECT 1 FROM atlas_organizations WHERE organization_id=?",(item["client_id"],)).fetchone():
            rel=uuid.uuid5(uuid.NAMESPACE_URL,f"project|{item['id']}|client|organization|{item['client_id']}").hex
            conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
              (rel,"project",item["id"],"client","organization",item["client_id"],source,
               "The official source identifies the planning authority or municipal client.","Verified Official",stamp))
        event_id=uuid.uuid5(uuid.NAMESPACE_URL,f"{item['id']}|source-review|{checked}").hex
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (event_id,"project",item["id"],"new_record","Official planning source reviewed",item["evidence_summary"][:1500],
           source,item.get("reported_date"),stamp,"Verified Official"))

    for item in manifest.get("research_outputs", []):
        conn.execute("""INSERT OR IGNORE INTO atlas_research_outputs
          (research_id,title,output_type,publisher,publication_date,themes_json,geography,open_access_status,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (item["id"],item["title"],item["output_type"],item["publisher"],item.get("publication_date"),
           json.dumps(item.get("themes",[]),ensure_ascii=False),item.get("geography"),item.get("open_access_status"),
           item["source_url"],item.get("publication_date"),checked,checked,"Verified Official",
           item["evidence_summary"],"Link and cite only; check the publisher's reuse terms before republishing.",stamp,stamp))

    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(26,?)",(stamp,))
    conn.commit()


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def valid_url(value: str | None) -> bool:
    try:
        p = urlsplit((value or "").strip())
        return p.scheme in {"http", "https"} and bool(p.netloc)
    except Exception:
        return False


def valid_project_source_url(value: str | None) -> bool:
    """Project evidence links must lead to useful pages, never raw OSM records."""
    if not valid_url(value):
        return False
    try:
        host = urlsplit((value or "").strip()).hostname or ""
        return not (host.lower().endswith("openstreetmap.org") or host.lower().endswith("osm.org"))
    except Exception:
        return False


def _source_dates(date_accessed: str | None = None, last_checked: str | None = None):
    return date_accessed or NOW_DATE, last_checked or NOW_DATE


def ensure_atlas(conn: sqlite3.Connection, _base=None) -> None:
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS atlas_schema_migrations(
      version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS atlas_places(
      place_id TEXT PRIMARY KEY, name TEXT NOT NULL, place_type TEXT NOT NULL,
      parent_place_id TEXT, country_code TEXT, latitude REAL, longitude REAL,
      geometry_precision TEXT NOT NULL, source_url TEXT, source_reported_date TEXT,
      date_accessed TEXT NOT NULL, last_checked_date TEXT NOT NULL,
      verification_status TEXT NOT NULL, evidence_summary TEXT NOT NULL,
      license_or_reuse_terms TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS atlas_organizations(
      organization_id TEXT PRIMARY KEY, name TEXT NOT NULL, organization_type TEXT NOT NULL,
      country TEXT, website_url TEXT, sectors_json TEXT NOT NULL DEFAULT '[]',
      source_url TEXT, source_reported_date TEXT, date_accessed TEXT NOT NULL,
      last_checked_date TEXT NOT NULL, verification_status TEXT NOT NULL,
      evidence_summary TEXT NOT NULL, license_or_reuse_terms TEXT,
      created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS atlas_projects(
      project_id TEXT PRIMARY KEY, title TEXT NOT NULL, sector TEXT NOT NULL,
      project_type TEXT, place_id TEXT, status TEXT NOT NULL, client_organization_id TEXT,
      delivery_organizations_json TEXT NOT NULL DEFAULT '[]', description TEXT,
      milestones_json TEXT NOT NULL DEFAULT '[]', cost_amount REAL, currency TEXT,
      cost_date TEXT, expected_completion_date TEXT, source_reported_date TEXT,
      date_accessed TEXT NOT NULL, last_checked_date TEXT NOT NULL,
      verification_status TEXT NOT NULL, evidence_summary TEXT NOT NULL,
      source_url TEXT NOT NULL, secondary_urls_json TEXT NOT NULL DEFAULT '[]',
      license_or_reuse_terms TEXT, claim_type TEXT NOT NULL DEFAULT 'Official source',
      location_precision TEXT NOT NULL, location_source_url TEXT,
      created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS atlas_research_outputs(
      research_id TEXT PRIMARY KEY, title TEXT NOT NULL, output_type TEXT NOT NULL,
      publisher TEXT, publication_date TEXT, themes_json TEXT NOT NULL DEFAULT '[]',
      geography TEXT, open_access_status TEXT, source_url TEXT NOT NULL,
      source_reported_date TEXT, date_accessed TEXT NOT NULL,
      last_checked_date TEXT NOT NULL, verification_status TEXT NOT NULL,
      evidence_summary TEXT NOT NULL, license_or_reuse_terms TEXT,
      created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS atlas_relations(
      relation_id TEXT PRIMARY KEY, from_type TEXT NOT NULL, from_id TEXT NOT NULL,
      relation_type TEXT NOT NULL, to_type TEXT NOT NULL, to_id TEXT NOT NULL,
      source_url TEXT, evidence_summary TEXT NOT NULL,
      verification_status TEXT NOT NULL DEFAULT 'Single-Source',
      created_at TEXT NOT NULL,
      UNIQUE(from_type,from_id,relation_type,to_type,to_id));
    CREATE TABLE IF NOT EXISTS atlas_field_history(
      history_id TEXT PRIMARY KEY, entity_type TEXT NOT NULL, entity_id TEXT NOT NULL,
      field_name TEXT NOT NULL, old_value TEXT, new_value TEXT, changed_at TEXT NOT NULL,
      source_reported_date TEXT, source_url TEXT NOT NULL,
      verification_status TEXT NOT NULL, evidence_summary TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS atlas_review_queue(
      review_id TEXT PRIMARY KEY, entity_type TEXT NOT NULL, entity_id TEXT NOT NULL,
      title TEXT NOT NULL, reason TEXT NOT NULL, priority TEXT NOT NULL DEFAULT 'medium',
      status TEXT NOT NULL DEFAULT 'OPEN', details TEXT, source_url TEXT,
      created_at TEXT NOT NULL, last_checked_date TEXT NOT NULL,
      resolved_at TEXT, resolution_note TEXT);
    CREATE TABLE IF NOT EXISTS atlas_update_events(
      event_id TEXT PRIMARY KEY, entity_type TEXT NOT NULL, entity_id TEXT NOT NULL,
      event_type TEXT NOT NULL, title TEXT NOT NULL, detail TEXT,
      source_url TEXT, reported_date TEXT, created_at TEXT NOT NULL,
      verification_status TEXT NOT NULL);
    CREATE INDEX IF NOT EXISTS idx_atlas_projects_status ON atlas_projects(status,sector);
    CREATE INDEX IF NOT EXISTS idx_atlas_events_date ON atlas_update_events(reported_date DESC);
    CREATE INDEX IF NOT EXISTS idx_atlas_review_status ON atlas_review_queue(status,priority);
    CREATE INDEX IF NOT EXISTS idx_atlas_relations_target ON atlas_relations(to_type,to_id);
    """)
    if conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=1").fetchone():
        _upgrade_atlas_v2(conn, _base)
        _upgrade_atlas_v3(conn)
        _upgrade_atlas_v4(conn)
        _upgrade_atlas_v5(conn, _base)
        _upgrade_atlas_v6(conn)
        _upgrade_atlas_v7(conn, _base)
        _upgrade_atlas_v8(conn)
        _upgrade_atlas_v9(conn, _base)
        _upgrade_atlas_v10(conn, _base)
        _upgrade_atlas_v11(conn, _base)
        _upgrade_atlas_v12(conn, _base)
        _upgrade_atlas_v13(conn, _base)
        _upgrade_atlas_v14(conn, _base)
        _upgrade_atlas_v15(conn)
        _upgrade_atlas_v16(conn)
        _upgrade_atlas_v17(conn)
        _upgrade_atlas_v18(conn)
        _upgrade_atlas_v19(conn)
        _upgrade_atlas_v20(conn)
        _upgrade_atlas_v21(conn)
        _upgrade_atlas_v22(conn)
        _upgrade_atlas_v23(conn)
        _upgrade_atlas_v24(conn)
        _upgrade_atlas_v25(conn, _base)
        _upgrade_atlas_v26(conn, _base)
        return
    stamp = utcnow()

    places = [
      ("india", "India", "Country", None, "IN", 23.0, 78.0,
       "Country reference point · approximate", "https://wiki.openstreetmap.org/wiki/India", None,
       "OpenStreetMap community reference coordinate; country-level only, not a site location."),
      ("mumbai", "Mumbai", "City / municipality", "india", "IN", 19.03642, 72.85947,
       "City centroid · approximate", "https://wiki.openstreetmap.org/wiki/Mumbai", None,
       "OpenStreetMap community page lists a city reference coordinate. It is an approximate city point, not a project alignment."),
      ("delhi", "Delhi (NCT)", "State / union territory", "india", "IN", 28.6442, 77.0924,
       "Administrative-area reference point · approximate", "https://wiki.openstreetmap.org/wiki/Delhi", None,
       "OpenStreetMap community page lists an NCT reference coordinate. It is not a station or corridor location."),
      ("delhi-meerut-corridor", "Delhi–Ghaziabad–Meerut corridor", "Regional corridor", "india", "IN", None, None,
       "Regional corridor · geometry not supplied", "https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/", "2026-02-22",
       "NCRTC identifies the Delhi–Meerut corridor and opened sections; this source does not provide route geometry in the record."),
      ("meerut", "Meerut", "City / municipality", "india", "IN", None, None,
       "City only · no sourced coordinate", "https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/", "2026-02-22",
       "NCRTC identifies Meerut as the inauguration location; no city coordinate has been added."),
    ]
    for pid, name, typ, parent, cc, lat, lon, precision, url, reported, summary in places:
        a, b = _source_dates()
        conn.execute("""INSERT OR IGNORE INTO atlas_places
          (place_id,name,place_type,parent_place_id,country_code,latitude,longitude,geometry_precision,
           source_url,source_reported_date,date_accessed,last_checked_date,verification_status,
           evidence_summary,license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (pid,name,typ,parent,cc,lat,lon,precision,url,reported,a,b,"Single-Source",summary,
           "OpenStreetMap data: attribution required; Open Database Licence (ODbL).",stamp,stamp))

    organizations = [
      ("mcgm", "Municipal Corporation of Greater Mumbai (BMC)", "Municipal corporation", "India", "https://portal.mcgm.gov.in/", ["transport", "urban infrastructure"], "https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf", "BMC's 2025 Civic Diary identifies the Corporation as the project authority for the Mumbai Coastal Road Project (South)."),
      ("ncrtc", "National Capital Region Transport Corporation (NCRTC)", "Public infrastructure agency", "India", "https://ncrtc.in/", ["regional transport", "rapid transit", "metro"], "https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/", "NCRTC published the commissioning update for the Delhi–Meerut Namo Bharat corridor and Meerut Metro."),
      ("niti-aayog", "NITI Aayog", "National policy institution", "India", "https://www.niti.gov.in/", ["urban planning", "policy", "research"], "https://www.niti.gov.in/node/345", "The planning-capacity report is published by NITI Aayog."),
      ("tcpo", "Town and Country Planning Organisation (TCPO)", "Government planning department", "India", "https://tcpo.gov.in/", ["statutory planning", "regional planning"], "https://tcpo.gov.in/urban-and-regional-development-plans-formulation-and-implementation-urdpfi-guidelines", "TCPO hosts the URDPFI Guidelines page."),
      ("niua", "National Institute of Urban Affairs (NIUA)", "Urban research institute", "India", "https://niua.in/", ["urban research", "planning methods", "GIS"], "https://niua.in/intranet/sites/default/files/publications/SUDSC_GIS%20IP_Training%20Manual%20NIUA%20%282%29.pdf", "NIUA co-published the Integrated Urban Planning using GIS training manual with GIZ SUDSC II."),
      ("un-desa", "UN Department of Economic and Social Affairs (UN DESA)", "International research and statistics body", "International", "https://population.un.org/", ["urbanisation", "population", "comparative research"], "https://population.un.org/wup/downloads/", "UN DESA Population Division provides World Urbanization Prospects metadata and downloads."),
      ("l-and-t", "Larsen & Toubro Ltd.", "Contractor", "India", "https://www.larsentoubro.com/", ["transport infrastructure", "construction"], "https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf", "BMC's 2025 Civic Diary names L&T as contractor for two Mumbai Coastal Road packages."),
      ("hcc-hdc", "HCC / HDC joint venture", "Contractor", "India", None, ["transport infrastructure", "construction"], "https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf", "BMC's 2025 Civic Diary names the HCC/HDC joint venture for a Mumbai Coastal Road package."),
    ]
    for oid, name, typ, country, website, sectors, url, summary in organizations:
        a, b = _source_dates()
        conn.execute("""INSERT OR IGNORE INTO atlas_organizations
          (organization_id,name,organization_type,country,website_url,sectors_json,source_url,
           source_reported_date,date_accessed,last_checked_date,verification_status,evidence_summary,
           license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (oid,name,typ,country,website,json.dumps(sectors),url,None,a,b,"Verified Official",summary,
           "Institutional metadata only; follow the linked source's reuse terms.",stamp,stamp))

    projects = [
      ("namo-bharat-delhi-meerut", "Delhi–Ghaziabad–Meerut Namo Bharat corridor", "Transport", "Regional rapid transit", "delhi-meerut-corridor", "Completed", "ncrtc", [],
       "NCRTC reported inauguration of the balance sections on 22 February 2026. No route geometry or project cost is represented here.",
       [{"date":"2026-02-22","event":"Balance sections inaugurated","source_url":"https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/"}],
       None, None, None, None, "2026-02-22", "Verified Official", "NCRTC states that the balance sections from Sarai Kale Khan to New Ashok Nagar and Meerut South to Modipuram were inaugurated on 22 February 2026.",
       "https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/", "Verified Official", "Regional corridor · no route geometry supplied", None),
      ("meerut-metro", "Meerut Metro", "Transport", "Urban metro", "meerut", "Completed", "ncrtc", [],
       "NCRTC reports the Meerut Metro was inaugurated with the corridor's balance sections on 22 February 2026. Cost and station geometry are not included.",
       [{"date":"2026-02-22","event":"Service inaugurated","source_url":"https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/"}],
       None, None, None, None, "2026-02-22", "Verified Official", "NCRTC explicitly states that the Meerut Metro was inaugurated on 22 February 2026.",
       "https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/", "Verified Official", "City only · no sourced coordinate", None),
      ("mumbai-coastal-road-south", "Mumbai Coastal Road Project (South)", "Transport", "Coastal road and urban infrastructure", "mumbai", "Status Unclear", "mcgm", ["l-and-t","hcc-hdc"],
       "BMC's 2025 Civic Diary reports 92% completion, phasewise traffic openings, and work in progress. Because this is a 2025 snapshot, current completion status needs re-checking.",
       [{"date":"2024-03-11","event":"Southbound section opened to traffic","source_url":"https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf"},{"date":"2024-06-10","event":"Northbound section opened to traffic","source_url":"https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf"},{"date":"2025","event":"BMC diary reports 92% work completed and work in progress","source_url":"https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf"}],
       14333, "INR crore", "2025", None, "2025", "Verified Official", "BMC's 2025 Civic Diary gives a revised estimated total cost of about ₹14,333 crore, says work was in progress at 92% completion, and lists phased openings. The record keeps current status unclear because the source is historical.",
       "https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf", "Verified Official", "City/municipality · approximate centroid", "https://wiki.openstreetmap.org/wiki/Mumbai"),
    ]
    for (pid,title,sector,ptype,place,status,client,delivery,description,milestones,cost,currency,cost_date,expected,reported,verification,evidence,url,claim,precision,loc_url) in projects:
        a, b = _source_dates()
        conn.execute("""INSERT OR IGNORE INTO atlas_projects
          (project_id,title,sector,project_type,place_id,status,client_organization_id,
           delivery_organizations_json,description,milestones_json,cost_amount,currency,cost_date,
           expected_completion_date,source_reported_date,date_accessed,last_checked_date,
           verification_status,evidence_summary,source_url,secondary_urls_json,license_or_reuse_terms,
           claim_type,location_precision,location_source_url,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (pid,title,sector,ptype,place,status,client,json.dumps(delivery),description,json.dumps(milestones),
           cost,currency,cost_date,expected,reported,a,b,verification,evidence,url,"[]",
           "Link and cite only; verify report-specific terms before republishing.",claim,precision,loc_url,stamp,stamp))

    research = [
      ("niti-urban-planning-capacity-2021", "Reforms in Urban Planning Capacity in India", "Policy report", "NITI Aayog", "2021-09", ["planning institutions", "planning capacity"], "India", "Official landing page; full text access varies", "https://www.niti.gov.in/node/345", "2021-09", "NITI Aayog's official publication page identifies this report and its urban planning capacity scope."),
      ("urdpfi-guidelines-2014", "Urban and Regional Development Plans Formulation and Implementation (URDPFI) Guidelines", "Statutory planning guidance", "Town and Country Planning Organisation (MoHUA)", "2014", ["master plans", "regional planning", "land use"], "India", "Official landing page", "https://tcpo.gov.in/urban-and-regional-development-plans-formulation-and-implementation-urdpfi-guidelines", "2014", "TCPO hosts the URDPFI Guidelines entry; later circulars and local legal applicability require review."),
      ("niua-integrated-gis-manual-2024", "Training Manual on Integrated Urban Planning using Geographical Information Systems", "Training manual", "National Institute of Urban Affairs with GIZ SUDSC II", "2024-12", ["integrated urban planning", "GIS", "methods"], "India", "Official PDF link", "https://niua.in/intranet/sites/default/files/publications/SUDSC_GIS%20IP_Training%20Manual%20NIUA%20%282%29.pdf", "2024-12", "The linked NIUA manual is a planning and GIS training reference; this record stores metadata only."),
      ("ncrtc-annual-report-2024-25", "NCRTC Annual Report 2024–25", "Agency annual report", "National Capital Region Transport Corporation", "2025-10-13", ["regional transport", "project delivery", "operations"], "Delhi–Ghaziabad–Meerut", "Official PDF link", "https://ncrtc.in/wp-content/uploads/2025/10/NCRTC-Annual-Report-2024-25-English_compressed.pdf", "2025-10-13", "NCRTC's annual report records phased commissioning and the operational corridor length reported for 2024–25."),
      ("un-wup-2025", "World Urbanization Prospects 2025", "Open statistical series", "UN DESA Population Division", "2025", ["urbanisation", "population", "comparative methods"], "Global", "Official download portal; product-specific terms", "https://population.un.org/wup/downloads/", "2025", "UN DESA provides the 2025 edition's downloads and metadata; products have different definitions and coverage."),
    ]
    for rid,title,kind,publisher,pubdate,themes,geog,access,url,reported,summary in research:
        a, b = _source_dates()
        terms = "Metadata and links only; check the publisher's product-specific copyright or licence before reuse."
        if rid == "niua-integrated-gis-manual-2024":
            terms = "NIUA manual permits reference use and attributed quotation; check the PDF before redistributing it."
        verify = "Needs Review" if rid in {"niua-integrated-gis-manual-2024","ncrtc-annual-report-2024-25"} else "Single-Source"
        if rid == "niua-integrated-gis-manual-2024":
            summary = "The NIUA PDF URL returned HTTP 403 during this check. The title and publisher are retained from the existing source register, but full text, date, and reuse terms need manual confirmation."
        elif rid == "ncrtc-annual-report-2024-25":
            summary = "NCRTC's official search-indexed result names the 2024–25 annual report and reports 55 km operational by 2025; direct PDF retrieval timed out, so the document metadata and excerpt need manual re-check."
        conn.execute("""INSERT OR IGNORE INTO atlas_research_outputs
          (research_id,title,output_type,publisher,publication_date,themes_json,geography,
           open_access_status,source_url,source_reported_date,date_accessed,last_checked_date,
           verification_status,evidence_summary,license_or_reuse_terms,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (rid,title,kind,publisher,pubdate,json.dumps(themes),geog,access,url,reported,a,b,
           verify,summary,terms,stamp,stamp))

    rels = [
      ("project","namo-bharat-delhi-meerut","implemented_by","organization","ncrtc","https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/","NCRTC published the commissioning update."),
      ("project","namo-bharat-delhi-meerut","located_in","place","delhi-meerut-corridor","https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/","Official source names the Delhi–Meerut corridor."),
      ("project","meerut-metro","implemented_by","organization","ncrtc","https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/","NCRTC published the commissioning update."),
      ("project","meerut-metro","located_in","place","meerut","https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/","Official source identifies Meerut."),
      ("project","mumbai-coastal-road-south","client","organization","mcgm","https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf","BMC's 2025 Civic Diary describes the municipal project."),
      ("project","mumbai-coastal-road-south","contractor","organization","l-and-t","https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf","BMC's 2025 Civic Diary names the contractor for two packages."),
      ("project","mumbai-coastal-road-south","contractor","organization","hcc-hdc","https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf","BMC's 2025 Civic Diary names the joint venture for one package."),
      ("project","mumbai-coastal-road-south","located_in","place","mumbai","https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf","BMC source locates the project in South Mumbai."),
      ("research","niti-urban-planning-capacity-2021","published_by","organization","niti-aayog","https://www.niti.gov.in/node/345","Official publisher page."),
      ("research","urdpfi-guidelines-2014","published_by","organization","tcpo","https://tcpo.gov.in/urban-and-regional-development-plans-formulation-and-implementation-urdpfi-guidelines","Official TCPO page."),
      ("research","niua-integrated-gis-manual-2024","published_by","organization","niua","https://niua.in/intranet/sites/default/files/publications/SUDSC_GIS%20IP_Training%20Manual%20NIUA%20%282%29.pdf","Manual identifies NIUA and GIZ SUDSC II."),
      ("research","ncrtc-annual-report-2024-25","published_by","organization","ncrtc","https://ncrtc.in/wp-content/uploads/2025/10/NCRTC-Annual-Report-2024-25-English_compressed.pdf","Official agency annual report."),
      ("research","ncrtc-annual-report-2024-25","documents","project","namo-bharat-delhi-meerut","https://ncrtc.in/wp-content/uploads/2025/10/NCRTC-Annual-Report-2024-25-English_compressed.pdf","The report documents phased corridor operations."),
      ("research","un-wup-2025","published_by","organization","un-desa","https://population.un.org/wup/downloads/","Official UN DESA source."),
      ("organization","mcgm","active_in","place","mumbai","https://portal.mcgm.gov.in/","Municipal jurisdiction, city-level."),
      ("organization","ncrtc","active_in","place","delhi-meerut-corridor","https://ncrtc.in/","Agency mandate includes regional transport corridors; place scope is approximate."),
      ("organization","niti-aayog","active_in","place","india","https://www.niti.gov.in/","National policy institution."),
      ("organization","tcpo","active_in","place","india","https://tcpo.gov.in/","National planning department."),
      ("organization","niua","active_in","place","india","https://niua.in/","India-focused urban research and practice."),
      ("organization","un-desa","active_in","place","india","https://population.un.org/wup/downloads/","Global population and urbanisation series includes India; product-specific."),
      ("research","niti-urban-planning-capacity-2021","studies","place","india","https://www.niti.gov.in/node/345","Report scope is India."),
      ("research","urdpfi-guidelines-2014","applies_to","place","india","https://tcpo.gov.in/urban-and-regional-development-plans-formulation-and-implementation-urdpfi-guidelines","Guideline scope is India."),
      ("research","niua-integrated-gis-manual-2024","studies","place","india","https://niua.in/intranet/sites/default/files/publications/SUDSC_GIS%20IP_Training%20Manual%20NIUA%20%282%29.pdf","Training manual scope is India."),
      ("research","un-wup-2025","covers","place","india","https://population.un.org/wup/downloads/","Global series includes India; product-specific definitions apply."),
    ]
    for ft, fid, rel, tt, tid, url, summary in rels:
        conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
                     (uuid.uuid5(uuid.NAMESPACE_URL,f"{ft}|{fid}|{rel}|{tt}|{tid}").hex,ft,fid,rel,tt,tid,url,summary,"Verified Official",stamp))

    # Country-level catalogue links use only the catalogue's own geography and source URL.
    for row in conn.execute("SELECT dataset_id,title_original,geography_original,additional_verified_attributes_json FROM datasets WHERE is_soft_deleted=0 AND lower(geography_original) LIKE '%india%' ").fetchall():
        try:
            attrs = json.loads(row["additional_verified_attributes_json"] or "{}")
        except Exception:
            attrs = {}
        url = attrs.get("source_metadata_url") or attrs.get("access_url")
        if valid_url(url):
            rid = uuid.uuid5(uuid.NAMESPACE_URL,"dataset|"+row["dataset_id"]+"|india").hex
            conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",
                         (rid,"dataset",row["dataset_id"],"coverage_in","place","india",url,
                          "Catalogue geography field names India; coverage is product-specific and may be approximate.",
                          "Single-Source",stamp))

    event_rows = [
      ("namo-bharat-delhi-meerut","status_update","Balance sections inaugurated","NCRTC reports the balance corridor sections were inaugurated on 22 February 2026.","https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/","2026-02-22","Verified Official"),
      ("meerut-metro","status_update","Metro service inaugurated","NCRTC reports the Meerut Metro was inaugurated on 22 February 2026.","https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/","2026-02-22","Verified Official"),
      ("mumbai-coastal-road-south","evidence_update","BMC 2025 project snapshot","BMC's 2025 diary reports work in progress at 92% completion and phased openings; current status is not confirmed by this dated source.","https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf","2025","Verified Official"),
    ]
    for eid, etype, title, detail, url, reported, verify in event_rows:
        conn.execute("INSERT OR IGNORE INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
                     (uuid.uuid5(uuid.NAMESPACE_URL,f"seed|{eid}|{reported}|{title}").hex,"project",eid,etype,title,detail,url,reported,stamp,verify))
    for entity_type, entity_id, field, new, url, evidence, reported in [
      ("project","namo-bharat-delhi-meerut","status","Completed","https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/","NCRTC reported inauguration of balance sections.","2026-02-22"),
      ("project","meerut-metro","status","Completed","https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/","NCRTC reported inauguration of the service.","2026-02-22"),
      ("project","mumbai-coastal-road-south","status","Status Unclear","https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf","The 2025 diary says work was in progress; a current source is needed.","2025"),
      ("project","mumbai-coastal-road-south","cost_amount","14333","https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf","BMC reported an estimated total project cost of about INR 14,333 crore.","2025"),
    ]:
        hid=uuid.uuid5(uuid.NAMESPACE_URL,f"seed-history|{entity_id}|{field}").hex
        conn.execute("INSERT OR IGNORE INTO atlas_field_history VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                     (hid,entity_type,entity_id,field,None,new,stamp,reported,url,"Verified Official",evidence))

    reviews = [
      ("review-mumbai-status","project","mumbai-coastal-road-south","Re-check Mumbai Coastal Road status","Official evidence is a 2025 snapshot that reports 92% completion and work in progress. Find a current official status before changing the lifecycle label.","high","Update status from a current BMC source; preserve the 2025 snapshot in history.","https://crmapp.mcgm.gov.in/irj/go/km/docs/documents/HomePage%20Data/BMC%20Diary/BMC_English%20Diary_2025_Website.pdf"),
      ("review-corridor-geometry","project","namo-bharat-delhi-meerut","Route geometry not supplied","The official commissioning update establishes the corridor and event, but the stored source excerpt has no route geometry. Add a line only from a permitted authoritative geometry source.","medium","No corridor line is drawn until source geometry is attached.","https://ncrtc.in/honble-pm-inaugurated-balance-sections-of-namo-bharat-corridor-meerut-metro/"),
      ("review-mumbai-precision","place","mumbai","Check approximate city point","The map point comes from an OpenStreetMap community page and is labelled city-centroid approximate. Confirm or replace it with a permitted authoritative place geometry if needed.","low","The point is not a project alignment or exact site location.","https://wiki.openstreetmap.org/wiki/Mumbai"),
      ("review-niua-pdf","research","niua-integrated-gis-manual-2024","Re-check NIUA manual access and terms","The official PDF URL returned HTTP 403 during this check. Keep the record at Needs Review until its title, publication metadata, and reuse terms are confirmed from an accessible official page.","medium","No manual text or imagery was copied into the Atlas.","https://niua.in/intranet/sites/default/files/publications/SUDSC_GIS%20IP_Training%20Manual%20NIUA%20%282%29.pdf"),
      ("review-ncrtc-annual-report","research","ncrtc-annual-report-2024-25","Re-check NCRTC annual report PDF","The official PDF URL timed out when opened. The search-indexed result exposed an operational-length excerpt, but the document itself needs a manual check.","medium","The separate 22 February 2026 NCRTC commissioning update is directly accessible and backs the corridor completion record.","https://ncrtc.in/wp-content/uploads/2025/10/NCRTC-Annual-Report-2024-25-English_compressed.pdf"),
    ]
    for rid, typ, eid, title, reason, priority, details, url in reviews:
        a,b = _source_dates()
        conn.execute("INSERT OR IGNORE INTO atlas_review_queue VALUES(?,?,?,?,?,?,?,?,?,?,?,NULL,NULL)",
                     (rid,typ,eid,title,reason,priority,"OPEN",details,url,stamp,b))
    # Existing source-review items are surfaced in the same queue, without altering their status.
    row = conn.execute("SELECT source_id,title,landing_url,review_notes FROM planning_sources WHERE lower(title) LIKE '%survey of india%' LIMIT 1").fetchone()
    if row:
        a,b = _source_dates()
        conn.execute("INSERT OR IGNORE INTO atlas_review_queue VALUES(?,?,?,?,?,?,?,?,?,?,?,NULL,NULL)",
                     ("review-source-"+row["source_id"],"planning_source",row["source_id"],row["title"],
                      "Source record is already marked Needs user review; confirm current access and product reuse terms.",
                      "medium","OPEN",row["review_notes"] or "Review the official source page and product terms.",row["landing_url"],stamp,b))
    conn.execute("INSERT INTO atlas_schema_migrations(version,applied_at) VALUES(1,?)", (stamp,))
    conn.commit()
    _upgrade_atlas_v2(conn, _base)
    _upgrade_atlas_v3(conn)
    _upgrade_atlas_v4(conn)
    _upgrade_atlas_v5(conn, _base)
    _upgrade_atlas_v6(conn)
    _upgrade_atlas_v7(conn, _base)
    _upgrade_atlas_v8(conn)
    _upgrade_atlas_v9(conn, _base)
    _upgrade_atlas_v10(conn, _base)
    _upgrade_atlas_v11(conn, _base)
    _upgrade_atlas_v12(conn, _base)
    _upgrade_atlas_v13(conn, _base)
    _upgrade_atlas_v14(conn, _base)
    _upgrade_atlas_v15(conn)
    _upgrade_atlas_v16(conn)
    _upgrade_atlas_v17(conn)
    _upgrade_atlas_v18(conn)
    _upgrade_atlas_v19(conn)
    _upgrade_atlas_v20(conn)
    _upgrade_atlas_v21(conn)
    _upgrade_atlas_v22(conn)
    _upgrade_atlas_v23(conn)
    _upgrade_atlas_v24(conn)
    _upgrade_atlas_v25(conn, _base)
    _upgrade_atlas_v26(conn, _base)


def _rows(conn, sql, params=()):
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


PAIMANA_URL = "https://paimana-proj.mospi.gov.in/"
PAIMANA_REPORT_URL = "https://ipm.mospi.gov.in/Content/PDF/FlashReport_March_2026.pdf"


def _normal_header(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (value or "").casefold()).strip()


def _csv_number(value):
    raw = str(value or "").strip().replace(",", "").replace("₹", "").replace("Rs.", "")
    if not raw or raw in {"-", "—", "–", "na", "n/a"}:
        return None
    match = re.search(r"-?\d+(?:\.\d+)?", raw)
    return float(match.group(0)) if match else None


def _paimana_csv(csv_text: str):
    if len(csv_text.encode("utf-8")) > 5 * 1024 * 1024:
        raise ValueError("The CSV is larger than 5 MB.")
    sample = csv_text[:8192]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
    reader = csv.DictReader(io.StringIO(csv_text.lstrip("\ufeff")), dialect=dialect)
    if not reader.fieldnames:
        raise ValueError("The file needs a header row.")
    headers = {key:_normal_header(key) for key in reader.fieldnames if key}
    def column(*needles):
        for key, normalized in headers.items():
            if all(term in normalized for term in needles):
                return key
        return None
    sector_col = column("sector")
    count_col = column("project", "count")
    combined_cost_col = next((key for key, val in headers.items() if "original" in val and "revised" in val and "cost" in val), None)
    original_col = column("original", "cost")
    revised_col = column("revised", "cost")
    expenditure_col = column("expenditure")
    if not sector_col or not count_col:
        raise ValueError("I couldn't find the Sector Name and Project Count columns. Choose the PAIMANA “Sector-wise Distribution” CSV.")
    parsed=[]; skipped=0; errors=[]; seen=set()
    for line,row in enumerate(reader, start=2):
        sector=str(row.get(sector_col) or "").strip()
        if not sector:
            skipped += 1
            continue
        count=_csv_number(row.get(count_col))
        if count is None or count < 0:
            errors.append(f"Row {line}: project count is missing or invalid.")
            continue
        original=_csv_number(row.get(original_col)) if original_col else None
        revised=_csv_number(row.get(revised_col)) if revised_col else None
        if combined_cost_col:
            combined=str(row.get(combined_cost_col) or "").replace(",", "")
            values=re.findall(r"-?\d+(?:\.\d+)?",combined)
            if values:
                original=float(values[0])
                if len(values)>1: revised=float(values[1])
        expenditure=_csv_number(row.get(expenditure_col)) if expenditure_col else None
        key=sector.casefold()
        if key in seen:
            errors.append(f"Row {line}: “{sector}” appears more than once.")
            continue
        seen.add(key)
        parsed.append({"sector_name":sector[:200],"project_count":int(count),
          "original_cost":original,"revised_cost":revised,"expenditure":expenditure})
        if len(parsed)>100:
            raise ValueError("This file contains too many sector rows. Use the Sector-wise Distribution download.")
    if not parsed:
        raise ValueError("No sector rows with project counts were found in this file.")
    return parsed, skipped, errors


def _pulse_snapshot(conn: sqlite3.Connection):
    runs=_rows(conn,"""SELECT i.* FROM atlas_pulse_imports i
      WHERE i.imported_at=(SELECT MAX(j.imported_at) FROM atlas_pulse_imports j WHERE j.report_month=i.report_month)
      ORDER BY i.report_month DESC LIMIT 24""")
    latest=runs[0] if runs else None
    versions=_rows(conn,"SELECT import_id,report_month,source_url,file_name,file_sha256,sector_count,imported_at,imported_by FROM atlas_pulse_imports ORDER BY report_month DESC,imported_at DESC LIMIT 100")
    sectors=_rows(conn,"""SELECT r.* FROM atlas_pulse_sector_rows r
      JOIN atlas_pulse_imports i ON i.import_id=r.import_id
      WHERE i.import_id=? ORDER BY r.revised_cost DESC, r.project_count DESC""",(latest["import_id"],)) if latest else []
    history=[]
    for run in runs:
        series=_rows(conn,"SELECT sector_name,project_count,original_cost,revised_cost,expenditure FROM atlas_pulse_sector_rows WHERE import_id=? ORDER BY sector_name",(run["import_id"],))
        history.append({"report_month":run["report_month"],"sectors":series,
          "project_count_total":sum(int(r["project_count"] or 0) for r in series),
          "revised_cost_total":sum(float(r["revised_cost"] or r["original_cost"] or 0) for r in series),
          "expenditure_total":sum(float(r["expenditure"] or 0) for r in series)})
    return {"source_url":PAIMANA_URL,"report_url":latest["source_url"] if latest else PAIMANA_URL,
      "latest_month":latest["report_month"] if latest else None,"sectors":sectors,
      "latest_import":latest,"imports":runs,"versions":versions,"history":history,
      "project_count_total":sum(int(r["project_count"] or 0) for r in sectors),
      "original_cost_total":sum(float(r["original_cost"] or 0) for r in sectors),
      "revised_cost_total":sum(float(r["revised_cost"] or r["original_cost"] or 0) for r in sectors),
      "expenditure_total":sum(float(r["expenditure"] or 0) for r in sectors)}


def _relations(conn, entity_type: str, entity_id: str):
    rows = _rows(conn, """SELECT * FROM atlas_relations WHERE (from_type=? AND from_id=?) OR (to_type=? AND to_id=?)
                           ORDER BY relation_type""", (entity_type,entity_id,entity_type,entity_id))
    results=[]
    for r in rows:
        other_type, other_id = (r["to_type"],r["to_id"]) if r["from_type"]==entity_type and r["from_id"]==entity_id else (r["from_type"],r["from_id"])
        table,key,label = {
          "place":("atlas_places","place_id","name"), "organization":("atlas_organizations","organization_id","name"),
          "project":("atlas_projects","project_id","title"), "research":("atlas_research_outputs","research_id","title"),
          "dataset":("datasets","dataset_id","title_original"), "planning_source":("planning_sources","source_id","title")
        }.get(other_type,(None,None,None))
        name=other_id
        if table:
            item=conn.execute(f"SELECT {label} FROM {table} WHERE {key}=?",(other_id,)).fetchone()
            if item: name=item[0]
        results.append({**r,"other_type":other_type,"other_id":other_id,"other_name":name})
    return results


def api_get(conn: sqlite3.Connection, route: str, q) -> tuple[dict, int]:
    if route == "/api/atlas/refresh/status":
        import sys as _sys
        _pipe = str(Path(__file__).resolve().parents[1] / "pipeline")
        if _pipe not in _sys.path:
            _sys.path.insert(0, _pipe)
        from continuous_refresh import get_refresh_status
        return get_refresh_status(conn), 200
    if route == "/api/atlas/news":
        import sys as _sys
        _pipe = str(Path(__file__).resolve().parents[1] / "pipeline")
        if _pipe not in _sys.path:
            _sys.path.insert(0, _pipe)
        from continuous_refresh import get_news
        lim = int((q.get("limit", ["30"])[0] or "30"))
        qv = (q.get("q", [""])[0] or "").strip()
        return get_news(conn, limit=lim, q=qv), 200
    if route == "/api/atlas/infrastructure-pulse":
        return _pulse_snapshot(conn),200
    if route == "/api/atlas/summary":
        count=lambda table: conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        research_centres=conn.execute("SELECT count(*) FROM atlas_organizations WHERE lower(organization_type) LIKE '%research%' OR lower(organization_type) LIKE '%university%' OR lower(organization_type) LIKE '%planning school%' OR lower(organization_type) LIKE '%laborator%'").fetchone()[0]
        dataset_count=conn.execute("SELECT count(*) FROM datasets WHERE is_soft_deleted=0").fetchone()[0]
        route_count=conn.execute("SELECT count(*) FROM atlas_project_geometries WHERE geometry_type IN ('LineString','MultiLineString')").fetchone()[0]
        return ({"projects":count("atlas_projects"),"organizations":count("atlas_organizations"),
                "research":count("atlas_research_outputs"),"places":count("atlas_places"),
                "research_centres":research_centres,
                "datasets":conn.execute("SELECT count(*) FROM datasets WHERE is_soft_deleted=0").fetchone()[0],
                "dataset_place_links":conn.execute("SELECT count(*) FROM atlas_relations WHERE from_type='dataset'").fetchone()[0],
                "open_reviews":conn.execute("SELECT count(*) FROM atlas_review_queue WHERE status='OPEN'").fetchone()[0],
                "source_coverage":{"project_records":f"{count('atlas_projects')} curated source-backed profiles; coverage is partial and not comprehensive",
                   "research_records":f"{count('atlas_research_outputs')} source-linked outputs, tools and ongoing projects; metadata only",
                   "research_centres":f"{research_centres} curated international and India-focused research and planning-laboratory profiles; coverage is partial and not comprehensive",
                   "dataset_catalog":f"Existing catalog: {dataset_count:,} records; mixed India and global coverage; product geography varies",
                   "geometry":f"{route_count} source-backed project route line geometries; place references are approximate city locations; site polygons are not currently indexed"}},200)
    if route in ("/api/atlas/projects","/api/atlas/organizations","/api/atlas/research","/api/atlas/places"):
        qv=(q.get("q",[""])[0] or "").strip(); like="%"+qv+"%"
        if route.endswith("/projects"):
            where=[]; params=[]
            if qv: where.append("(p.title LIKE ? OR p.sector LIKE ? OR p.description LIKE ? OR pl.name LIKE ? OR co.name LIKE ? OR p.delivery_organizations_json LIKE ? OR EXISTS (SELECT 1 FROM atlas_relations r JOIN atlas_organizations ro ON ro.organization_id=r.to_id WHERE r.from_type='project' AND r.from_id=p.project_id AND r.to_type='organization' AND ro.name LIKE ?))"); params += [like]*7
            status=(q.get("status",[""])[0] or "").strip(); sector=(q.get("sector",[""])[0] or "").strip(); evidence=(q.get("evidence",[""])[0] or "").strip()
            precision=(q.get("precision",[""])[0] or "").strip(); country=(q.get("country",[""])[0] or "").strip()
            if status: where.append("p.status=?"); params.append(status)
            if sector: where.append("p.sector=?"); params.append(sector)
            if evidence: where.append("p.verification_status=?"); params.append(evidence)
            if precision == "mapped": where.append("pl.latitude IS NOT NULL AND pl.longitude IS NOT NULL AND lower(COALESCE(pl.place_type,''))<>'country'")
            elif precision == "unmapped": where.append("(pl.latitude IS NULL OR pl.longitude IS NULL OR lower(COALESCE(pl.place_type,''))='country')")
            if country: where.append("UPPER(COALESCE(pl.country_code,''))=UPPER(?)"); params.append(country)
            clause=" WHERE "+" AND ".join(where) if where else ""
            sql="""SELECT p.*,pl.name AS place_name,pl.latitude AS place_latitude,pl.longitude AS place_longitude,
                     pl.country_code AS place_country_code,pl.geometry_precision AS place_geometry_precision,
                     co.name AS client_name FROM atlas_projects p LEFT JOIN atlas_places pl ON pl.place_id=p.place_id
                     LEFT JOIN atlas_organizations co ON co.organization_id=p.client_organization_id"""+clause+" ORDER BY CASE p.status WHEN 'Under Construction' THEN 1 WHEN 'Tendered' THEN 2 WHEN 'Approved' THEN 3 WHEN 'Proposed' THEN 4 WHEN 'Completed' THEN 5 ELSE 6 END,p.title"
            items=_rows(conn,sql,params)
            for item in items:
                ids=json.loads(item.get("delivery_organizations_json") or "[]")
                if ids:
                    marks=",".join("?" for _ in ids)
                    item["delivery_organization_names"]=[r[0] for r in conn.execute(
                      f"SELECT name FROM atlas_organizations WHERE organization_id IN ({marks}) ORDER BY name",ids).fetchall()]
                else:
                    item["delivery_organization_names"]=[]
            return ({"items":items,"total":conn.execute("SELECT count(*) FROM atlas_projects").fetchone()[0],
                     "statuses":sorted(PROJECT_STATUSES),"sectors":[r[0] for r in conn.execute("SELECT DISTINCT sector FROM atlas_projects ORDER BY sector")],
                     "evidence_types":[r[0] for r in conn.execute("SELECT DISTINCT verification_status FROM atlas_projects WHERE verification_status IS NOT NULL AND verification_status<>'' ORDER BY verification_status")]},200)
        if route.endswith("/organizations"):
            sql="SELECT * FROM atlas_organizations WHERE name LIKE ? OR organization_type LIKE ? OR sectors_json LIKE ? ORDER BY name"
            return ({"items":_rows(conn,sql,(like,like,like))},200)
        if route.endswith("/research"):
            sql="SELECT * FROM atlas_research_outputs WHERE title LIKE ? OR publisher LIKE ? OR themes_json LIKE ? OR geography LIKE ? ORDER BY publication_date DESC,title"
            items=_rows(conn,sql,(like,like,like,like))
            for item in items:
                producer=conn.execute("""SELECT o.organization_id,o.name FROM atlas_relations r
                  JOIN atlas_organizations o ON o.organization_id=r.to_id
                  WHERE r.from_type='research' AND r.from_id=? AND r.relation_type='produced_by'
                  AND r.to_type='organization' ORDER BY o.name LIMIT 1""",(item["research_id"],)).fetchone()
                if producer:
                    item["producer_organization_id"],item["producer_organization_name"]=producer
            return ({"items":items},200)
        items=_rows(conn,"SELECT * FROM atlas_places WHERE name LIKE ? OR place_type LIKE ? ORDER BY CASE place_type WHEN 'Country' THEN 0 ELSE 1 END,name",(like,like))
        for item in items:
            item["project_count"]=conn.execute("SELECT count(*) FROM atlas_relations WHERE from_type='project' AND relation_type='located_in' AND to_type='place' AND to_id=?",(item["place_id"],)).fetchone()[0]
            item["dataset_count"]=conn.execute("SELECT count(*) FROM atlas_relations WHERE from_type='dataset' AND relation_type='coverage_in' AND to_id=?",(item["place_id"],)).fetchone()[0]
            item["research_count"]=conn.execute("SELECT count(*) FROM atlas_relations WHERE from_type='research' AND to_type='place' AND to_id=?",(item["place_id"],)).fetchone()[0] + conn.execute("SELECT count(*) FROM atlas_relations r JOIN atlas_organizations o ON o.organization_id=r.from_id WHERE r.from_type='organization' AND r.relation_type='active_in' AND r.to_type='place' AND r.to_id=? AND (lower(o.organization_type) LIKE '%research%' OR lower(o.organization_type) LIKE '%university%' OR lower(o.organization_type) LIKE '%planning school%' OR lower(o.organization_type) LIKE '%laborator%')",(item["place_id"],)).fetchone()[0]
        return ({"items":items},200)
    if route == "/api/atlas/map":
        features=[]
        places=_rows(conn,"SELECT * FROM atlas_places WHERE latitude IS NOT NULL AND longitude IS NOT NULL")
        for p in places:
            # Country centroids are useful in place profiles, but do not imply
            # project footprints. Exclude them from the map layer entirely.
            if (p.get("place_type") or "").lower() == "country" or "country" in (p.get("geometry_precision") or "").lower():
                continue
            rels=_relations(conn,"place",p["place_id"])
            layers=[]; projects=[]; organizations=[]; research=[]; datasets=[]
            for rel in rels:
                if rel["other_type"]=="project": projects.append(rel["other_id"])
                if rel["other_type"]=="organization": organizations.append(rel["other_id"])
                if rel["other_type"]=="research": research.append(rel["other_id"])
                if rel["other_type"]=="dataset": datasets.append(rel["other_id"])
            # Carry project team and client relationships through to the mapped city.
            # This lets a city marker expose the companies and agencies named in
            # project records without claiming that they have a local office there.
            for project_id in projects:
                organizations.extend(r[0] for r in conn.execute(
                    "SELECT to_id FROM atlas_relations WHERE from_type='project' AND from_id=? AND to_type='organization'",
                    (project_id,)).fetchall())
            organizations=sorted(set(organizations))
            research_orgs=[]
            for oid in organizations:
                org=conn.execute("SELECT organization_type FROM atlas_organizations WHERE organization_id=?",(oid,)).fetchone()
                if org and any(token in org[0].lower() for token in ("research","institute","university","planning school","laborator")):
                    research_orgs.append(oid)
            if projects: layers.append("projects")
            if organizations: layers.append("organizations")
            if research or research_orgs: layers.append("research")
            if datasets: layers.append("datasets")
            project_items=[]
            if projects:
                marks=",".join("?" for _ in projects)
                project_items=_rows(conn,f"SELECT project_id,title,sector,status,verification_status FROM atlas_projects WHERE project_id IN ({marks}) ORDER BY title",projects)
            features.append({"type":"place","id":p["place_id"],"name":p["name"],"country_code":p.get("country_code"),"latitude":p["latitude"],"longitude":p["longitude"],"precision":p["geometry_precision"],"source_url":p["source_url"],"layers":layers,"counts":{"projects":len(projects),"organizations":len(organizations),"research":len(set(research+research_orgs)),"datasets":len(datasets)},"project_items":project_items})
        # The inherited catalogue contains bounding-box text for many products.
        # Exclude global and very broad boxes; aggregate only narrower regions.
        # Each point is a reference centroid, not a geometry or verified footprint.
        bbox_re=re.compile(r"Catalog WGS84 bounding box\(es\):\s*(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)")
        clusters={}
        for row in conn.execute("SELECT dataset_id,title_original,geography_original FROM datasets WHERE is_soft_deleted=0"):
            for match in bbox_re.finditer(row["geography_original"] or ""):
                west,south,east,north=map(float,match.groups())
                width=east-west; height=north-south
                if not (0<width<=45 and 0<height<=30 and -90<=south<north<=90 and -180<=west<east<=180):
                    continue
                lon=(west+east)/2; lat=(south+north)/2
                key=(round(lon*2),round(lat*2))
                item=clusters.setdefault(key,{"longitude":[],"latitude":[],"records":{}})
                item["longitude"].append(lon); item["latitude"].append(lat)
                item["records"][row["dataset_id"]]=row["title_original"]
        for (gx,gy),item in sorted(clusters.items()):
            records=item["records"]
            cluster_id=f"catalog-extent-{gx}-{gy}"
            features.append({"type":"dataset_cluster","id":cluster_id,
              "name":f"Spatial data · {len(records)} records",
              "latitude":sum(item["latitude"])/len(item["latitude"]),
              "longitude":sum(item["longitude"])/len(item["longitude"]),
              "precision":"Approximate centroid from catalogue bounding boxes; bounds may overstate valid data coverage.",
              "layers":["datasets"],"counts":{"projects":0,"organizations":0,"research":0,"datasets":len(records)},
              "dataset_ids":sorted(records),"dataset_titles":[records[k] for k in sorted(records)]})
        routes=_rows(conn,"""SELECT g.geometry_id AS id,g.project_id,p.title AS name,g.geometry_type,
          g.geometry_json,g.source_url,g.source_reported_date,g.verification_status,
          g.evidence_summary,g.license_or_reuse_terms FROM atlas_project_geometries g
          JOIN atlas_projects p ON p.project_id=g.project_id
          WHERE g.geometry_type IN ('LineString','MultiLineString') ORDER BY p.title""")
        for route_feature in routes:
            try:
                route_feature["geometry"] = json.loads(route_feature.pop("geometry_json"))
            except (TypeError, json.JSONDecodeError):
                route_feature["geometry"] = None
        return ({"items":features,"routes":routes,"attribution":"Country boundaries: Natural Earth public domain. India outline: Survey of India generalized at 1:16 million; non-commercial use terms apply. Place references: OpenStreetMap contributors, ODbL. No tile service is loaded.","extent":"World view; approximate city references only; route lines are shown only when source geometry is recorded"},200)
    if route == "/api/atlas/changes":
        start=(q.get("from",[""])[0] or "").strip(); end=(q.get("to",[""])[0] or "").strip(); where=[]; params=[]
        if start: where.append("COALESCE(reported_date,'')>=?"); params.append(start)
        if end: where.append("COALESCE(reported_date,'')<=?"); params.append(end)
        clause=" WHERE "+" AND ".join(where) if where else ""
        rows=_rows(conn,"SELECT * FROM atlas_update_events"+clause+" ORDER BY reported_date DESC,created_at DESC",params)
        for item in rows:
            detail=api_detail(conn,item["entity_type"],item["entity_id"])
            item["entity_title"]=detail.get("title") or detail.get("name") or item["entity_id"]
            item["current_status"]=detail.get("status")
        return ({"items":rows,"range":{"from":start or None,"to":end or None}},200)
    if route == "/api/atlas/review":
        status=(q.get("status",["OPEN"])[0] or "OPEN").upper()
        return ({"items":_rows(conn,"SELECT * FROM atlas_review_queue WHERE status=? ORDER BY CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END,created_at",(status,))},200)
    if route == "/api/atlas/search":
        term=(q.get("q",[""])[0] or "").strip()
        if not term: return ({"items":[]},200)
        like="%"+term+"%"; items=[]
        for typ, sql, key, title, subtitle in [
          ("project","SELECT project_id,title,sector,status FROM atlas_projects WHERE title LIKE ? OR sector LIKE ? OR description LIKE ?","project_id","title","sector"),
          ("organization","SELECT organization_id,name,organization_type,organization_type AS status FROM atlas_organizations WHERE name LIKE ? OR organization_type LIKE ? OR sectors_json LIKE ?","organization_id","name","organization_type"),
          ("research","SELECT research_id,title,output_type,output_type AS status FROM atlas_research_outputs WHERE title LIKE ? OR publisher LIKE ? OR themes_json LIKE ?","research_id","title","output_type"),
          ("place","SELECT place_id,name,place_type,place_type AS status FROM atlas_places WHERE name LIKE ? OR place_type LIKE ? OR country_code LIKE ?","place_id","name","place_type")]:
            for row in _rows(conn,sql,(like,like,like)):
                items.append({"type":typ,"id":row[key],"title":row[title],"subtitle":row[subtitle]})
        for row in _rows(conn,"SELECT dataset_id,title_original,category_original,geography_original FROM datasets WHERE is_soft_deleted=0 AND (title_original LIKE ? OR description_original LIKE ? OR geography_original LIKE ?) LIMIT 20",(like,like,like)):
            items.append({"type":"dataset","id":row["dataset_id"],"title":row["title_original"],"subtitle":(row["category_original"] or "Spatial dataset")+" · "+(row["geography_original"] or "Geography not stated")})
        return ({"items":items[:100]},200)
    if route == "/api/atlas/detail":
        typ=(q.get("type",[""])[0] or "").strip(); eid=(q.get("id",[""])[0] or "").strip()
        item=api_detail(conn,typ,eid)
        return (item,200) if item else ({"error":"Record not found."},404)
    return ({"error":"Unknown Atlas route."},404)


def api_detail(conn: sqlite3.Connection, typ: str, eid: str):
    table,key={"project":("atlas_projects","project_id"),"organization":("atlas_organizations","organization_id"),"research":("atlas_research_outputs","research_id"),"place":("atlas_places","place_id"),"dataset":("datasets","dataset_id"),"planning_source":("planning_sources","source_id")}.get(typ,(None,None))
    if not table: return None
    row=conn.execute(f"SELECT * FROM {table} WHERE {key}=?",(eid,)).fetchone()
    if not row:return None
    item=dict(row)
    if typ=="dataset": item.update({"type":"dataset","title":item.get("title_original"),"source_url":None,"evidence_summary":"Existing catalogue record; inspect field provenance for source details."})
    elif typ=="planning_source": item.update({"type":"planning_source","name":item.get("title"),"source_url":item.get("landing_url"),"evidence_summary":item.get("review_notes") or item.get("limitations")})
    else:item["type"]=typ
    item["relations"]=_relations(conn,typ,eid)
    item["updates"]=_rows(conn,"SELECT * FROM atlas_update_events WHERE entity_type=? AND entity_id=? ORDER BY reported_date DESC",(typ,eid))
    item["history"]=_rows(conn,"SELECT * FROM atlas_field_history WHERE entity_type=? AND entity_id=? ORDER BY changed_at DESC",(typ,eid))
    item["review_items"]=_rows(conn,"SELECT * FROM atlas_review_queue WHERE entity_type=? AND entity_id=? ORDER BY created_at DESC",(typ,eid))
    return item


def handle_write(conn: sqlite3.Connection, route: str, method: str, body: dict) -> tuple[dict, int] | None:
    if not route.startswith("/api/atlas/"):
        return None
    if method == "POST" and route == "/api/atlas/refresh":
        import sys as _sys
        _pipe = str(Path(__file__).resolve().parents[1] / "pipeline")
        if _pipe not in _sys.path:
            _sys.path.insert(0, _pipe)
        from continuous_refresh import start_background_refresh
        db_file = conn.execute("PRAGMA database_list").fetchone()
        db_path = Path(db_file[2]) if db_file and db_file[2] else None
        respect = bool(body.get("auto"))
        return start_background_refresh(db_path=db_path, trigger=str(body.get("trigger") or "ui")[:30], respect_cooldown=respect), 202
    stamp=utcnow()
    if method=="POST" and route=="/api/atlas/geometries":
        project_id=str(body.get("project_id") or "").strip()
        project=conn.execute("SELECT project_id,title FROM atlas_projects WHERE project_id=?",(project_id,)).fetchone()
        if not project:return ({"error":"Choose a project from the list before adding its route."},404)
        url=str(body.get("source_url") or "").strip();evidence=str(body.get("evidence_summary") or "").strip()
        verification=str(body.get("verification_status") or "Single-Source")
        if not valid_project_source_url(url) or len(evidence)<12:return ({"error":"Add a useful official project or geometry source page and a short note explaining what it verifies. OpenStreetMap links cannot be used as project sources."},400)
        if verification not in VERIFY_STATUSES:return ({"error":"Choose a supported evidence status."},400)
        geometry=body.get("geometry")
        if isinstance(geometry,dict) and geometry.get("type")=="Feature":geometry=geometry.get("geometry")
        if not isinstance(geometry,dict) or geometry.get("type") not in {"LineString","MultiLineString"}:
            return ({"error":"Choose a GeoJSON route made of one or more LineString paths."},400)
        coordinates=geometry.get("coordinates")
        lines=[coordinates] if geometry["type"]=="LineString" else coordinates
        if not isinstance(lines,list) or not lines:return ({"error":"The route file has no line coordinates."},400)
        vertex_count=0
        try:
            for line in lines:
                if not isinstance(line,list) or len(line)<2:raise ValueError
                for point in line:
                    if not isinstance(point,list) or len(point)<2:raise ValueError
                    lon,lat=point[0],point[1]
                    if isinstance(lon,bool) or isinstance(lat,bool) or not isinstance(lon,(int,float)) or not isinstance(lat,(int,float)) or not math.isfinite(lon) or not math.isfinite(lat) or not(-180<=lon<=180 and -90<=lat<=90):raise ValueError
                    vertex_count+=1
                    if vertex_count>100000:return ({"error":"This route has more than 100,000 points. Simplify the source geometry and import it again."},413)
        except (TypeError,ValueError,IndexError):
            return ({"error":"Check the GeoJSON coordinates. Every route needs at least two longitude/latitude points within the world bounds."},400)
        geometry_json=json.dumps(geometry,separators=(",",":"),allow_nan=False)
        duplicate=conn.execute("SELECT geometry_id FROM atlas_project_geometries WHERE project_id=? AND source_url=? AND geometry_json=?",(project_id,url,geometry_json)).fetchone()
        if duplicate:return ({"geometry_id":duplicate[0],"already_exists":True},200)
        gid=uuid.uuid4().hex;reported=str(body.get("source_reported_date") or "").strip()[:40] or None
        conn.execute("""INSERT INTO atlas_project_geometries
          (geometry_id,project_id,geometry_type,geometry_json,source_url,source_reported_date,
           date_accessed,verification_status,evidence_summary,license_or_reuse_terms,created_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
          (gid,project_id,geometry["type"],geometry_json,url,reported,stamp[:10],verification,
           evidence[:3000],str(body.get("license_or_reuse_terms") or "Not stated; check the source page.")[:700],stamp))
        conn.execute("INSERT INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",
          (uuid.uuid4().hex,"project",project_id,"geometry_added","Sourced route geometry added",evidence[:1500],url,reported,stamp,verification))
        conn.commit()
        return ({"geometry_id":gid,"project_id":project_id,"vertices":vertex_count,"geometry_type":geometry["type"]},201)
    if method=="POST" and route in {"/api/atlas/pulse/preview","/api/atlas/pulse/import"}:
        report_month=str(body.get("report_month") or "").strip()
        if not re.fullmatch(r"20\d{2}-(0[1-9]|1[0-2])",report_month):
            return ({"error":"Choose the report month shown on the PAIMANA dashboard."},400)
        csv_text=str(body.get("csv_text") or "")
        try:
            rows,skipped,errors=_paimana_csv(csv_text)
        except (ValueError,csv.Error) as exc:
            return ({"error":str(exc)},400)
        digest=hashlib.sha256(csv_text.encode("utf-8-sig")).hexdigest()
        duplicate=conn.execute("SELECT import_id,imported_at FROM atlas_pulse_imports WHERE file_sha256=? AND report_month=?",(digest,report_month)).fetchone()
        if route.endswith("/preview"):
            previous=conn.execute("SELECT report_month,imported_at,sector_count FROM atlas_pulse_imports WHERE report_month=? ORDER BY imported_at DESC LIMIT 1",(report_month,)).fetchone()
            return ({"report_month":report_month,"rows":len(rows),"skipped":skipped,"errors":errors,
              "sample":rows[:5],"sha256":digest,"duplicate":dict(duplicate) if duplicate else None,
              "previous_month_import":dict(previous) if previous else None},200)
        if errors:
            return ({"error":"Fix the row issues before importing.","issues":errors},400)
        if duplicate:
            return ({"already_imported":True,"imported_at":duplicate["imported_at"],"sector_count":len(rows)},200)
        import_id="paimana-"+uuid.uuid4().hex[:20]
        conn.execute("INSERT INTO atlas_pulse_imports(import_id,report_month,source_url,file_name,file_sha256,sector_count,imported_at,imported_by) VALUES(?,?,?,?,?,?,?,?)",
          (import_id,report_month,PAIMANA_URL,str(body.get("file_name") or "PAIMANA sector CSV")[:240],digest,len(rows),stamp,"Local user"))
        for row in rows:
            conn.execute("INSERT INTO atlas_pulse_sector_rows VALUES(?,?,?,?,?,?)",(import_id,row["sector_name"],row["project_count"],row["original_cost"],row["revised_cost"],row["expenditure"]))
        conn.commit()
        return ({"import_id":import_id,"report_month":report_month,"sectors_imported":len(rows),
          "previous_month_version_preserved":bool(conn.execute("SELECT 1 FROM atlas_pulse_imports WHERE report_month=? AND import_id<>?",(report_month,import_id)).fetchone())},201)
    if method=="POST" and route=="/api/atlas/projects":
        title=str(body.get("title") or "").strip(); url=str(body.get("source_url") or "").strip(); evidence=str(body.get("evidence_summary") or "").strip()
        status=str(body.get("status") or "Status Unclear"); sector=str(body.get("sector") or "").strip()
        if not title or not sector or not valid_project_source_url(url) or len(evidence)<12:
            return ({"error":"Add a title, sector, useful project source page and short evidence summary. OpenStreetMap links cannot be used as project sources."},400)
        if status not in PROJECT_STATUSES:return ({"error":"Choose a supported lifecycle status."},400)
        pid="project-"+uuid.uuid4().hex[:16]; a,b=_source_dates(stamp[:10],stamp[:10])
        place_id=body.get("place_id") or None
        place=conn.execute("SELECT place_id FROM atlas_places WHERE place_id=?",(place_id,)).fetchone() if place_id else None
        if place_id and not place:return ({"error":"Choose an existing place or leave location unlinked."},400)
        verification="Single-Source"
        conn.execute("""INSERT INTO atlas_projects(project_id,title,sector,project_type,place_id,status,description,
          cost_amount,currency,cost_date,source_reported_date,date_accessed,last_checked_date,verification_status,
          evidence_summary,source_url,secondary_urls_json,license_or_reuse_terms,claim_type,location_precision,
          location_source_url,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (pid,title[:500],sector[:150],str(body.get("project_type") or "Planning / infrastructure project")[:200],place_id,status,
           str(body.get("description") or "")[:3000],None,None,None,str(body.get("source_reported_date") or "")[:40] or None,a,b,
           verification,evidence[:3000],url,"[]",str(body.get("license_or_reuse_terms") or "Not stated; follow the source page's reuse terms.")[:700],
           str(body.get("claim_type") or "Official source")[:100],"Place-level only; approximate" if place_id else "No mappable location",None,stamp,stamp))
        if place_id:
            conn.execute("INSERT OR IGNORE INTO atlas_relations VALUES(?,?,?,?,?,?,?,?,?,?)",(uuid.uuid4().hex,"project",pid,"located_in","place",place_id,url,"User linked this project to the selected place using the cited source.",verification,stamp))
        conn.execute("INSERT INTO atlas_field_history VALUES(?,?,?,?,?,?,?,?,?,?,?)",(uuid.uuid4().hex,"project",pid,"status",None,status,stamp,str(body.get("source_reported_date") or "") or None,url,verification,evidence[:3000]))
        conn.execute("INSERT INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",(uuid.uuid4().hex,"project",pid,"new_record","Project added",evidence[:1500],url,str(body.get("source_reported_date") or "") or None,stamp,verification))
        conn.commit(); return ({"project_id":pid,"created":True},201)
    m=re.fullmatch(r"/api/atlas/projects/([^/]+)/update",route)
    if method=="POST" and m:
        pid=m.group(1); row=conn.execute("SELECT * FROM atlas_projects WHERE project_id=?",(pid,)).fetchone()
        if not row:return ({"error":"Project not found."},404)
        url=str(body.get("source_url") or "").strip(); evidence=str(body.get("evidence_summary") or "").strip()
        if not valid_project_source_url(url) or len(evidence)<12:return ({"error":"A useful project source page and evidence summary are required for each update. OpenStreetMap links cannot be used as project sources."},400)
        verify=str(body.get("verification_status") or "Single-Source")
        if verify not in VERIFY_STATUSES:return ({"error":"Choose a supported verification status."},400)
        allowed={"status","cost_amount","currency","cost_date","expected_completion_date"}; changes={}
        for field in allowed:
            if field in body:
                value=body[field]
                if field=="status" and value not in PROJECT_STATUSES:return ({"error":"Choose a supported lifecycle status."},400)
                if field=="cost_amount" and value not in (None,""):
                    try:value=float(value)
                    except (ValueError,TypeError):return ({"error":"Cost must be a number or blank."},400)
                if value=="":value=None
                if str(row[field] or "")!=str(value or ""):changes[field]=value
        if not changes:return ({"error":"No fields changed."},400)
        for field,value in changes.items():
            conn.execute("INSERT INTO atlas_field_history VALUES(?,?,?,?,?,?,?,?,?,?,?)",(uuid.uuid4().hex,"project",pid,field,row[field],value,stamp,str(body.get("source_reported_date") or "") or None,url,verify,evidence[:3000]))
        sets=", ".join(f"{f}=?" for f in changes)+",source_url=?,source_reported_date=?,date_accessed=?,last_checked_date=?,verification_status=?,evidence_summary=?,updated_at=?"
        conn.execute(f"UPDATE atlas_projects SET {sets} WHERE project_id=?",tuple(changes.values())+(url,str(body.get("source_reported_date") or "") or None,stamp[:10],stamp[:10],verify,evidence[:3000],stamp,pid))
        field_label=", ".join(changes)
        event_type="status_transition" if "status" in changes else "field_update"
        event_title=(str(row["status"])+" → "+str(changes["status"])) if "status" in changes else "Project details updated"
        conn.execute("INSERT INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",(uuid.uuid4().hex,"project",pid,event_type,event_title,evidence[:1500],url,str(body.get("source_reported_date") or "") or None,stamp,verify))
        conn.commit(); return ({"project_id":pid,"updated_fields":list(changes)},200)
    m=re.fullmatch(r"/api/atlas/review/([^/]+)",route)
    if method=="POST" and m:
        rid=m.group(1); status=str(body.get("status") or "OPEN").upper(); note=str(body.get("note") or "").strip()[:2000]
        if status not in {"OPEN","RESOLVED"}:return ({"error":"Choose OPEN or RESOLVED."},400)
        row=conn.execute("SELECT * FROM atlas_review_queue WHERE review_id=?",(rid,)).fetchone()
        if not row:return ({"error":"Review item not found."},404)
        conn.execute("UPDATE atlas_review_queue SET status=?,last_checked_date=?,resolved_at=?,resolution_note=? WHERE review_id=?",
                     (status,stamp[:10],stamp if status=="RESOLVED" else None,note,rid))
        conn.execute("INSERT INTO atlas_update_events VALUES(?,?,?,?,?,?,?,?,?,?)",(uuid.uuid4().hex,row["entity_type"],row["entity_id"],"review_update","Review item "+status.lower(),note or row["reason"],row["source_url"],stamp[:10],stamp,"Single-Source"))
        conn.commit(); return ({"review_id":rid,"status":status},200)
    return ({"error":"Unknown Atlas write route."},404)
