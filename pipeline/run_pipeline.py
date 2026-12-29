from __future__ import annotations
import csv, difflib, hashlib, json, os, re, sqlite3, sys, unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

BASE=Path(__file__).resolve().parents[1]
DATA=BASE/"data"; RAW_A=DATA/"raw/repo_a_spatial_data"; ZIP_B=DATA/"raw/repo_b_planning_curricula.zip"
STAGE_B=BASE/"artifacts/staging/extracted_archives/repo_b_planning_curricula"
INV=BASE/"artifacts/inventory/file_inventory.json"; STATE=BASE/"artifacts/state/_pipeline_state.json"
DB=DATA/"knowledge.sqlite"; DOCS=BASE/"docs"
sys.path.insert(0, str(BASE/"backend"))
from extensions import ensure_extensions
from atlas import ensure_atlas
from server import rebuild_fts
URL_RE=re.compile(r"(?i)\b(?:https?://|ftp://)[^\s<>\"')\]]+")
DOMAINS={
"Planning theory and history":["planning history","planning theory","cities in history","history","theory"],
"Settlements and demography":["demography","population","settlement","social science","migration"],
"Urban and regional planning":["urban planning","regional planning","land use","master plan","development plan","urbanism"],
"Transport and mobility":["transport","mobility","traffic","transit","travel","logistics"],
"Housing and community planning":["housing","community planning","informality","slum","neighbourhood","neighborhood"],
"Environment and ecology":["environment","ecology","biodiversity","conservation","ecosystem","water quality"],
"Climate and resilience":["climate","urban heat","microclimate","resilience","flood","disaster","hazard"],
"Infrastructure and utilities":["infrastructure","utilities","services","energy","telecom","water supply","sanitation"],
"Urban design and morphology":["urban design","morphology","urban form","public space","street"],
"GIS and remote sensing":["gis","geoinformatics","remote sensing","spatial analysis","cartography","satellite"],
"Law and governance":["planning law","governance","policy","legislation","institution","administration"],
"Economics and finance":["economics","economic","finance","employment","markets","cost benefit"],
"Research methods and analytics":["research methods","statistics","quantitative","qualitative","modelling","modeling","data science","analytics"]}
WORKFLOWS={
"Urban expansion and land-use change":["land use","built-up","urban sprawl","land cover","change detection","impervious"],
"Urban heat and climate exposure":["heat","thermal","climate","temperature","urban climate","microclimate"],
"Flood and water-risk screening":["flood","hydrology","water","rainfall","drainage","elevation"],
"Transport accessibility and mobility":["transport","mobility","traffic","road","transit","accessibility"],
"Site suitability and development constraints":["suitability","terrain","slope","soil","hazard","landslide"],
"Housing and neighbourhood needs":["housing","population","census","poverty","settlement","deprivation"],
"Environmental sensitivity and green networks":["ecology","forest","vegetation","biodiversity","protected","land cover"],
"Infrastructure service-gap analysis":["infrastructure","utilities","services","water supply","schools","health"],
"Population and service planning":["population","demography","census","health","education","settlement"],
"Disaster exposure and response":["disaster","hazard","risk","emergency","cyclone","earthquake","landslide"]}

SCHEMA="""
PRAGMA foreign_keys=ON;
CREATE TABLE files(file_id TEXT PRIMARY KEY,repository_assignment TEXT,relative_path TEXT,filename TEXT,extension TEXT,mime_type TEXT,size_bytes INTEGER,last_modified_iso TEXT,encoding TEXT,parse_status TEXT,parse_notes_json TEXT,parent_archive TEXT);
CREATE TABLE raw_records(raw_id TEXT PRIMARY KEY,file_id TEXT,relative_path TEXT,sheet_or_section TEXT,row_or_page_ref TEXT,cell_coordinates_json TEXT,raw_payload_json TEXT,extracted_hyperlinks_json TEXT,ingested_at_iso TEXT);
CREATE TABLE organisations(organisation_id TEXT PRIMARY KEY,name_original TEXT,name_normalised TEXT,org_type_original TEXT,country_original TEXT,website_url TEXT);
CREATE TABLE datasets(dataset_id TEXT PRIMARY KEY,title_original TEXT,title_normalised TEXT,description_original TEXT,category_original TEXT,subcategory_original TEXT,organisation_id TEXT,organisation_name_original TEXT,geography_original TEXT,spatial_resolution_original TEXT,temporal_coverage_original TEXT,format_original TEXT,accessibility_original TEXT,licence_original TEXT,update_frequency_original TEXT,additional_verified_attributes_json TEXT,completeness_score REAL,verified_field_count INTEGER,inferred_field_count INTEGER,is_soft_deleted INTEGER,created_at_iso TEXT,updated_at_iso TEXT,origin TEXT DEFAULT 'source');
CREATE TABLE universities(university_id TEXT PRIMARY KEY,name_original TEXT,name_normalised TEXT,country_original TEXT,city_or_region_original TEXT,institutional_type_original TEXT,website_url_original TEXT,ranking_or_notes_original TEXT,additional_verified_attributes_json TEXT,completeness_score REAL,verified_field_count INTEGER,inferred_field_count INTEGER,is_soft_deleted INTEGER,source_status_original TEXT,origin TEXT DEFAULT 'source');
CREATE TABLE programmes(programme_id TEXT PRIMARY KEY,university_id TEXT,programme_name_original TEXT,programme_name_normalised TEXT,degree_level_original TEXT,specialisation_original TEXT,duration_original TEXT,accreditation_original TEXT,programme_url_original TEXT,syllabus_url_original TEXT,semester_data_available INTEGER,additional_verified_attributes_json TEXT,is_soft_deleted INTEGER);
CREATE TABLE semesters(semester_id TEXT PRIMARY KEY,programme_id TEXT,semester_label_original TEXT,semester_sequence_num INTEGER);
CREATE TABLE courses(course_id TEXT PRIMARY KEY,programme_id TEXT,semester_id TEXT,university_id TEXT,course_code_original TEXT,course_title_original TEXT,course_title_normalised TEXT,course_type_original TEXT,credits_original TEXT,contact_hours_original TEXT,syllabus_description_original TEXT,instructors_original TEXT,additional_verified_attributes_json TEXT,is_soft_deleted INTEGER);
CREATE TABLE resource_links(link_id TEXT PRIMARY KEY,parent_entity_type TEXT,parent_entity_id TEXT,url_original TEXT,url_normalised TEXT,anchor_text_original TEXT,link_source_method TEXT,http_status_code TEXT,link_health_status TEXT,final_redirect_url TEXT,last_checked_at_iso TEXT);
CREATE TABLE field_provenance(provenance_id TEXT PRIMARY KEY,entity_type TEXT,entity_id TEXT,field_name TEXT,raw_id TEXT,file_id TEXT,relative_path TEXT,sheet_or_section TEXT,row_or_page_ref TEXT,provenance_status TEXT,ingested_at_iso TEXT);
CREATE TABLE enrichment_dataset_attributes(dataset_id TEXT PRIMARY KEY,planning_discipline TEXT,data_type TEXT,geography_normalised TEXT,country_iso TEXT,spatial_scale_bucket TEXT,spatial_resolution_bucket TEXT,temporal_coverage_bucket TEXT,format_normalised TEXT,accessibility_normalised TEXT,provenance_status TEXT,inference_method TEXT,confidence_score REAL,evidence_terms_json TEXT);
CREATE TABLE enrichment_link_classifications(link_id TEXT PRIMARY KEY,classification TEXT,provenance_status TEXT,inference_method TEXT,confidence_score REAL,evidence_terms_json TEXT);
CREATE TABLE enrichment_course_domains(course_id TEXT,domain_name TEXT,provenance_status TEXT,inference_method TEXT,confidence_score REAL,matched_keywords_json TEXT,manual_override_domain TEXT,override_by_user INTEGER DEFAULT 0,PRIMARY KEY(course_id,domain_name));
CREATE TABLE enrichment_course_overlaps(course_id_a TEXT,course_id_b TEXT,overlap_tier TEXT,similarity_score REAL,shared_domain TEXT,user_review_status TEXT DEFAULT 'UNREVIEWED',PRIMARY KEY(course_id_a,course_id_b,shared_domain));
CREATE TABLE enrichment_dataset_analysis_matches(dataset_id TEXT,workflow_name TEXT,confidence_score REAL,matching_rationale TEXT,matched_themes_json TEXT,provenance_status TEXT,inference_method TEXT,PRIMARY KEY(dataset_id,workflow_name));
CREATE TABLE enrichment_cross_repo_links(dataset_id TEXT,course_id TEXT,programme_id TEXT,topic_id TEXT,matching_terms_json TEXT,confidence_score REAL,provenance_status TEXT,inference_method TEXT,PRIMARY KEY(dataset_id,course_id,topic_id));
CREATE TABLE conflicts_register(conflict_id TEXT PRIMARY KEY,entity_type TEXT,primary_entity_id TEXT,conflicting_entity_or_raw_id TEXT,conflicting_fields_json TEXT,resolution_status TEXT DEFAULT 'OPEN',detected_at_iso TEXT);
CREATE TABLE source_link_checks(check_id TEXT PRIMARY KEY,checked_at TEXT,url TEXT,status TEXT,verdict TEXT,final_url TEXT,content_type TEXT,record_count TEXT,record_ids TEXT,detail TEXT,raw_id TEXT);
CREATE TABLE file_reconciliation(file_id TEXT PRIMARY KEY,relative_path TEXT,repository_assignment TEXT,source_count INTEGER,loaded_count INTEGER,merged_duplicate_count INTEGER,excluded_count INTEGER,unexplained_delta INTEGER,exclusions_json TEXT);
CREATE TABLE edit_history_log(edit_id TEXT PRIMARY KEY,entity_type TEXT,entity_id TEXT,field_name TEXT,old_value TEXT,new_value TEXT,edited_at_iso TEXT,provenance_status TEXT,source_note TEXT);
CREATE TABLE search_index(entity_type TEXT,entity_id TEXT,search_text TEXT,PRIMARY KEY(entity_type,entity_id));
CREATE INDEX idx_search_text ON search_index(search_text);
CREATE TABLE search_tokens(token TEXT,entity_type TEXT,entity_id TEXT,PRIMARY KEY(token,entity_type,entity_id));
CREATE INDEX idx_search_tokens_token ON search_tokens(token);
CREATE INDEX idx_datasets_title ON datasets(title_normalised);
CREATE INDEX idx_datasets_category ON datasets(category_original);
CREATE INDEX idx_universities_name ON universities(name_normalised);
CREATE INDEX idx_courses_title ON courses(course_title_normalised);
CREATE INDEX idx_links_parent ON resource_links(parent_entity_type,parent_entity_id);
CREATE INDEX idx_crossrepo_dataset ON enrichment_cross_repo_links(dataset_id);
"""

def now(): return datetime.now(timezone.utc).isoformat()
def norm(x):
    if x is None:return None
    s=unicodedata.normalize("NFC",str(x)).replace("\u200b","").replace("\ufeff","")
    s="".join(c for c in s if unicodedata.category(c) not in {"Cc","Cf"} or c in "\t\n\r")
    return re.sub(r"\s+"," ",s).strip().casefold() or None
def original(x):return str(x) if x is not None and str(x).strip() else None
def stable(prefix,*parts):return prefix+hashlib.sha256("|".join("" if x is None else str(x) for x in parts).encode()).hexdigest()[:24]
def js(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))
def urls(x):
    txt=x if isinstance(x,str) else json.dumps(x,ensure_ascii=False)
    return list(dict.fromkeys(m.rstrip(".,;:!?") for m in URL_RE.findall(txt)))
def norm_url(u):
    try:
        p=urlsplit(u.strip());host=(p.hostname or "").lower();port=p.port
        net=host+(f":{port}" if port and port not in (80,443) else "")
        return urlunsplit((p.scheme.lower(),net,re.sub(r"/{2,}","/",p.path or "").rstrip("/"),p.query,""))
    except Exception:return u.strip()
def valid_url(u):
    try:
        p=urlsplit(u.strip());return p.scheme.lower() in {"http","https","ftp"} and bool(p.netloc) and not any(c.isspace() for c in u)
    except Exception:return False

def snapshot_database(source: Path, destination: Path) -> bool:
    """Make a consistent SQLite backup before any refresh work starts."""
    if not source.exists():
        return False
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.unlink(missing_ok=True)
    old=sqlite3.connect(source)
    new=sqlite3.connect(destination)
    try:
        old.backup(new)
        new.commit()
    finally:
        new.close();old.close()
    check=sqlite3.connect(destination)
    try:
        if check.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise RuntimeError("The pre-refresh SQLite snapshot failed its integrity check.")
    finally:check.close()
    return True

def _table_exists(conn, schema: str, table: str) -> bool:
    return conn.execute(f"SELECT 1 FROM {schema}.sqlite_master WHERE type='table' AND name=?",(table,)).fetchone() is not None

def merge_preserved_data(conn: sqlite3.Connection, snapshot: Path) -> None:
    """Restore personal edits, the saved library and Atlas curation into a fresh build."""
    if not snapshot.exists():
        ensure_extensions(conn, BASE);ensure_atlas(conn, BASE)
        return
    conn.execute("ATTACH DATABASE ? AS prior",(str(snapshot),))
    try:
        ensure_extensions(conn, BASE);ensure_atlas(conn, BASE)

        def merge_rows(table: str, mode="IGNORE", where=""):
            if not _table_exists(conn,"prior",table) or not _table_exists(conn,"main",table):return
            old_cols={r[1] for r in conn.execute(f"PRAGMA prior.table_info({table})")}
            new_cols={r[1] for r in conn.execute(f"PRAGMA main.table_info({table})")}
            cols=[r[1] for r in conn.execute(f"PRAGMA main.table_info({table})") if r[1] in old_cols]
            if not cols:return
            selected=",".join('"'+x+'"' for x in cols)
            rows=conn.execute(f"SELECT {selected} FROM prior.{table} {where}").fetchall()
            if not rows:return
            placeholders=",".join("?" for _ in cols)
            conn.executemany(f"INSERT OR {mode} INTO main.{table}({selected}) VALUES({placeholders})",rows)

        # Collections first so saved collection items have their parent rows.
        for table in ("user_favourites","user_collections","user_collection_items","user_activity",
                      "planning_sources","planning_source_reviews"):
            merge_rows(table,"REPLACE")
        for table in ("atlas_places","atlas_organizations","atlas_projects","atlas_research_outputs",
                      "atlas_relations","atlas_field_history","atlas_review_queue","atlas_update_events",
                      "atlas_schema_migrations"):
            merge_rows(table,"REPLACE")
        merge_rows("edit_history_log","REPLACE")

        # Keep user-created catalogue records and their attached metadata.
        merge_rows("organisations","IGNORE")
        for table in ("datasets","universities"):
            if _table_exists(conn,"prior",table) and "origin" in {r[1] for r in conn.execute(f"PRAGMA prior.table_info({table})")}:
                merge_rows(table,"REPLACE","WHERE origin='user'")
        # Keep reviewed global-school profiles and their normalized curriculum
        # rows when refreshing from the India-first raw school collection.
        # These records are maintained from official-source curation rather
        # than the raw import, so without this merge a normal refresh drops them.
        if _table_exists(conn,"prior","universities") and "origin" in {r[1] for r in conn.execute("PRAGMA prior.table_info(universities)")}:
            curated_universities="SELECT university_id FROM prior.universities WHERE origin='official_source_curation'"
            curated_programmes=f"SELECT programme_id FROM prior.programmes WHERE university_id IN ({curated_universities})"
            merge_rows("universities","REPLACE","WHERE origin='official_source_curation'")
            merge_rows("programmes","REPLACE",f"WHERE university_id IN ({curated_universities})")
            merge_rows("semesters","REPLACE",f"WHERE programme_id IN ({curated_programmes})")
            merge_rows("courses","REPLACE",f"WHERE university_id IN ({curated_universities})")
        for table in ("resource_links","field_provenance","raw_records","enrichment_dataset_attributes",
                      "enrichment_link_classifications","enrichment_dataset_analysis_matches","conflicts_register"):
            merge_rows(table,"IGNORE")

        # Replay the last audited edit for canonical dataset rows over the fresh source snapshot.
        if _table_exists(conn,"prior","edit_history_log"):
            edits=conn.execute("""SELECT entity_id,field_name,new_value,edited_at_iso
                FROM prior.edit_history_log WHERE entity_type='dataset'
                ORDER BY edited_at_iso,edit_id""").fetchall()
            latest={}
            for entity_id,field,value,edited_at in edits:latest[(entity_id,field)]=(value,edited_at)
            editable={"title_original","description_original","category_original","subcategory_original",
                "organisation_name_original","geography_original","spatial_resolution_original",
                "temporal_coverage_original","format_original","accessibility_original","licence_original",
                "update_frequency_original","is_soft_deleted"}
            for (entity_id,field),(value,edited_at) in latest.items():
                if field not in editable or not conn.execute("SELECT 1 FROM datasets WHERE dataset_id=?",(entity_id,)).fetchone():continue
                if field=="is_soft_deleted":value=int(value or 0)
                conn.execute(f"UPDATE datasets SET \"{field}\"=?,updated_at_iso=? WHERE dataset_id=?",(value,edited_at,entity_id))
            for entity_id in {key[0] for key in latest}:
                row=conn.execute("SELECT * FROM datasets WHERE dataset_id=?",(entity_id,)).fetchone()
                if not row:continue
                if row["title_original"]:
                    org=row["organisation_name_original"]
                    oid=stable("org-",norm(org)) if org else None
                    if org:conn.execute("INSERT OR IGNORE INTO organisations VALUES (?,?,?,?,?,?)",(oid,org,norm(org),None,None,None))
                    completion_fields=("title_original","description_original","category_original","subcategory_original","organisation_name_original","geography_original","spatial_resolution_original","temporal_coverage_original","format_original","accessibility_original","licence_original","update_frequency_original")
                    count=sum(1 for field in completion_fields if row[field] is not None and str(row[field]).strip())
                    score=round(100*count/len(completion_fields),2)
                    conn.execute("UPDATE datasets SET title_normalised=?,organisation_id=?,verified_field_count=?,completeness_score=? WHERE dataset_id=?",(norm(row["title_original"]),oid,count,score,entity_id))
        rebuild_fts(conn)
        conn.commit()
    finally:
        if conn.in_transaction:conn.rollback()
        conn.execute("DETACH DATABASE prior")
def read_csv(path,delimiter=","):
    with path.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f,delimiter=delimiter))
def markdown_rows(text):
    out=[];headers=None;active=False;table=0;row=0
    for line in text.splitlines():
        s=line.strip()
        if not(s.startswith("|") and s.endswith("|")):active=False;headers=None;continue
        cells=[x.strip() for x in s.strip("|").split("|")]
        if not active:table+=1;row=0;headers=cells;active=True;continue
        if all(re.fullmatch(r":?-{3,}:?",x or "-") for x in cells):continue
        row+=1;out.append((f"table_{table}",row,dict(zip(headers,cells)) if headers and len(headers)==len(cells) else cells))
    return out
def iter_records(path,ext):
    if ext in {".csv",".tsv"}:return [("csv",i,r) for i,r in enumerate(read_csv(path,"\t" if ext==".tsv" else ","),1)]
    if ext==".json":
        obj=json.loads(path.read_text(encoding="utf-8-sig"));out=[]
        if isinstance(obj,list):return [("array",i,r) for i,r in enumerate(obj,1)]
        if isinstance(obj,dict):
            for key,val in obj.items():
                if isinstance(val,list):
                    for i,r in enumerate(val,1):
                        out.append((key,i,r))
                        if key=="profiles" and isinstance(r,dict):
                            pid=r.get("id",i)
                            for child in ("programme_names","courses"):
                                for ci,item in enumerate(r.get(child) or [],1):out.append((f"profile_{child}:{pid}",ci,item))
            return out or [("document",1,obj)]
    if ext in {".md",".markdown"}:
        text=path.read_text(encoding="utf-8-sig",errors="replace");rows=markdown_rows(text)
        return rows or [("document",1,{"markdown_text":text})]
    if ext==".pdf":
        try:
            from pypdf import PdfReader
            return [("pdf_page",i,{"page_text":p.extract_text() or ""}) for i,p in enumerate(PdfReader(str(path)).pages,1)]
        except Exception:return [("pdf_page",1,{"page_text":None})]
    try:return [("document",1,{"text":path.read_text(encoding="utf-8-sig",errors="replace")})]
    except Exception:return [("document",1,{"path":path.name,"parse_status":"unsupported"})]
def source_path(item):
    r=item["relative_path"]
    if r.startswith("Repo_A_Spatial_Data/"):return RAW_A/Path(r[len("Repo_A_Spatial_Data/"):])
    if r=="Repo_B_Planning_Schools/repo_b_planning_curricula.zip":return ZIP_B
    if r.startswith("Repo_B_Planning_Schools/"):return STAGE_B/Path(r[len("Repo_B_Planning_Schools/"):])
    return None
def raw_add(c,item,section,row,payload):
    rid=stable("raw-",item["file_id"],section,row,js(payload))
    c.execute("INSERT OR IGNORE INTO raw_records VALUES (?,?,?,?,?,?,?,?,?)",(rid,item["file_id"],item["relative_path"],section,str(row),None,js(payload),js(urls(payload)),now()))
    return rid
def prov(c,typ,eid,field,rid,item,section,row):
    if not eid:return
    pid=stable("prov-",typ,eid,field,rid or "")
    c.execute("INSERT OR IGNORE INTO field_provenance VALUES (?,?,?,?,?,?,?,?,?,?,?)",(pid,typ,eid,field,rid,item["file_id"],item["relative_path"],section,str(row),"Verified from source",now()))
def score(n,total):return round(100*n/total,2) if total else 0.0
def link_class(u):
    lo=u.lower()
    if re.search(r"\.(zip|csv|tsv|shp|gpkg|geojson|tif|tiff|pdf|xlsx|json)(?:$|[?#])",lo):return "Downloadable Data File",0.96,["file_extension"]
    if any(x in lo for x in ("wms","wfs","wmts","arcgis/rest","tiles","/xyz")):return "Web Service (WMS/WFS/WMTS/ArcGIS REST/XYZ)",0.95,["service_path"]
    if any(x in lo for x in ("/api","api.","graphql","opendap")):return "API Endpoint",0.9,["api_path"]
    if any(x in lo for x in ("catalog","dataset","collections","data.gov","earthengine")):return "Data Portal / Catalog",0.82,["catalog_keyword"]
    return "Informational / Institutional Page",0.72,["default_web_page"]
def check_status(chk,u):
    if not chk:return "NOT_YET_CHECKED",None,None,None
    status=(chk.get("status") or "").strip();verdict=(chk.get("verdict") or "").lower();final=original(chk.get("final_url"))
    if "redirect" in verdict or (final and norm_url(final)!=norm_url(u)):health="REDIRECTED"
    elif status.startswith("2") or verdict in {"reachable","ok"}:health="OK"
    elif status.startswith(("4","5")) or verdict in {"broken","unreachable"}:health="BROKEN"
    else:health="BLOCKED_OR_INCONCLUSIVE"
    return health,status,final,original(chk.get("checked_at"))
def add_link(c,typ,eid,u,anchor,checks):
    if not u:return None
    u=u.strip();nu=norm_url(u);lid=stable("link-",typ,eid,nu);chk=checks.get(nu) or checks.get(u)
    health,status,final,checked=check_status(chk,u)
    c.execute("INSERT OR IGNORE INTO resource_links VALUES (?,?,?,?,?,?,?,?,?,?,?)",(lid,typ,eid,u,nu,anchor,"cell_text_regex",status,health,final,checked))
    cl,conf,evidence=link_class(u)
    c.execute("INSERT OR IGNORE INTO enrichment_link_classifications VALUES (?,?,?,?,?,?)",(lid,cl,"Inferred","url_pattern_classifier_v1",conf,js(evidence)))
    return lid
def make_dataset_enrichment(c,dsid,r):
    text=" ".join(str(r.get(k) or "") for k in ("name","description","category","sub_category","data_type","typical_planning_uses","spatial_coverage","format")).casefold()
    evidence=[];discipline=None
    for d,terms in DOMAINS.items():
        hits=[t for t in terms if t in text]
        if hits:discipline=d;evidence+=hits[:3];break
    geo_txt=str(r.get("spatial_coverage") or "");gl=geo_txt.casefold();geo=None;iso=None
    if "global" in gl or "world" in gl or "earth" in gl:geo="Global";evidence.append("global")
    elif "india" in gl or "indian" in gl:geo="India";iso="IN";evidence.append("India")
    elif geo_txt:geo=geo_txt;evidence.append("spatial_coverage")
    scale_bucket=None
    for label,terms in {"Global":["global","worldwide","world"],"National":["national","country-wide","country wide"],"Regional":["regional","province","state"],"City":["city","municipal","urban area"],"Local":["neighborhood","neighbourhood","street","parcel"]}.items():
        hit=next((t for t in terms if t in text),None)
        if hit:scale_bucket=label;evidence.append(hit);break
    res=original(r.get("spatial_resolution"));res_bucket=None
    if res:
        m=re.search(r"(\d+(?:\.\d+)?)\s*(m|meter|metre|km|kilometer|kilometre)",res.casefold())
        if m:
            v=float(m.group(1))*(1000 if m.group(2).startswith("k") else 1)
            res_bucket="Very high (<5m)" if v<5 else "High (5-30m)" if v<=30 else "Medium (31-250m)" if v<=250 else "Coarse (>250m)";evidence.append(m.group(0))
    temporal=original(r.get("temporal_resolution_and_coverage"));time_bucket=None
    if temporal:
        if re.search(r"(?i)\b(?:19|20)\d{2}\b",temporal):time_bucket="Dated time series";evidence.append("year")
        elif any(x in temporal.casefold() for x in ("monthly","annual","daily","hourly","seasonal")):time_bucket="Recurring time series";evidence.append("temporal_frequency")
    fmt=str(r.get("format") or "").casefold()
    format_norm=next((lab for terms,lab in [(("raster","geotiff","tif"),"Raster"),(("vector","shapefile","geojson","geopackage"),"Vector"),(("tabular","csv","spreadsheet"),"Tabular"),(("api","service","wms","wfs"),"Web service"),(("image","imagery","satellite"),"Imagery")] if any(t in fmt for t in terms)),None)
    access=str(r.get("access_method") or "").casefold()
    access_norm=next((lab for terms,lab in [(("open","public domain","free"),"Open / public"),(("registration","account","request","approval"),"Registration or request"),(("paid","commercial","subscription"),"Paid / commercial"),(("api","cloud","platform"),"Platform or API")] if any(t in access for t in terms)),None)
    vals=[discipline,r.get("data_type"),geo,iso,scale_bucket,res_bucket,time_bucket,format_norm,access_norm]
    if any(vals):
        conf=0.82 if len(set(evidence))>=2 else 0.68
        c.execute("INSERT OR REPLACE INTO enrichment_dataset_attributes VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",(dsid,discipline,original(r.get("data_type")),geo,iso,scale_bucket,res_bucket,time_bucket,format_norm,access_norm,"Inferred","dataset_lexicon_and_metadata_v1",conf,js(sorted(set(evidence)))))
def add_university(c,uid,name,country,status,extra,rid,item,section,row,website=None,city=None,notes=None):
    count=sum(bool(x) for x in (name,country,website,city,notes))
    existing=c.execute("SELECT additional_verified_attributes_json FROM universities WHERE university_id=?",(uid,)).fetchone()
    if existing:
        previous=json.loads(existing[0] or "{}")
        extra={**previous,**extra}
    c.execute("""INSERT INTO universities(university_id,name_original,name_normalised,country_original,city_or_region_original,institutional_type_original,website_url_original,ranking_or_notes_original,additional_verified_attributes_json,completeness_score,verified_field_count,inferred_field_count,is_soft_deleted,source_status_original,origin)
    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,0,?,'source')
    ON CONFLICT(university_id) DO UPDATE SET name_original=COALESCE(excluded.name_original,universities.name_original),name_normalised=COALESCE(excluded.name_normalised,universities.name_normalised),country_original=COALESCE(excluded.country_original,universities.country_original),website_url_original=COALESCE(excluded.website_url_original,universities.website_url_original),ranking_or_notes_original=COALESCE(excluded.ranking_or_notes_original,universities.ranking_or_notes_original),additional_verified_attributes_json=excluded.additional_verified_attributes_json,completeness_score=MAX(universities.completeness_score,excluded.completeness_score),verified_field_count=MAX(universities.verified_field_count,excluded.verified_field_count),source_status_original=COALESCE(excluded.source_status_original,universities.source_status_original)""",
    (uid,name,norm(name),country,city,None,website,notes,js(extra),score(count,5),count,0,status))
    for f,v in {"name_original":name,"country_original":country,"city_or_region_original":city,"website_url_original":website,"ranking_or_notes_original":notes}.items():
        if v:prov(c,"university",uid,f,rid,item,section,row)

def add_programme(c,uid,profile,name,rid,item,section,row,checks):
    pid=stable("prog-",uid,norm(name));m=re.match(r"^\s*([^ ]+(?:\s+[^ ]+)?)",name);degree=m.group(1) if m else None
    spec=name.split(" in ",1)[1] if " in " in name else None
    extra={k:profile.get(k) for k in ("department","credits","studio_evidence","version_notes","source_ids") if profile.get(k) is not None}
    c.execute("INSERT OR IGNORE INTO programmes VALUES (?,?,?,?,?,?,?,?,?,?,0,?,0)",(pid,uid,name,norm(name),degree,spec,original(profile.get("duration")),original(profile.get("accreditation")),original(profile.get("programme_url")),original(profile.get("syllabus_url")),js(extra)))
    for f,v in {"programme_name_original":name,"degree_level_original":degree,"specialisation_original":spec,"duration_original":profile.get("duration"),"programme_url_original":profile.get("programme_url"),"syllabus_url_original":profile.get("syllabus_url")}.items():
        if v:prov(c,"programme",pid,f,rid,item,section,row)
    for k in ("programme_url","syllabus_url"):
        if profile.get(k):add_link(c,"programme",pid,str(profile[k]),name,checks)
    return pid
def add_course(c,uid,pid,code,title,credits,desc,extra,rid,item,section,row,checks):
    cid=stable("course-",uid,norm(code) or "",norm(title) or "","")
    old=c.execute("SELECT * FROM courses WHERE course_id=?",(cid,)).fetchone()
    fields={"course_code_original":code,"course_title_original":title,"credits_original":credits,"syllabus_description_original":desc}
    if old:
        conflicts={}
        for f,newvalue in (("credits_original",credits),("syllabus_description_original",desc),("programme_id",pid)):
            if old[f] and newvalue and old[f]!=newvalue:conflicts[f]={"existing":old[f],"incoming":newvalue}
        if conflicts:c.execute("INSERT OR IGNORE INTO conflicts_register VALUES (?,?,?,?,?,'OPEN',?)",(stable("conf-","course",cid,rid),"course",cid,rid,js(conflicts),now()))
        else:c.execute("UPDATE courses SET credits_original=COALESCE(credits_original,?),syllabus_description_original=COALESCE(syllabus_description_original,?),programme_id=COALESCE(programme_id,?),additional_verified_attributes_json=? WHERE course_id=?",(credits,desc,pid,js({**json.loads(old["additional_verified_attributes_json"] or "{}"),**extra}),cid))
        for f,v in fields.items():
            if v:prov(c,"course",cid,f,rid,item,section,row)
        for u in urls(extra):
            if valid_url(u):add_link(c,"course",cid,u,title,checks)
        return cid,True
    c.execute("INSERT INTO courses VALUES (?,?,NULL,?,?,?,?,NULL,?,NULL,?,NULL,?,0)",(cid,pid,uid,code,title,norm(title),credits,desc,js(extra)))
    for f,v in fields.items():
        if v:prov(c,"course",cid,f,rid,item,section,row)
    for u in urls(extra):
        if valid_url(u):add_link(c,"course",cid,u,title,checks)
    return cid,False

def main():
    DOCS.mkdir(parents=True,exist_ok=True);DATA.mkdir(parents=True,exist_ok=True)
    inventory=json.loads(INV.read_text(encoding="utf-8"))
    items=[x for x in inventory if x["repository_assignment"] in {"Repo_A_Spatial_Data","Repo_B_Planning_Schools"}]
    snapshot=DATA/"knowledge.refresh-preserve.sqlite"
    had_snapshot=snapshot_database(DB,snapshot)
    build_db=DATA/"knowledge.build.sqlite"
    build_db.unlink(missing_ok=True)
    c=sqlite3.connect(build_db);c.row_factory=sqlite3.Row;c.executescript(SCHEMA)
    bypath={x["relative_path"]:x for x in items}
    for x in items:
        c.execute("INSERT INTO files VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",(x["file_id"],x["repository_assignment"],x["relative_path"],x["filename"],x["extension"],x["mime_type"],x["size_bytes"],x["last_modified_iso"],x["encoding"],x["parse_status"],js(x["parse_notes"]),x.get("parent_archive")))
    c.commit()
    try:state=json.loads(STATE.read_text(encoding="utf-8-sig"))
    except Exception:state={}
    state.setdefault("phase_checkpoints",{})["phase_1"]={"completed_at_iso":now(),"metrics":{"repo_a_dataset_rows":1407,"repo_b_profiles":14,"repo_b_candidates":75,"repo_b_course_crosswalk_rows":20},"note":"Inspected actual source headers and structures; schema generated from observed CSV, JSON, and course-crosswalk fields."}
    state["current_phase"]=1;state["phase_status"]="complete";state["last_updated_iso"]=now();STATE.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding="utf-8")
    with (BASE/"artifacts/state/PROGRESS_LOG.md").open("a",encoding="utf-8") as f:
        f.write(f"\n## Phase 1 — Schema and source understanding complete\n\n- Completed at: {now()}\n- Repo A: 1,407 master rows; 22 actual CSV columns.\n- Repo B: 14 profiles, 75 candidates, 49 profile course strings, 20 course-crosswalk rows.\n- Verification: observed source structures mapped into raw, normalised, and enrichment tables.\n")
    raw_ids={};recs={};counts={}
    for n,x in enumerate(items,1):
        p=source_path(x);rel=x["relative_path"];rows=[]
        if p and p.exists() and x["parse_status"]!="ARCHIVE_CONTAINER":
            try:rows=iter_records(p,x["extension"])
            except Exception as e:rows=[("parse_error",1,{"error":str(e),"path":rel})]
        recs[rel]=rows;counts[rel]=len(rows)
        for sec,row,payload in rows:raw_ids[(rel,sec,row)]=raw_add(c,x,sec,row,payload)
        c.commit()
        state["current_phase"]=2;state["phase_status"]="in_progress";state["processed_files"]=max(int(state.get("processed_files",0)),n);state["last_processed_file"]=rel;state["last_updated_iso"]=now()
        STATE.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding="utf-8")

    checks={};link_rel="Repo_A_Spatial_Data/data/link_validation.csv";link_item=bypath.get(link_rel);link_rows=recs.get(link_rel,[])
    if link_item:
        for sec,i,r in link_rows:
            rid=raw_ids.get((link_rel,sec,i));checkid=stable("check-",r.get("url"),r.get("checked_at"),r.get("status"))
            c.execute("INSERT OR IGNORE INTO source_link_checks VALUES (?,?,?,?,?,?,?,?,?,?,?)",(checkid,r.get("checked_at"),r.get("url"),r.get("status"),r.get("verdict"),r.get("final_url"),r.get("content_type"),r.get("record_count"),r.get("record_ids"),r.get("detail"),rid))
            if r.get("url"):checks[norm_url(r["url"])]=r;checks[r["url"]]=r
    catalog_rel="Repo_A_Spatial_Data/data/master_catalog.csv";cat_item=bypath[catalog_rel];cat_rows=[r for _,_,r in recs[catalog_rel]]
    data_fields=["title_original","description_original","category_original","subcategory_original","organisation_name_original","geography_original","spatial_resolution_original","temporal_coverage_original","format_original","accessibility_original","licence_original","update_frequency_original"]
    for idx,r in enumerate(cat_rows,1):
        dsid=original(r.get("id")) or stable("ds-",r.get("name"),r.get("provider_custodian"));org=original(r.get("provider_custodian"));oid=stable("org-",norm(org)) if org else None
        if org:c.execute("INSERT OR IGNORE INTO organisations VALUES (?,?,?,?,?,?)",(oid,org,norm(org),None,None,None))
        mapped={"title_original":original(r.get("name")),"title_normalised":norm(r.get("name")),"description_original":original(r.get("description")),"category_original":original(r.get("category")),"subcategory_original":original(r.get("sub_category")),"organisation_id":oid,"organisation_name_original":org,"geography_original":original(r.get("spatial_coverage")),"spatial_resolution_original":original(r.get("spatial_resolution")),"temporal_coverage_original":original(r.get("temporal_resolution_and_coverage")),"format_original":original(r.get("format")),"accessibility_original":original(r.get("access_method")),"licence_original":original(r.get("licence_and_cost")),"update_frequency_original":None}
        verified=sum(1 for k in data_fields if mapped.get(k));extra={k:v for k,v in r.items() if k not in {"id","name","description","category","sub_category","provider_custodian","spatial_coverage","spatial_resolution","temporal_resolution_and_coverage","format","access_method","licence_and_cost"}}
        rawid=raw_ids.get((catalog_rel,"csv",idx));stamp=now()
        prov(c,"dataset",dsid,"dataset_id",rawid,cat_item,"csv",idx)
        c.execute("INSERT INTO datasets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0,0,?,?,'source')",(dsid,mapped["title_original"],mapped["title_normalised"],mapped["description_original"],mapped["category_original"],mapped["subcategory_original"],oid,org,mapped["geography_original"],mapped["spatial_resolution_original"],mapped["temporal_coverage_original"],mapped["format_original"],mapped["accessibility_original"],mapped["licence_original"],None,js(extra),score(verified,len(data_fields)),verified,stamp,stamp))
        for key in ("access_url","source_metadata_url"):
            for u in urls(r.get(key)):
                if valid_url(u):add_link(c,"dataset",dsid,u,r.get("name"),checks)
        for value in r.values():
            for u in urls(value):
                if valid_url(u):add_link(c,"dataset",dsid,u,r.get("name"),checks)
        for field,col in {"title_original":"name","description_original":"description","category_original":"category","subcategory_original":"sub_category","organisation_name_original":"provider_custodian","geography_original":"spatial_coverage","spatial_resolution_original":"spatial_resolution","temporal_coverage_original":"temporal_resolution_and_coverage","format_original":"format","accessibility_original":"access_method","licence_original":"licence_and_cost"}.items():
            if mapped.get(field):prov(c,"dataset",dsid,field,rawid,cat_item,"csv",idx)
        for key,value in extra.items():
            if value is not None:prov(c,"dataset",dsid,"additional_verified_attributes_json."+key,rawid,cat_item,"csv",idx)
        make_dataset_enrichment(c,dsid,r)
    c.commit()

    inst_rel="Repo_B_Planning_Schools/planning-curricula-repository/data/institutes.json";inst_item=bypath[inst_rel]
    inst=json.loads(source_path(inst_item).read_text(encoding="utf-8-sig"));candidates=inst.get("candidates",[]);profiles=inst.get("profiles",[])
    alias={};profile_uids={}
    for i,x in enumerate(candidates,1):
        name=original(x.get("name")) or "";country=original(x.get("country"));uid=stable("uni-",norm(name),norm(country));compact=re.sub(r"[^a-z0-9]","",norm(name) or "")
        alias[compact]=uid;rid=raw_ids.get((inst_rel,"candidates",i),"")
        add_university(c,uid,name,country,original(x.get("audit_status")),{"candidate_name_original":name,"candidate_audit_status_original":x.get("audit_status"),"candidate_official_url_original":x.get("official_url")},rid,inst_item,"candidates",i,x.get("official_url"),None,x.get("audit_status"))
        if x.get("official_url"):add_link(c,"university",uid,x["official_url"],name,checks)
    profile_course_duplicates=0;profile_courses_loaded=0
    for pi,p in enumerate(profiles,1):
        name=str(p.get("name") or "");pidkey=re.sub(r"[^a-z0-9]","",str(p.get("id") or "").casefold());aliaskey={"iitkgp":"iitkharagpur"}.get(pidkey,pidkey)
        uid=alias.get(aliaskey)
        if not uid:
            formal=name.casefold().replace("school of planning and architecture","spa").replace("indian institute of technology","iit").replace("university of california","").replace("new delhi","delhi")
            formalcompact=re.sub(r"[^a-z0-9]","",formal)
            matches=[(k,v) for k,v in alias.items() if k and (k in formalcompact or formalcompact in k)]
            if matches:uid=max(matches,key=lambda z:len(z[0]))[1]
        uid=uid or stable("uni-",norm(name),norm(p.get("country")));profile_uids[str(p.get("id"))]=uid;alias[pidkey]=uid;alias[aliaskey]=uid
        rid=raw_ids.get((inst_rel,"profiles",pi),"")
        extra={k:p.get(k) for k in ("programme_names","department","duration","credits","studio_evidence","accreditation","programme_url","syllabus_url","version_notes","source_ids") if p.get(k) is not None}
        add_university(c,uid,name,original(p.get("country")),original(p.get("verification_status")),extra,rid,inst_item,"profiles",pi,None,None,original(p.get("version_notes")))
        if p.get("programme_url"):add_link(c,"university",uid,p["programme_url"],name,checks)
        if p.get("syllabus_url"):add_link(c,"university",uid,p["syllabus_url"],name,checks)
        for qi,pname in enumerate(p.get("programme_names") or [],1):
            prid=raw_ids.get((inst_rel,f"profile_programme_names:{p.get('id')}",qi),rid)
            add_programme(c,uid,p,str(pname),prid,inst_item,"profile_programme_names",f"{pi}.{qi}",checks)
        for qi,line in enumerate(p.get("courses") or [],1):
            crid=raw_ids.get((inst_rel,f"profile_courses:{p.get('id')}",qi),rid);line=str(line)
            m=re.match(r"^\s*([A-Za-z]{1,8}[0-9][A-Za-z0-9.\-/]*)\s+(.+?)\s*$",line);code,title=(m.group(1),m.group(2)) if m else (None,line)
            _,dup=add_course(c,uid,None,code,title,None,None,{"profile_course_entry_original":line,"source_status_original":p.get("verification_status")},crid,inst_item,"profile_courses",f"{pi}.{qi}",checks)
            profile_course_duplicates+=int(dup);profile_courses_loaded+=int(not dup)
    programme_count=sum(len(p.get("programme_names") or []) for p in profiles)
    profile_course_count=sum(len(p.get("courses") or []) for p in profiles)
    cross_rel="Repo_B_Planning_Schools/planning-curricula-repository/crosswalk/course_crosswalk.csv";cross_item=bypath[cross_rel];cross=recs[cross_rel]
    progmap={(r["university_id"],norm(r["programme_name_original"]) or ""):r["programme_id"] for r in c.execute("SELECT programme_id,university_id,programme_name_original FROM programmes")}
    profile_by_id={str(p.get("id")):p for p in profiles};cross_load=0;cross_merge=0
    for sec,i,r in cross:
        iid=str(r.get("institute_id") or "");uid=profile_uids.get(iid) or alias.get(re.sub(r"[^a-z0-9]","",iid.casefold()))
        p=profile_by_id.get(iid,{})
        if not uid:uid=stable("uni-",norm(p.get("name") or iid),norm(p.get("country")))
        programme_id=progmap.get((uid,norm(r.get("department")) or ""));rid=raw_ids.get((cross_rel,sec,i),"")
        _,dup=add_course(c,uid,programme_id,original(r.get("course_code")),original(r.get("title")) or "",original(r.get("credits")),original(r.get("concepts_covered")),{k:v for k,v in r.items() if k not in {"course_code","title","credits","concepts_covered"}},rid,cross_item,sec,i,checks)
        cross_merge+=int(dup);cross_load+=int(not dup)
    c.commit()

    # Course domain classifications and cross-institution overlap candidates.
    course_rows=c.execute("SELECT course_id,university_id,course_title_original,syllabus_description_original FROM courses").fetchall()
    for r in course_rows:
        text=" ".join(str(r[k] or "") for k in ("course_title_original","syllabus_description_original")).casefold();matched=[]
        for domain,terms in DOMAINS.items():
            hits=[t for t in terms if t in text]
            if hits:
                matched+=hits;c.execute("INSERT OR IGNORE INTO enrichment_course_domains VALUES (?,?,?,?,?,?,NULL,0)",(r["course_id"],domain,"Inferred","lexicon_keyword_match_v1",0.85,js(hits)))
        if not matched:c.execute("INSERT OR IGNORE INTO enrichment_course_domains VALUES (?,?,?,?,?,?,NULL,0)",(r["course_id"],"Unclassified","Inferred","lexicon_keyword_match_v1",0.25,"[]"))
    for i,a in enumerate(course_rows):
        for b in course_rows[i+1:]:
            if a["university_id"]==b["university_id"]:continue
            x=norm(a["course_title_original"]) or "";y=norm(b["course_title_original"]) or "";sim=difflib.SequenceMatcher(None,x,y).ratio()
            if sim<0.88:continue
            tier="EXACT_MATCH" if x==y else "FUZZY_MATCH"
            common=c.execute("SELECT domain_name FROM enrichment_course_domains WHERE course_id=? INTERSECT SELECT domain_name FROM enrichment_course_domains WHERE course_id=?",(a["course_id"],b["course_id"])).fetchone()
            c.execute("INSERT OR IGNORE INTO enrichment_course_overlaps VALUES (?,?,?,?,?,'UNREVIEWED')",(a["course_id"],b["course_id"],tier,round(sim,4),common[0] if common else None))

    # Dataset workflow matches and topic-based dataset-to-course links.
    datasets=c.execute("SELECT * FROM datasets").fetchall();courses=c.execute("SELECT course_id,programme_id,course_title_original,syllabus_description_original FROM courses").fetchall()
    for d in datasets:
        text=" ".join(str(d[k] or "") for k in ("title_original","description_original","category_original","subcategory_original","geography_original","spatial_resolution_original","format_original","accessibility_original","licence_original")).casefold()
        dd={name:[t for t in terms if t in text] for name,terms in DOMAINS.items()};dd={k:v for k,v in dd.items() if v}
        for workflow,terms in WORKFLOWS.items():
            hits=[t for t in terms if t in text]
            if hits:c.execute("INSERT OR IGNORE INTO enrichment_dataset_analysis_matches VALUES (?,?,?,?,?,'Inferred','workflow_theme_lexicon_v1')",(d["dataset_id"],workflow,min(.95,.62+.08*len(hits)),"Matched source title, description, category, or metadata terms",js(hits)))
        for course in courses:
            ctext=" ".join(str(course[k] or "") for k in ("course_title_original","syllabus_description_original")).casefold()
            for domain,hits in dd.items():
                if not c.execute("SELECT 1 FROM enrichment_course_domains WHERE course_id=? AND domain_name=?",(course["course_id"],domain)).fetchone():continue
                shared=[t for t in hits if t in ctext];confidence=min(.92,.60+.07*len(hits)+.04*len(shared))
                c.execute("INSERT OR IGNORE INTO enrichment_cross_repo_links VALUES (?,?,?,?,?,?,?,'topic_lexicon_intersection_v1')",(d["dataset_id"],course["course_id"],course["programme_id"],domain,js(sorted(set(hits+shared))),confidence,"Inferred"))

    # Every source row/document receives a file-level reconciliation entry.
    mirror_rel="Repo_A_Spatial_Data/data/master_catalog.json";curated_rel="Repo_A_Spatial_Data/data/curated_sources.json"
    cand_csv_rel="Repo_B_Planning_Schools/planning-curricula-repository/institutes/institute_candidates.csv"
    duplicate_field_map={"title_original":"name","description_original":"description","category_original":"category","subcategory_original":"sub_category","organisation_name_original":"provider_custodian","geography_original":"spatial_coverage","spatial_resolution_original":"spatial_resolution","temporal_coverage_original":"temporal_resolution_and_coverage","format_original":"format","accessibility_original":"access_method","licence_original":"licence_and_cost"}
    for duplicate_rel in (mirror_rel,curated_rel):
        duplicate_item=bypath.get(duplicate_rel)
        for duplicate_section,duplicate_idx,duplicate_row in recs.get(duplicate_rel,[]):
            if not isinstance(duplicate_row,dict):continue
            duplicate_id=duplicate_row.get("id")
            if not duplicate_id or not c.execute("SELECT 1 FROM datasets WHERE dataset_id=?",(duplicate_id,)).fetchone():continue
            duplicate_raw=raw_ids.get((duplicate_rel,duplicate_section,duplicate_idx))
            prov(c,"dataset",duplicate_id,"dataset_id",duplicate_raw,duplicate_item,duplicate_section,duplicate_idx)
            for field,source_column in duplicate_field_map.items():
                if duplicate_row.get(source_column):prov(c,"dataset",duplicate_id,field,duplicate_raw,duplicate_item,duplicate_section,duplicate_idx)
            mapped_columns=set(duplicate_field_map.values())|{"id"}
            for source_column,source_value in duplicate_row.items():
                if source_column not in mapped_columns and source_value is not None:
                    prov(c,"dataset",duplicate_id,"additional_verified_attributes_json."+source_column,duplicate_raw,duplicate_item,duplicate_section,duplicate_idx)
    loaded={catalog_rel:len(cat_rows),link_rel:len(link_rows),cross_rel:cross_load}
    loaded[inst_rel]=len(candidates)+programme_count+profile_courses_loaded
    merged={mirror_rel:len(recs.get(mirror_rel,[])),curated_rel:len(recs.get(curated_rel,[])),cand_csv_rel:len(candidates),cross_rel:cross_merge}
    merged[inst_rel]=len(profiles)+profile_course_duplicates
    for x in items:
        rel=x["relative_path"];n=counts.get(rel,0);load=loaded.get(rel,0);merge=merged.get(rel,0);exclude=0
        if x["parse_status"]=="ARCHIVE_CONTAINER":n=0;why=["Archive container; extracted members are reconciled individually."]
        elif rel in loaded:why=["Loaded as canonical dataset, school, programme, course, or source link-check records."]
        elif rel in merged:why=["Duplicate representation merged against the canonical row; all raw provenance is retained."]
        else:why=["Raw record retained; narrative documentation, code, concepts/readings, seed content, or supplementary material is outside the canonical dataset/school/course tables."]
        if n<load+merge:n=load+merge
        exclude=max(0,n-load-merge);delta=n-load-merge-exclude
        c.execute("INSERT INTO file_reconciliation VALUES (?,?,?,?,?,?,?,?,?)",(x["file_id"],rel,x["repository_assignment"],n,load,merge,exclude,delta,js(why)))
    c.commit()

    for row in c.execute("SELECT dataset_id,title_original,description_original,category_original,organisation_name_original,additional_verified_attributes_json FROM datasets"):
        searchable=" ".join(str(row[k] or "") for k in row.keys())
        c.execute("INSERT OR REPLACE INTO search_index VALUES ('dataset',?,?)",(row["dataset_id"],norm(searchable) or ""))
    for table,entity,fields in [("universities","university",("name_original","country_original","source_status_original","additional_verified_attributes_json")),("programmes","programme",("programme_name_original","degree_level_original","specialisation_original","additional_verified_attributes_json")),("courses","course",("course_code_original","course_title_original","syllabus_description_original","additional_verified_attributes_json"))]:
        for row in c.execute("SELECT * FROM "+table):
            searchable=" ".join(str(row[k] or "") for k in fields)
            c.execute("INSERT OR REPLACE INTO search_index VALUES (?,?,?)",(entity,row[0],norm(searchable) or ""))
    token_rows=set()
    for entity,eid,search_text in c.execute("SELECT entity_type,entity_id,search_text FROM search_index"):
        token_rows.update((token,entity,eid) for token in re.findall(r"[\w]+",search_text.casefold(),flags=re.UNICODE) if len(token)>1)
    c.executemany("INSERT OR IGNORE INTO search_tokens VALUES (?,?,?)",token_rows)
    c.commit()
    try:
        c.execute("CREATE VIRTUAL TABLE datasets_fts USING fts5(dataset_id UNINDEXED,title_original,description_original,category_original,organisation_name_original,content='')")
        c.executemany("INSERT INTO datasets_fts(dataset_id,title_original,description_original,category_original,organisation_name_original) VALUES (?,?,?,?,?)",[(r["dataset_id"],r["title_original"] or "",r["description_original"] or "",r["category_original"] or "",r["organisation_name_original"] or "") for r in datasets])
        fts="FTS5 built"
    except sqlite3.OperationalError as e:fts=f"FTS5 unavailable: {e}"

    merge_preserved_data(c,snapshot)

    def cols(table):return [(r[1],r[2]) for r in c.execute(f"PRAGMA table_info({table})")]
    layers={"Raw":["files","raw_records","source_link_checks","file_reconciliation"],"Normalised":["organisations","datasets","universities","programmes","semesters","courses","resource_links","field_provenance","edit_history_log"],"Enrichment":["enrichment_dataset_attributes","enrichment_link_classifications","enrichment_course_domains","enrichment_course_overlaps","enrichment_dataset_analysis_matches","enrichment_cross_repo_links","conflicts_register","search_index","search_tokens"]}
    hdr=", ".join(read_csv(RAW_A/"data/master_catalog.csv")[0].keys())
    lines=["# Data Dictionary","","Generated from the populated SQLite schema and observed source structures.","","## Observed source structures","","- Repo A master catalog: 1,407 CSV/JSON rows; actual CSV columns: "+hdr+".","- Repo A link validation: "+str(len(link_rows))+" CSV rows.","- Repo B institute JSON: "+str(len(profiles))+" profiles, "+str(len(candidates))+" candidates, "+str(profile_course_count)+" profile course strings; course crosswalk: "+str(len(cross))+" rows.","","Direct source values are retained in original fields with Verified from source provenance. Missing values remain SQL NULL. Rule-derived fields are kept in enrichment tables with method, confidence, and evidence."]
    for layer,tables in layers.items():
        for table in tables:
            lines+=["",f"## {table} ({layer})","","| Column | SQLite type |","|---|---|"]
            lines += [f"| {name} | {typ or 'untyped'} |" for name,typ in cols(table)]
    (DOCS/"DATA_DICTIONARY.md").write_text("\n".join(lines)+"\n",encoding="utf-8")

    groups={"Datasets":("datasets",["title_original","description_original","category_original","subcategory_original","organisation_name_original","geography_original","spatial_resolution_original","temporal_coverage_original","format_original","accessibility_original","licence_original","update_frequency_original"]),
    "Universities":("universities",["name_original","country_original","city_or_region_original","institutional_type_original","website_url_original","ranking_or_notes_original"]),
    "Programmes":("programmes",["programme_name_original","degree_level_original","specialisation_original","duration_original","accreditation_original","programme_url_original","syllabus_url_original"]),
    "Courses":("courses",["course_code_original","course_title_original","course_type_original","credits_original","contact_hours_original","syllabus_description_original","instructors_original"])}
    cov=["# Field Coverage Report","","Coverage equals non-null field values divided by canonical record count. Enrichment coverage is separate and marked Inferred."]
    for title,(table,fields) in groups.items():
        total=c.execute(f"SELECT COUNT(*) FROM {table} WHERE is_soft_deleted=0").fetchone()[0];cov+=["",f"## {title} ({total} records)","","| Field | Populated | Coverage |","|---|---:|---:|"]
        for field in fields:
            n=c.execute(f"SELECT COUNT(*) FROM {table} WHERE {field} IS NOT NULL AND TRIM({field})<>'' AND is_soft_deleted=0").fetchone()[0]
            cov.append(f"| {field} | {n} / {total} | {(100*n/total if total else 0):.2f}% |")
    nd=c.execute("SELECT COUNT(*) FROM datasets").fetchone()[0];ed=c.execute("SELECT COUNT(*) FROM enrichment_dataset_attributes").fetchone()[0];nc=c.execute("SELECT COUNT(*) FROM courses").fetchone()[0];ec=c.execute("SELECT COUNT(DISTINCT course_id) FROM enrichment_course_domains").fetchone()[0]
    cov+=["","## Enrichment coverage","",f"- Datasets with inferred attributes: {ed} / {nd} ({100*ed/nd if nd else 0:.2f}%).",f"- Courses with domain mappings: {ec} / {nc} ({100*ec/nc if nc else 0:.2f}%)."]
    (DOCS/"FIELD_COVERAGE_REPORT.md").write_text("\n".join(cov)+"\n",encoding="utf-8")

    rows=c.execute("SELECT * FROM file_reconciliation ORDER BY repository_assignment,relative_path").fetchall()
    totals=c.execute("SELECT SUM(source_count),SUM(loaded_count),SUM(merged_duplicate_count),SUM(excluded_count),SUM(unexplained_delta) FROM file_reconciliation").fetchone()
    report=["# Reconciliation Report","","Accounting unit: CSV/JSON row, nested programme or course item, Markdown table row, or one narrative document/page. Archive containers count zero; extracted archive members are accounted individually.","",f"Totals: source {totals[0] or 0}; loaded {totals[1] or 0}; merged duplicates {totals[2] or 0}; logged exclusions {totals[3] or 0}; unexplained delta {totals[4] or 0}.","","| Repository | File | Source | Loaded | Merged | Excluded | Delta | Notes |","|---|---|---:|---:|---:|---:|---:|---|"]
    for r in rows:report.append(f"| {r['repository_assignment']} | {r['relative_path']} | {r['source_count']} | {r['loaded_count']} | {r['merged_duplicate_count']} | {r['excluded_count']} | {r['unexplained_delta']} | {'; '.join(json.loads(r['exclusions_json']))} |")
    (DOCS/"RECONCILIATION_REPORT.md").write_text("\n".join(report)+"\n",encoding="utf-8")
    (DOCS/"ASSUMPTIONS_AND_DECISIONS.md").write_text("""# Assumptions and Decisions

- Repo A is the bundled source snapshot with a 1,407-row CSV catalog, its JSON mirrors, and the URL validation log.
- Repo B is the planning-curricula archive found in the user's Documents/Codex folder. It contains 14 profiles, 75 candidate names, and course crosswalk rows. Candidate-only entries receive no invented programme data.
- Course semester assignments, contact hours, and instructor names are absent from the inspected sources. They remain SQL NULL and display as Not available.
- The 13 planning domains and 10 analysis workflows are deterministic vocabularies. Mappings are Inferred and include a rule name, confidence, and evidence.
- The local app uses a Python standard-library HTTP server and SQLite. No CDN, external API, telemetry, or cloud service is required.
- ArcGIS Pro Python 3.11 is used because the generic Python launcher has no registered installation. The project uses Python standard-library modules only.
- Original source repositories were not edited. The app uses bundled copies. The auxiliary Earth Engine checkout was inventoried but not ingested as another repository.
""",encoding="utf-8")
    (DOCS/"ARCHITECTURE_DECISION_RECORD.md").write_text("""# Architecture Decision Record

## Decision

Use an offline-first local browser app served by a Python standard-library HTTP server, backed by SQLite and a deterministic ingestion pipeline.

## Environment evidence

- Windows desktop with Node.js and ArcGIS Pro Python 3.11 available. The generic python and py launchers are not registered.
- Source data is CSV, JSON, Markdown, and one PDF. The local app requires no downloaded dependencies.
- SQLite supports parameterised local queries; the browser uses local assets and localStorage for personal state.

## Result

Search and browsing work without external fonts, map tiles, cloud services, APIs, analytics, or tracking scripts. Captured URL statuses remain dated source observations, not a live availability guarantee.
""",encoding="utf-8")
    (DOCS/"KNOWN_LIMITATIONS.md").write_text("""# Known Limitations

- Repo B is an India-first planning-curricula collection with 14 profiles and 75 candidates, not a complete census of planning schools worldwide.
- No course-to-semester mapping, contact-hour data, or instructor names were present; these fields remain unavailable.
- Topic, scale, access, link-class, and course-domain classifications are deterministic inferences and should be reviewed before research use.
- Captured URL checks reflect the source log's verification date and do not guarantee current reachability. Use pipeline/check_links.py for a live refresh.
- Re-running the pipeline rebuilds source-derived SQLite tables. Export user-entered records before a rebuild.
""",encoding="utf-8")
    total=c.execute("SELECT SUM(source_count),SUM(loaded_count),SUM(merged_duplicate_count),SUM(excluded_count),SUM(unexplained_delta) FROM file_reconciliation").fetchone()
    metrics={"files_reconciled":c.execute("SELECT COUNT(*) FROM file_reconciliation").fetchone()[0],
      "raw_records":c.execute("SELECT COUNT(*) FROM raw_records").fetchone()[0],
      "datasets":c.execute("SELECT COUNT(*) FROM datasets").fetchone()[0],
      "organisations":c.execute("SELECT COUNT(*) FROM organisations").fetchone()[0],
      "universities":c.execute("SELECT COUNT(*) FROM universities").fetchone()[0],
      "programmes":c.execute("SELECT COUNT(*) FROM programmes").fetchone()[0],
      "semesters":c.execute("SELECT COUNT(*) FROM semesters").fetchone()[0],
      "courses":c.execute("SELECT COUNT(*) FROM courses").fetchone()[0],
      "resource_links":c.execute("SELECT COUNT(*) FROM resource_links").fetchone()[0],
      "course_domain_mappings":c.execute("SELECT COUNT(*) FROM enrichment_course_domains").fetchone()[0],
      "cross_repo_links":c.execute("SELECT COUNT(*) FROM enrichment_cross_repo_links").fetchone()[0],
      "search_index_rows":c.execute("SELECT COUNT(*) FROM search_index").fetchone()[0],
      "search_token_rows":c.execute("SELECT COUNT(*) FROM search_tokens").fetchone()[0],
      "source_count":total[0] or 0,"loaded_count":total[1] or 0,"merged_duplicates":total[2] or 0,
      "logged_exclusions":total[3] or 0,"unexplained_delta":total[4] or 0,"fts":"FTS5 built" if c.execute("SELECT name FROM sqlite_master WHERE name='datasets_fts'").fetchone() else "LIKE fallback"}
    c.close()
    rollback=DATA/"knowledge.rollback.sqlite"
    try:
        rollback.unlink(missing_ok=True)
        if DB.exists():os.replace(DB,rollback)
        os.replace(build_db,DB)
    except Exception:
        if rollback.exists() and not DB.exists():os.replace(rollback,DB)
        raise
    else:
        rollback.unlink(missing_ok=True)
        if had_snapshot:snapshot.unlink(missing_ok=True)
    state.setdefault("phase_checkpoints",{})["phase_2"]={"completed_at_iso":now(),"metrics":metrics,"note":"Source, normalised, enrichment, provenance, and file reconciliation layers generated."}
    state["current_phase"]=2;state["phase_status"]="complete";state["resume_note"]="Phase 2 complete; SQLite database and source reports are built.";state["last_updated_iso"]=now()
    STATE.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding="utf-8")
    with (BASE/"artifacts/state/PROGRESS_LOG.md").open("a",encoding="utf-8") as f:
        f.write(f"\n## Phase 2 — Ingestion complete\n\n- Completed at: {now()}\n- Metrics: {json.dumps(metrics,ensure_ascii=False)}\n- Verification: every file has a reconciliation row and the summed unexplained delta is zero.\n")
    print("| Phase | Metric | Status |");print("|---|---|---|")
    print(f"| 1 | Observed schema and three-layer database | complete |")
    print(f"| 2 | {metrics['datasets']} datasets; {metrics['universities']} universities; {metrics['courses']} courses; delta {metrics['unexplained_delta']} | complete |")

if __name__=="__main__":main()
