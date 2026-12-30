from __future__ import annotations
import csv, difflib, hashlib, io, json, os, re, sqlite3, unicodedata, uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit, urlunsplit
from extensions import ensure_extensions, personal_snapshot, sync_personal, save_collection, merge_personal_import, STATUSES
from atlas import ensure_atlas, api_get as atlas_api_get, handle_write as atlas_handle_write

BASE=Path(__file__).resolve().parents[1]
DB=Path(os.environ.get("PLANNING_KNOWLEDGE_DB",str(BASE/"data"/"knowledge.sqlite")))
WEB=BASE/"frontend"
DOMAINS={"Planning theory and history","Settlements and demography","Urban and regional planning","Transport and mobility","Housing and community planning","Environment and ecology","Climate and resilience","Infrastructure and utilities","Urban design and morphology","GIS and remote sensing","Law and governance","Economics and finance","Research methods and analytics"}
MAX_IMPORT_BYTES=5*1024*1024
ALLOWED_SCHEMES={"http","https","ftp"}
SEARCH_VOCAB=None

def now(): return datetime.now(timezone.utc).isoformat()
def norm(value):
    if value is None:return None
    s=unicodedata.normalize("NFC",str(value)).replace("\u200b","").replace("\ufeff","")
    s="".join(c for c in s if unicodedata.category(c) not in {"Cc","Cf"} or c in "\t\n\r")
    return re.sub(r"\s+"," ",s).strip().casefold() or None
def stable(*parts):
    return hashlib.sha256("|".join("" if x is None else str(x) for x in parts).encode("utf-8")).hexdigest()[:24]
def db():
    c=sqlite3.connect(DB,timeout=8)
    c.row_factory=sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c
def jsonable(row): return dict(row) if row is not None else None
def source_object(row):
    obj=dict(row)
    obj["related_urls"]=json.loads(obj.pop("related_urls_json") or "[]")
    obj["keywords"]=json.loads(obj.pop("keywords_json") or "[]")
    return obj
def valid_url(value):
    try:
        p=urlsplit((value or "").strip())
        return p.scheme.lower() in ALLOWED_SCHEMES and bool(p.netloc) and not any(c.isspace() for c in value)
    except Exception:return False
def normal_url(value):
    try:
        p=urlsplit(value.strip());host=(p.hostname or "").lower();port=p.port
        net=host+(f":{port}" if port and port not in (80,443) else "")
        return urlunsplit((p.scheme.lower(),net,re.sub(r"/{2,}","/",p.path or "").rstrip("/"),p.query,""))
    except Exception:return value.strip()
def completeness(row):
    fields=["title_original","description_original","category_original","subcategory_original","organisation_name_original","geography_original","spatial_resolution_original","temporal_coverage_original","format_original","accessibility_original","licence_original","update_frequency_original"]
    count=sum(1 for f in fields if row.get(f) is not None and str(row[f]).strip())
    return count, round(100*count/len(fields),2)
def classification(url):
    lo=url.lower()
    if re.search(r"\.(zip|csv|tsv|shp|gpkg|geojson|tif|tiff|pdf|xlsx|json)(?:$|[?#])",lo):return "Downloadable Data File"
    if any(x in lo for x in ("wms","wfs","wmts","arcgis/rest","tiles","/xyz")):return "Web Service (WMS/WFS/WMTS/ArcGIS REST/XYZ)"
    if any(x in lo for x in ("/api","api.","graphql","opendap")):return "API Endpoint"
    if any(x in lo for x in ("catalog","dataset","collections","data.gov","earthengine")):return "Data Portal / Catalog"
    return "Informational / Institutional Page"
def rebuild_fts(c):
    global SEARCH_VOCAB
    SEARCH_VOCAB=None
    c.execute("DELETE FROM search_index")
    c.execute("DELETE FROM search_tokens")
    rows=[]
    for r in c.execute("SELECT dataset_id,title_original,description_original,category_original,organisation_name_original,additional_verified_attributes_json FROM datasets WHERE is_soft_deleted=0").fetchall():
        value=" ".join(str(r[k] or "") for k in r.keys())
        rows.append(("dataset",r["dataset_id"],norm(value) or ""))
    for table,entity,fields in [("universities","university",("name_original","country_original","source_status_original","additional_verified_attributes_json")),("programmes","programme",("programme_name_original","degree_level_original","specialisation_original","additional_verified_attributes_json")),("courses","course",("course_code_original","course_title_original","syllabus_description_original","additional_verified_attributes_json"))]:
        for r in c.execute("SELECT * FROM "+table+" WHERE is_soft_deleted=0").fetchall():
            value=" ".join(str(r[k] or "") for k in fields)
            rows.append((entity,r[0],norm(value) or ""))
    c.executemany("INSERT INTO search_index VALUES (?,?,?)",rows)
    tokens=set()
    for entity,eid,search_text in c.execute("SELECT entity_type,entity_id,search_text FROM search_index").fetchall():
        tokens.update((token,entity,eid) for token in re.findall(r"[\w]+",search_text.casefold(),flags=re.UNICODE) if len(token)>1)
    c.executemany("INSERT INTO search_tokens VALUES (?,?,?)",tokens)
    try:
        c.execute("DELETE FROM datasets_fts")
        c.execute("INSERT INTO datasets_fts(dataset_id,title_original,description_original,category_original,organisation_name_original) SELECT dataset_id,COALESCE(title_original,''),COALESCE(description_original,''),COALESCE(category_original,''),COALESCE(organisation_name_original,'') FROM datasets WHERE is_soft_deleted=0")
    except sqlite3.OperationalError:
        pass

def index_entity(c,entity_type,entity_id):
    global SEARCH_VOCAB
    SEARCH_VOCAB=None
    specs={
        "dataset":("datasets","dataset_id",("title_original","description_original","category_original","organisation_name_original","additional_verified_attributes_json")),
        "university":("universities","university_id",("name_original","country_original","source_status_original","additional_verified_attributes_json")),
        "programme":("programmes","programme_id",("programme_name_original","degree_level_original","specialisation_original","additional_verified_attributes_json")),
        "course":("courses","course_id",("course_code_original","course_title_original","syllabus_description_original","additional_verified_attributes_json"))}
    table,key,fields=specs[entity_type]
    row=c.execute("SELECT * FROM "+table+" WHERE "+key+"=?",(entity_id,)).fetchone()
    c.execute("DELETE FROM search_tokens WHERE entity_type=? AND entity_id=?",(entity_type,entity_id))
    c.execute("DELETE FROM search_index WHERE entity_type=? AND entity_id=?",(entity_type,entity_id))
    if not row or ("is_soft_deleted" in row.keys() and row["is_soft_deleted"]):return
    value=norm(" ".join(str(row[k] or "") for k in fields)) or ""
    c.execute("INSERT INTO search_index VALUES (?,?,?)",(entity_type,entity_id,value))
    tokens={(token,entity_type,entity_id) for token in re.findall(r"[\w]+",value.casefold(),flags=re.UNICODE) if len(token)>1}
    c.executemany("INSERT INTO search_tokens VALUES (?,?,?)",tokens)

def search_vocabulary(c):
    global SEARCH_VOCAB
    if SEARCH_VOCAB is None:SEARCH_VOCAB={r[0] for r in c.execute("SELECT DISTINCT token FROM search_tokens")}
    return SEARCH_VOCAB

def user_raw(c,payload):
    rid="raw-user-"+uuid.uuid4().hex
    c.execute("INSERT INTO raw_records VALUES (?,?,?,?,?,?,?,?,?)",(rid,"user", "user_added","user_entry",now(),None,json.dumps(payload,ensure_ascii=False), "[]",now()))
    return rid
def add_provenance(c,dataset_id,field,raw_id):
    pid="prov-user-"+uuid.uuid4().hex
    c.execute("INSERT INTO field_provenance VALUES (?,?,?,?,?,?,?,?,?,?,?)",(pid,"dataset",dataset_id,field,raw_id,"user","user_added","user_entry",now(),"Verified from source",now()))
def add_link(c,dataset_id,url,anchor):
    if not valid_url(url):return
    nu=normal_url(url);lid="link-"+stable("dataset",dataset_id,nu)
    c.execute("INSERT OR IGNORE INTO resource_links VALUES (?,?,?,?,?,?,?,?,?,?,?)",(lid,"dataset",dataset_id,url,nu,anchor,"user_added",None,"NOT_YET_CHECKED",None,None))
    method="url_pattern_classifier_v1";cls=classification(url);confidence=.9
    c.execute("INSERT OR IGNORE INTO enrichment_link_classifications VALUES (?,?,?,?,?,?)",(lid,cls,"Inferred",method,confidence,json.dumps([urlsplit(url).path],ensure_ascii=False)))

def insert_dataset(c,body,origin="user"):
    title=body.get("title_original") or body.get("name") or body.get("title")
    if not title or not str(title).strip():raise ValueError("A dataset title/name is required.")
    did=body.get("dataset_id") or "user-"+uuid.uuid4().hex
    fields={
      "title_original":str(title),"title_normalised":norm(title),
      "description_original":body.get("description_original") or body.get("description"),
      "category_original":body.get("category_original") or body.get("category"),
      "subcategory_original":body.get("subcategory_original") or body.get("subcategory") or body.get("sub_category"),
      "organisation_name_original":body.get("organisation_name_original") or body.get("organisation") or body.get("provider_custodian"),
      "geography_original":body.get("geography_original") or body.get("geography") or body.get("spatial_coverage"),
      "spatial_resolution_original":body.get("spatial_resolution_original") or body.get("spatial_resolution"),
      "temporal_coverage_original":body.get("temporal_coverage_original") or body.get("temporal_coverage") or body.get("temporal_resolution_and_coverage"),
      "format_original":body.get("format_original") or body.get("format"),
      "accessibility_original":body.get("accessibility_original") or body.get("access_method"),
      "licence_original":body.get("licence_original") or body.get("licence") or body.get("licence_and_cost"),
      "update_frequency_original":body.get("update_frequency_original") or body.get("update_frequency")}
    organisation=fields["organisation_name_original"]
    oid=stable("org-",norm(organisation)) if organisation else None
    if organisation:c.execute("INSERT OR IGNORE INTO organisations VALUES (?,?,?,?,?,?)",(oid,organisation,norm(organisation),None,None,None))
    count,score_value=completeness(fields)
    mapped_keys={"dataset_id","title_original","title","name","description_original","description","category_original","category","subcategory_original","subcategory","sub_category","organisation_name_original","organisation","provider_custodian","geography_original","geography","spatial_coverage","spatial_resolution_original","spatial_resolution","temporal_coverage_original","temporal_coverage","temporal_resolution_and_coverage","format_original","format","accessibility_original","access_method","licence_original","licence","licence_and_cost","update_frequency_original","update_frequency"}
    extra={k:v for k,v in body.items() if k not in mapped_keys and v is not None}
    c.execute("""INSERT INTO datasets(dataset_id,title_original,title_normalised,description_original,category_original,subcategory_original,organisation_id,organisation_name_original,geography_original,spatial_resolution_original,temporal_coverage_original,format_original,accessibility_original,licence_original,update_frequency_original,additional_verified_attributes_json,completeness_score,verified_field_count,inferred_field_count,is_soft_deleted,created_at_iso,updated_at_iso,origin)
    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0,0,?,?,?)""",(did,fields["title_original"],fields["title_normalised"],fields["description_original"],fields["category_original"],fields["subcategory_original"],oid,organisation,fields["geography_original"],fields["spatial_resolution_original"],fields["temporal_coverage_original"],fields["format_original"],fields["accessibility_original"],fields["licence_original"],fields["update_frequency_original"],json.dumps(extra,ensure_ascii=False),score_value,count,now(),now(),origin))
    rid=user_raw(c,body)
    for field,value in fields.items():
        if value is not None:add_provenance(c,did,field,rid)
    for key in ("access_url","source_metadata_url","url"):
        u=body.get(key)
        if u:add_link(c,did,str(u),fields["title_original"])
    index_entity(c,"dataset",did)
    return did

def csv_preview(c,text):
    if len(text.encode("utf-8"))>MAX_IMPORT_BYTES:raise ValueError("CSV exceeds 5 MB.")
    reader=csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:raise ValueError("CSV needs a header row.")
    rows=list(reader)
    if len(rows)>5000:raise ValueError("Import is limited to 5,000 rows per batch.")
    errors=[];new=[];duplicates=[];conflicts=[];seen={}
    for line,row in enumerate(rows,2):
        title=row.get("name") or row.get("title") or row.get("title_original")
        if not title or not title.strip():errors.append({"row":line,"message":"Missing name/title"});continue
        org=row.get("provider_custodian") or row.get("organisation_name_original") or ""
        batch_key=(norm(title),norm(org) or "")
        if batch_key in seen:
            duplicates.append({"row":line,"existing_id":"batch-row-"+str(seen[batch_key]),"title":title,"duplicate_within_batch":True});continue
        seen[batch_key]=line
        hit=c.execute("SELECT dataset_id,additional_verified_attributes_json FROM datasets WHERE title_normalised=? AND COALESCE(LOWER(organisation_name_original),'')=LOWER(?) AND is_soft_deleted=0",(norm(title),org)).fetchone()
        if hit:
            oldextra=json.loads(hit["additional_verified_attributes_json"] or "{}")
            oldurl=oldextra.get("access_url")
            newurl=row.get("access_url")
            if oldurl and newurl and normal_url(oldurl)!=normal_url(newurl):conflicts.append({"row":line,"existing_id":hit["dataset_id"],"field":"access_url","existing":oldurl,"incoming":newurl})
            else:duplicates.append({"row":line,"existing_id":hit["dataset_id"],"title":title})
        else:new.append({"row":line,"title":title})
    return {"rows":len(rows),"valid":len(rows)-len(errors),"new":len(new),"duplicates":duplicates,"conflicts":conflicts,"errors":errors,"headers":reader.fieldnames}

class Handler(BaseHTTPRequestHandler):
    server_version="PlanningKnowledge/1.0"
    def log_message(self,format,*args):pass
    def send_json(self,obj,status=200):
        data=json.dumps(obj,ensure_ascii=False).encode("utf-8")
        self.send_response(status);self.send_header("Content-Type","application/json; charset=utf-8");self.send_header("Content-Length",str(len(data)));self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(data)
    def send_text(self,text,content_type="text/plain; charset=utf-8",status=200):
        data=text.encode("utf-8");self.send_response(status);self.send_header("Content-Type",content_type);self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
    def send_bytes(self,data,content_type="application/octet-stream",filename=None):
        self.send_response(200);self.send_header("Content-Type",content_type);self.send_header("Content-Length",str(len(data)));self.send_header("Cache-Control","no-store")
        if filename:self.send_header("Content-Disposition",f'attachment; filename="{filename}"')
        self.end_headers();self.wfile.write(data)
    def body(self):
        length=int(self.headers.get("Content-Length","0"))
        if length>MAX_IMPORT_BYTES+4096:raise ValueError("Request body is too large.")
        return json.loads(self.rfile.read(length).decode("utf-8"))
    def do_HEAD(self):
        u=urlsplit(self.path);route=u.path
        if route=="/api/health":
            self.send_response(200);self.send_header("Content-Type","application/json; charset=utf-8");self.end_headers();return
        if route=="/":route="/frontend/index.html"
        elif route=="/sw.js":route="/frontend/sw.js"
        elif route=="/manifest.webmanifest":route="/frontend/manifest.webmanifest"
        elif route=="/.well-known/assetlinks.json":route="/frontend/.well-known/assetlinks.json"
        rel=unquote(route.lstrip("/"))
        path=(BASE/rel).resolve()
        if (BASE.resolve() in path.parents or path==BASE.resolve()) and path.is_file():
            self.send_response(200);self.send_header("Content-Length",str(path.stat().st_size));self.end_headers();return
        self.send_response(404);self.end_headers()
    def do_GET(self):
        u=urlsplit(self.path);q=parse_qs(u.query);route=u.path
        try:
            if route=="/api/health":return self.send_json({"ok":True,"status":"healthy"})
            if route.startswith("/api/"):return self.api_get(route,q)
            if route=="/":route="/frontend/index.html"
            elif route=="/sw.js":route="/frontend/sw.js"
            elif route=="/manifest.webmanifest":route="/frontend/manifest.webmanifest"
            elif route=="/.well-known/assetlinks.json":route="/frontend/.well-known/assetlinks.json"
            rel=unquote(route.lstrip("/"))
            path=(BASE/rel).resolve()
            if BASE.resolve() not in path.parents and path!=BASE.resolve():return self.send_text("Not found",status=404)
            if not path.is_file():return self.send_text("Not found",status=404)
            mime_by_suffix={
                ".html":"text/html; charset=utf-8", ".css":"text/css; charset=utf-8",
                ".js":"application/javascript; charset=utf-8", ".json":"application/json; charset=utf-8",
                ".svg":"image/svg+xml", ".jpg":"image/jpeg", ".jpeg":"image/jpeg",
                ".png":"image/png", ".webp":"image/webp", ".ico":"image/x-icon",
                ".geojson":"application/geo+json; charset=utf-8",
                ".webmanifest":"application/manifest+json; charset=utf-8",
            }
            mime=mime_by_suffix.get(path.suffix.lower(),"application/octet-stream")
            data=path.read_bytes();self.send_response(200);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(data)));self.send_header("X-Content-Type-Options","nosniff");self.send_header("Cache-Control","no-store")
            if route=="/frontend/sw.js":self.send_header("Service-Worker-Allowed","/")
            self.end_headers();self.wfile.write(data)
        except Exception as e:self.send_json({"error":str(e)},500)
    def api_get(self,route,q):
        c=db()
        try:
            if route.startswith("/api/atlas/"):
                payload,status=atlas_api_get(c,route,q)
                return self.send_json(payload,status)
            if route=="/api/planning-sources":
                where=[];params=[]
                term=q.get("q",[""])[0].strip()
                if term:
                    like=f"%{term}%";where.append("(title LIKE ? OR publisher LIKE ? OR category LIKE ? OR geography LIKE ? OR planning_guidance LIKE ? OR keywords_json LIKE ?)");params.extend([like]*6)
                source_filters={"category":"category","geography":"geography","license":"reuse","format":"formats","access":"access_notes","status":"verification_status"}
                for key,column in source_filters.items():
                    value=q.get(key,[""])[0].strip()
                    if value:where.append(f"COALESCE({column},'') LIKE ?");params.append(f"%{value}%")
                clause=(" WHERE "+" AND ".join(where)) if where else ""
                rows=c.execute("SELECT * FROM planning_sources"+clause+" ORDER BY title COLLATE NOCASE LIMIT 500",params).fetchall()
                all_rows=c.execute("SELECT category,geography,reuse,formats,access_notes,verification_status FROM planning_sources ORDER BY title").fetchall()
                facets={key:sorted({str(r[key]).strip() for r in all_rows if r[key]}) for key in ("category","geography","reuse","formats","access_notes","verification_status")}
                return self.send_json({"items":[source_object(x) for x in rows],"total":len(rows),"facets":facets})
            if route=="/api/health":return self.send_json({"ok":True,"status":"healthy"})
            if route=="/api/personal":return self.send_json(personal_snapshot(c))
            if route=="/api/personal/export.json":
                payload={"format":"planning-personal-library","version":1,"exported_at":now(),**personal_snapshot(c)}
                data=json.dumps(payload,ensure_ascii=False,indent=2).encode("utf-8")
                return self.send_bytes(data,"application/json; charset=utf-8","planning-personal-library.json")
            if route=="/api/personal/export.csv":
                library=personal_snapshot(c);out=io.StringIO(newline="");writer=csv.writer(out)
                writer.writerow(["record_type","item_type","item_id","label","collection_name","notes","tags","saved_or_created_at"])
                def csv_cell(value):
                    value="" if value is None else str(value)
                    return "'"+value if value[:1] in {"=","+","-","@","\t","\r"} else value
                for item in library["bookmarks"]:
                    writer.writerow(["favourite",csv_cell(item["type"]),csv_cell(item["id"]),csv_cell(item["label"]),"","","",csv_cell(item["at"])])
                for collection in library["collections"]:
                    tags=", ".join(collection.get("tags") or [])
                    writer.writerow(["collection","",csv_cell(collection["id"]),csv_cell(collection["name"]),csv_cell(collection["name"]),csv_cell(collection.get("notes")),csv_cell(tags),csv_cell(collection.get("created_at"))])
                    for item in collection.get("items") or []:
                        writer.writerow(["collection item",csv_cell(item["type"]),csv_cell(item["id"]),csv_cell(item["label"]),csv_cell(collection["name"]),csv_cell(collection.get("notes")),csv_cell(tags),""])
                data=("\ufeff"+out.getvalue()).encode("utf-8")
                return self.send_bytes(data,"text/csv; charset=utf-8","planning-personal-library.csv")
            if route=="/api/backup.sqlite":
                folder=BASE/"artifacts"/"backups";folder.mkdir(parents=True,exist_ok=True)
                stamp=datetime.now().strftime("%Y%m%d_%H%M%S");path=folder/f"planning-knowledge-backup_{stamp}.sqlite3"
                target=sqlite3.connect(path);c.backup(target);target.close()
                return self.send_bytes(path.read_bytes(),"application/vnd.sqlite3",path.name)
            if route=="/api/summary":
                obj={}
                for table in ("datasets","organisations","universities","programmes","semesters","courses","resource_links","conflicts_register"):
                    obj[table]=c.execute(f"SELECT COUNT(*) FROM {table}"+(" WHERE is_soft_deleted=0" if table in {"datasets","universities","programmes","courses"} else "")).fetchone()[0]
                obj["open_conflicts"]=c.execute("SELECT COUNT(*) FROM conflicts_register WHERE resolution_status='OPEN'").fetchone()[0]
                obj["planning_sources"]=c.execute("SELECT COUNT(*) FROM planning_sources").fetchone()[0]
                obj["sources_pending_review"]=c.execute("SELECT COUNT(*) FROM planning_sources WHERE verification_status<>'Verified'").fetchone()[0]
                obj["favourites"]=c.execute("SELECT COUNT(*) FROM user_favourites").fetchone()[0]
                obj["checked_links"]=c.execute("SELECT COUNT(*) FROM resource_links WHERE link_health_status<>'NOT_YET_CHECKED'").fetchone()[0]
                obj["db_mode"]="SQLite · local";return self.send_json(obj)
            if route=="/api/datasets":
                page=max(1,int(q.get("page",["1"])[0]));size=min(100,max(10,int(q.get("page_size",["30"])[0])))
                where=["d.is_soft_deleted=0"];params=[]
                term=q.get("q",[""])[0].strip()
                if term:where.append("(d.title_original LIKE ? OR d.description_original LIKE ? OR d.category_original LIKE ? OR d.organisation_name_original LIKE ?)");params += [f"%{term}%"]*4
                filter_cols={"category":"d.category_original","geography":"d.geography_original","planning_discipline":"ea.planning_discipline","data_type":"ea.data_type","spatial_resolution":"d.spatial_resolution_original","temporal_coverage":"d.temporal_coverage_original","format":"d.format_original","organisation":"d.organisation_name_original","accessibility":"d.accessibility_original","licence":"d.licence_original"}
                for key,col in filter_cols.items():
                    val=q.get(key,[""])[0]
                    if val:where.append(f"COALESCE({col},'')=?");params.append("" if val=="__NA__" else val)
                resource_type=q.get("resource_type",[""])[0]
                if resource_type:
                    where.append("EXISTS(SELECT 1 FROM resource_links rl JOIN enrichment_link_classifications lc ON lc.link_id=rl.link_id WHERE rl.parent_entity_type='dataset' AND rl.parent_entity_id=d.dataset_id AND lc.classification=?)");params.append(resource_type)
                scope=q.get("scope",[""])[0].strip().lower()
                if scope=="india":
                    where.append("(LOWER(COALESCE(d.geography_original,'')) LIKE '%india%' OR LOWER(COALESCE(d.geography_original,'')) LIKE '%bengaluru%' OR LOWER(COALESCE(d.geography_original,'')) LIKE '%mumbai%' OR LOWER(COALESCE(d.geography_original,'')) LIKE '%delhi%' OR LOWER(COALESCE(d.geography_original,'')) LIKE '%chennai%' OR LOWER(COALESCE(d.geography_original,'')) LIKE '%ahmedabad%' OR LOWER(COALESCE(d.geography_original,'')) LIKE '%pune%' OR LOWER(COALESCE(d.geography_original,'')) LIKE '%hyderabad%')")
                elif scope=="city":
                    where.append("(LOWER(COALESCE(d.geography_original,'')) LIKE '%new york%' OR LOWER(COALESCE(d.geography_original,'')) LIKE '%chicago%' OR LOWER(COALESCE(d.geography_original,'')) LIKE '%san francisco%' OR LOWER(COALESCE(d.geography_original,'')) LIKE '%singapore%' OR LOWER(COALESCE(d.geography_original,'')) LIKE '%city%' OR LOWER(COALESCE(d.geography_original,'')) LIKE '%metro%' OR LOWER(COALESCE(d.geography_original,'')) LIKE '%county%')")
                clause=" AND ".join(where)
                total=c.execute(f"SELECT COUNT(*) FROM datasets d LEFT JOIN enrichment_dataset_attributes ea ON ea.dataset_id=d.dataset_id WHERE {clause}",params).fetchone()[0]
                dataset_sorts={"title":"d.title_normalised ASC","completeness":"d.completeness_score DESC,d.title_normalised ASC","links":"link_count DESC,d.title_normalised ASC","updated":"d.updated_at_iso DESC,d.title_normalised ASC"}
                dataset_order=dataset_sorts.get(q.get("sort",["title"])[0],dataset_sorts["title"])
                rows=c.execute(f"""SELECT d.dataset_id,d.title_original,d.description_original,d.category_original,d.subcategory_original,d.organisation_name_original,d.geography_original,d.spatial_resolution_original,d.temporal_coverage_original,d.format_original,d.accessibility_original,d.licence_original,d.completeness_score,d.verified_field_count,d.inferred_field_count,d.additional_verified_attributes_json,
                ea.planning_discipline,ea.data_type,ea.spatial_scale_bucket,ea.spatial_resolution_bucket,ea.confidence_score AS inference_confidence,
                (SELECT COUNT(*) FROM resource_links l WHERE l.parent_entity_type='dataset' AND l.parent_entity_id=d.dataset_id) link_count
                FROM datasets d LEFT JOIN enrichment_dataset_attributes ea ON ea.dataset_id=d.dataset_id WHERE {clause}
                ORDER BY {dataset_order} LIMIT ? OFFSET ?""",params+[size,(page-1)*size]).fetchall()
                cats=[r[0] or "Not available" for r in c.execute("SELECT DISTINCT category_original FROM datasets ORDER BY category_original")]
                facet_columns={"category":"d.category_original","geography":"d.geography_original","spatial_resolution":"d.spatial_resolution_original","temporal_coverage":"d.temporal_coverage_original","format":"d.format_original","accessibility":"d.accessibility_original","licence":"d.licence_original","organisation":"d.organisation_name_original","planning_discipline":"ea.planning_discipline","data_type":"ea.data_type"}
                facets={key:[r[0] for r in c.execute(f"SELECT DISTINCT COALESCE({column},'Not available') FROM datasets d LEFT JOIN enrichment_dataset_attributes ea ON ea.dataset_id=d.dataset_id WHERE d.is_soft_deleted=0 ORDER BY 1 LIMIT 400")] for key,column in facet_columns.items()}
                facets["resource_type"]=[r[0] for r in c.execute("SELECT DISTINCT COALESCE(lc.classification,'Not available') FROM resource_links rl LEFT JOIN enrichment_link_classifications lc ON lc.link_id=rl.link_id WHERE rl.parent_entity_type='dataset' ORDER BY 1 LIMIT 200")]
                return self.send_json({"total":total,"page":page,"page_size":size,"pages":(total+size-1)//size,"items":[dict(x) for x in rows],"categories":cats,"facets":facets})
            if route=="/api/universities":
                where=["u.is_soft_deleted=0"];params=[];term=q.get("q",[""])[0].strip()
                if term:where.append("(u.name_original LIKE ? OR u.country_original LIKE ? OR EXISTS(SELECT 1 FROM programmes p WHERE p.university_id=u.university_id AND p.programme_name_original LIKE ?))");params += [f"%{term}%"]*3
                country=q.get("country",[""])[0]
                if country:where.append("COALESCE(u.country_original,'')=?");params.append("" if country=="__NA__" else country)
                level=q.get("degree",[""])[0]
                if level:where.append("EXISTS(SELECT 1 FROM programmes p WHERE p.university_id=u.university_id AND p.degree_level_original LIKE ?)");params.append(f"%{level}%")
                programme=q.get("programme",[""])[0]
                if programme:where.append("EXISTS(SELECT 1 FROM programmes p WHERE p.university_id=u.university_id AND p.programme_name_original LIKE ?)");params.append(f"%{programme}%")
                specialisation=q.get("specialisation",[""])[0]
                if specialisation:where.append("EXISTS(SELECT 1 FROM programmes p WHERE p.university_id=u.university_id AND p.specialisation_original LIKE ?)");params.append(f"%{specialisation}%")
                clause=" AND ".join(where);total=c.execute(f"SELECT COUNT(*) FROM universities u WHERE {clause}",params).fetchone()[0]
                rows=c.execute(f"""SELECT u.*, (SELECT COUNT(*) FROM programmes p WHERE p.university_id=u.university_id) programme_count,
                (SELECT COUNT(*) FROM courses co WHERE co.university_id=u.university_id) course_count
                FROM universities u WHERE {clause} ORDER BY u.name_normalised LIMIT 500""",params).fetchall()
                countries=[r[0] or "Not available" for r in c.execute("SELECT DISTINCT country_original FROM universities ORDER BY country_original")]
                return self.send_json({"total":total,"items":[dict(x) for x in rows],"countries":countries})
            if route=="/api/courses":
                term=q.get("q",[""])[0].strip();where=["co.is_soft_deleted=0"];params=[]
                if term:where.append("(co.course_title_original LIKE ? OR co.course_code_original LIKE ? OR co.syllabus_description_original LIKE ? OR u.name_original LIKE ?)");params += [f"%{term}%"]*4
                clause=" AND ".join(where)
                rows=c.execute(f"""SELECT co.*,u.name_original university_name,u.country_original,p.programme_name_original,
                sem.semester_label_original semester_label,
                GROUP_CONCAT(ed.domain_name,'; ') domains
                FROM courses co JOIN universities u ON u.university_id=co.university_id LEFT JOIN programmes p ON p.programme_id=co.programme_id
                LEFT JOIN semesters sem ON sem.semester_id=co.semester_id
                LEFT JOIN enrichment_course_domains ed ON ed.course_id=co.course_id WHERE {clause}
                GROUP BY co.course_id ORDER BY u.name_normalised,co.course_title_normalised LIMIT 10000""",params).fetchall()
                return self.send_json({"items":[dict(x) for x in rows]})
            if route=="/api/search":
                term=q.get("q",[""])[0].strip()
                if not term:return self.send_json({"query":"","datasets":[],"universities":[],"programmes":[],"courses":[],"planning_sources":[],"cross_links":[],"suggestions":[]})
                def collect(search_term):
                    pattern=f"%{search_term.casefold()}%"
                    ds=c.execute("SELECT d.dataset_id,d.title_original,d.category_original,d.geography_original,d.organisation_name_original FROM datasets d JOIN search_index si ON si.entity_type='dataset' AND si.entity_id=d.dataset_id WHERE d.is_soft_deleted=0 AND si.search_text LIKE ? LIMIT 50",(pattern,)).fetchall()
                    un=c.execute("SELECT u.university_id,u.name_original,u.country_original,u.source_status_original FROM universities u JOIN search_index si ON si.entity_type='university' AND si.entity_id=u.university_id WHERE u.is_soft_deleted=0 AND si.search_text LIKE ? LIMIT 50",(pattern,)).fetchall()
                    pr=c.execute("SELECT p.programme_id,p.university_id,p.programme_name_original,u.name_original university_name,u.country_original FROM programmes p JOIN universities u ON u.university_id=p.university_id JOIN search_index si ON si.entity_type='programme' AND si.entity_id=p.programme_id WHERE si.search_text LIKE ? LIMIT 50",(pattern,)).fetchall()
                    co=c.execute("SELECT co.course_id,co.course_code_original,co.course_title_original,u.name_original university_name,u.country_original FROM courses co JOIN universities u ON u.university_id=co.university_id JOIN search_index si ON si.entity_type='course' AND si.entity_id=co.course_id WHERE si.search_text LIKE ? LIMIT 50",(pattern,)).fetchall()
                    links=c.execute("SELECT x.dataset_id,d.title_original dataset_title,x.course_id,co.course_title_original,u.name_original university_name,x.topic_id,x.confidence_score,x.matching_terms_json FROM enrichment_cross_repo_links x JOIN datasets d ON d.dataset_id=x.dataset_id JOIN courses co ON co.course_id=x.course_id JOIN universities u ON u.university_id=co.university_id WHERE x.topic_id LIKE ? OR x.matching_terms_json LIKE ? ORDER BY x.confidence_score DESC LIMIT 60",(pattern,pattern)).fetchall()
                    return ds,un,pr,co,links
                ds,un,pr,co,links=collect(term); corrected=None
                if not (ds or un or pr or co):
                    vocab=search_vocabulary(c)
                    words=re.findall(r"[a-z0-9]+",term.casefold());fixed=[]
                    for word in words:
                        candidates=(token for token in vocab if token[:1]==word[:1] and abs(len(token)-len(word))<=2)
                        match=difflib.get_close_matches(word,candidates,n=1,cutoff=.76) if len(word)>=4 and word not in vocab else []
                        fixed.append(match[0] if match else word)
                    candidate=" ".join(fixed)
                    if candidate.casefold()!=term.casefold():
                        alt=collect(candidate)
                        if any(alt[:4]):ds,un,pr,co,links=alt;corrected=candidate
                source_pattern=f"%{(corrected or term).casefold()}%"
                source_rows=c.execute("SELECT source_id,title,publisher,category,landing_url,verification_status,geography,formats,planning_guidance FROM planning_sources WHERE lower(title) LIKE ? OR lower(publisher) LIKE ? OR lower(category) LIKE ? OR lower(geography) LIKE ? OR lower(planning_guidance) LIKE ? OR lower(keywords_json) LIKE ? ORDER BY title COLLATE NOCASE LIMIT 30",(source_pattern,)*6).fetchall()
                match_type="Fuzzy Typo Fallback" if corrected else "Direct Match"
                terms=re.findall(r"[\w-]+",(corrected or term).casefold())
                def explain(rows,fields):
                    return [{**dict(x),"match_explanation":{"matched_fields":fields,"matched_terms":terms,"match_type":match_type,"corrected_query":corrected}} for x in rows]
                suggestions=[]
                if not (ds or un or pr or co or source_rows):
                    suggestions=["Urban Climate","Transportation Planning","Remote Sensing"]
                payload={"query":term,"datasets":explain(ds,["title_original","description_original","category_original","organisation_name_original","additional_verified_attributes_json"]),"universities":explain(un,["name_original","country_original","additional_verified_attributes_json"]),"programmes":explain(pr,["programme_name_original","degree_level_original","specialisation_original"]),"courses":explain(co,["course_code_original","course_title_original","syllabus_description_original"]),"planning_sources":[dict(x) for x in source_rows],"cross_links":[dict(x) for x in links],"suggestions":suggestions,"match_type":match_type,"corrected_query":corrected}
                return self.send_json(payload)
            if route=="/api/detail":
                typ=q.get("type",[""])[0];eid=q.get("id",[""])[0]
                if typ=="dataset":
                    row=c.execute("SELECT * FROM datasets WHERE dataset_id=?",(eid,)).fetchone()
                    if not row:return self.send_json({"error":"Record not found"},404)
                    obj=dict(row);obj["additional_verified_attributes_json"]=json.loads(obj.get("additional_verified_attributes_json") or "{}")
                    obj["links"]=[dict(x) for x in c.execute("SELECT l.*,e.classification,e.confidence_score FROM resource_links l LEFT JOIN enrichment_link_classifications e ON e.link_id=l.link_id WHERE parent_entity_type='dataset' AND parent_entity_id=?",(eid,))]
                    obj["provenance"]=[dict(x) for x in c.execute("SELECT * FROM field_provenance WHERE entity_type='dataset' AND entity_id=? ORDER BY relative_path,row_or_page_ref",(eid,))]
                    obj["enrichment"]=jsonable(c.execute("SELECT * FROM enrichment_dataset_attributes WHERE dataset_id=?",(eid,)).fetchone())
                    obj["analysis_matches"]=[dict(x) for x in c.execute("SELECT * FROM enrichment_dataset_analysis_matches WHERE dataset_id=? ORDER BY confidence_score DESC",(eid,))]
                    return self.send_json(obj)
                if typ=="university":
                    row=c.execute("SELECT * FROM universities WHERE university_id=?",(eid,)).fetchone()
                    if not row:return self.send_json({"error":"Record not found"},404)
                    obj=dict(row);obj["additional_verified_attributes_json"]=json.loads(obj.get("additional_verified_attributes_json") or "{}")
                    obj["programmes"]=[dict(x) for x in c.execute("SELECT * FROM programmes WHERE university_id=?",(eid,))]
                    obj["courses"]=[dict(x) for x in c.execute("""SELECT co.*,sem.semester_label_original,sem.semester_sequence_num,
                      GROUP_CONCAT(ed.domain_name,'; ') domains FROM courses co
                      LEFT JOIN semesters sem ON sem.semester_id=co.semester_id
                      LEFT JOIN enrichment_course_domains ed ON ed.course_id=co.course_id
                      WHERE co.university_id=? GROUP BY co.course_id
                      ORDER BY COALESCE(sem.semester_sequence_num,999),co.course_title_normalised""",(eid,))]
                    obj["links"]=[dict(x) for x in c.execute("SELECT * FROM resource_links WHERE parent_entity_type='university' AND parent_entity_id=?",(eid,))]
                    return self.send_json(obj)
                if typ=="course":
                    row=c.execute("""SELECT co.*,u.name_original university_name,u.country_original,
                      p.programme_name_original,sem.semester_label_original,sem.semester_sequence_num,
                      GROUP_CONCAT(ed.domain_name,'; ') domains
                      FROM courses co JOIN universities u ON u.university_id=co.university_id
                      LEFT JOIN programmes p ON p.programme_id=co.programme_id
                      LEFT JOIN semesters sem ON sem.semester_id=co.semester_id
                      LEFT JOIN enrichment_course_domains ed ON ed.course_id=co.course_id
                      WHERE co.course_id=? GROUP BY co.course_id""",(eid,)).fetchone()
                    if not row:return self.send_json({"error":"Course not found"},404)
                    obj=dict(row)
                    obj["links"]=[dict(x) for x in c.execute("SELECT * FROM resource_links WHERE parent_entity_type='university' AND parent_entity_id=?",(obj["university_id"],))]
                    return self.send_json(obj)
                if typ=="planning_source":
                    row=c.execute("SELECT * FROM planning_sources WHERE source_id=?",(eid,)).fetchone()
                    if not row:return self.send_json({"error":"Source not found"},404)
                    obj=source_object(row)
                    if obj.get("related_dataset_id"):
                        linked=c.execute("SELECT dataset_id,title_original FROM datasets WHERE dataset_id=?",(obj["related_dataset_id"],)).fetchone()
                        obj["related_dataset"]=dict(linked) if linked else None
                    return self.send_json(obj)
                return self.send_json({"error":"Unsupported detail type"},400)
            if route=="/api/domains":
                rows=c.execute("SELECT domain_name,COUNT(DISTINCT course_id) count FROM enrichment_course_domains GROUP BY domain_name ORDER BY domain_name").fetchall()
                avg={r["domain_name"]:r["count"]/max(1,c.execute("SELECT COUNT(DISTINCT university_id) FROM courses").fetchone()[0]) for r in rows}
                return self.send_json({"items":[dict(r) for r in rows],"global_average":avg})
            if route=="/api/analysis":
                return self.send_json({"items":[dict(x) for x in c.execute("SELECT workflow_name,COUNT(*) dataset_count,AVG(confidence_score) avg_confidence FROM enrichment_dataset_analysis_matches GROUP BY workflow_name ORDER BY workflow_name")]})
            if route=="/api/recommend":
                topic=q.get("q",[""])[0].strip()
                terms=[x for x in re.findall(r"[\w-]+",topic.casefold()) if len(x)>2 and x not in {"and","the","for","with","from","into","data","dataset"}]
                rows=c.execute("SELECT dataset_id,title_original,description_original,category_original,subcategory_original,geography_original,spatial_resolution_original,format_original,accessibility_original,additional_verified_attributes_json FROM datasets WHERE is_soft_deleted=0").fetchall()
                ranked=[]
                for row in rows:
                    extra=json.loads(row["additional_verified_attributes_json"] or "{}")
                    uses=str(extra.get("typical_planning_uses") or "")
                    body=" ".join(str(row[k] or "") for k in ("title_original","description_original","category_original","subcategory_original","geography_original","spatial_resolution_original","format_original","accessibility_original"))+" "+uses
                    low=body.casefold();hits=[t for t in terms if t in low]
                    if not hits:continue
                    title=(row["title_original"] or "").casefold();category=(row["category_original"] or "").casefold()
                    score=sum(4 if t in title else 3 if t in category else 2 if t in uses.casefold() else 1 for t in hits)
                    ranked.append({**dict(row),"matched_terms":hits,"recommendation_score":score,"confidence_score":min(.98,.55+.08*len(hits)),"matching_rationale":"Matched topic terms in the source title, category, description, or planning-use notes."})
                ranked.sort(key=lambda x:(-x["recommendation_score"],x["title_original"] or ""))
                return self.send_json({"topic":topic,"items":ranked[:30],"terms":terms})
            if route=="/api/overlaps":
                ids=[x for x in q.get("universities",[""])[0].split(",") if x]
                if not ids:return self.send_json({"items":[]})
                placeholders=",".join("?" for _ in ids)
                sql="""SELECT o.*,a.course_title_original title_a,b.course_title_original title_b,u1.name_original university_a,u2.name_original university_b FROM enrichment_course_overlaps o JOIN courses a ON a.course_id=o.course_id_a JOIN courses b ON b.course_id=o.course_id_b JOIN universities u1 ON u1.university_id=a.university_id JOIN universities u2 ON u2.university_id=b.university_id WHERE a.university_id IN ("""+placeholders+") AND b.university_id IN ("+placeholders+") ORDER BY o.similarity_score DESC"
                return self.send_json({"items":[dict(x) for x in c.execute(sql,ids+ids)]})
            if route=="/api/coverage":
                rows=c.execute("SELECT COALESCE(geography_original,'Not available') label,COUNT(*) datasets FROM datasets GROUP BY label ORDER BY datasets DESC LIMIT 100").fetchall()
                unis=c.execute("SELECT COALESCE(country_original,'Not available') label,COUNT(*) universities FROM universities GROUP BY label ORDER BY universities DESC").fetchall()
                return self.send_json({"datasets":[dict(x) for x in rows],"universities":[dict(x) for x in unis]})
            if route=="/api/conflicts":
                return self.send_json({"items":[dict(x) for x in c.execute("SELECT * FROM conflicts_register WHERE resolution_status='OPEN' ORDER BY detected_at_iso DESC")]})
            if route=="/api/history":
                return self.send_json({"items":[dict(x) for x in c.execute("SELECT * FROM edit_history_log ORDER BY edited_at_iso DESC LIMIT 200")]})
            if route=="/api/export.csv":
                rows=c.execute("SELECT * FROM datasets WHERE is_soft_deleted=0 ORDER BY title_normalised").fetchall()
                out=io.StringIO(newline="");fields=[r[1] for r in c.execute("PRAGMA table_info(datasets)") if r[1] not in {"origin"}];w=csv.DictWriter(out,fieldnames=fields,extrasaction="ignore");w.writeheader()
                for row in rows:
                    values=dict(row)
                    for k,v in values.items():
                        if isinstance(v,str) and v[:1] in {"=","+","-","@"}:values[k]="'"+v
                    w.writerow({k:values.get(k) for k in fields})
                data=("\ufeff"+out.getvalue()).encode("utf-8");self.send_response(200);self.send_header("Content-Type","text/csv; charset=utf-8");self.send_header("Content-Disposition",'attachment; filename="planning-datasets.csv"');self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data);return
            if route=="/api/link-check-command":return self.send_json({"command":"python pipeline/check_links.py","note":"Runs a rate-limited current link status refresh in an environment with network access."})
            return self.send_json({"error":"Unknown endpoint"},404)
        finally:c.close()
    def do_POST(self):
        self.handle_write("POST")
    def do_PUT(self):
        self.handle_write("PUT")
    def do_DELETE(self):
        self.handle_write("DELETE")
    def handle_write(self,method):
        if os.environ.get("PUBLIC_READONLY","0").strip() in {"1","true","TRUE","yes","YES"}:
            return self.send_json({"error":"Public read-only mode — changes are saved locally on your device.","readonly":True},403)
        u=urlsplit(self.path);route=u.path
        try:
            body=self.body()
            c=db()
            try:
                if route.startswith("/api/atlas/"):
                    result=atlas_handle_write(c,route,method,body)
                    if result is not None:return self.send_json(result[0],result[1])
                if route=="/api/personal/import" and method=="POST":
                    result=merge_personal_import(c,body)
                    return self.send_json(result)
                if route=="/api/personal/sync" and method=="POST":
                    return self.send_json(sync_personal(c,body))
                if route=="/api/personal/favourites" and method=="POST":
                    typ=str(body.get("type") or "");eid=str(body.get("id") or "")
                    if typ not in {"dataset","university","programme","course","planning_source","project","organization","research","place"} or not eid:self.send_json({"error":"A supported item and identifier are required."},400);return
                    c.execute("INSERT INTO user_favourites VALUES(?,?,?,?) ON CONFLICT(entity_type,entity_id) DO UPDATE SET label=excluded.label",(typ,eid,str(body.get("label") or eid)[:500],str(body.get("at") or now())))
                    c.commit();return self.send_json(personal_snapshot(c))
                if route=="/api/personal/favourites" and method=="DELETE":
                    c.execute("DELETE FROM user_favourites WHERE entity_type=? AND entity_id=?",(str(body.get("type") or ""),str(body.get("id") or "")));c.commit();return self.send_json(personal_snapshot(c))
                if route=="/api/personal/collections" and method=="POST":
                    return self.send_json(save_collection(c,body))
                if route.startswith("/api/personal/collections/") and method=="DELETE":
                    cid=route.rsplit("/",1)[-1];c.execute("DELETE FROM user_collections WHERE collection_id=?",(cid,));c.commit();return self.send_json(personal_snapshot(c))
                if route=="/api/personal/activity" and method=="POST":
                    act=str(body.get("type") or "view")[:80];eid=str(body.get("id") or "")[:200];lbl=str(body.get("label") or "")[:500];at=str(body.get("at") or now())
                    event_id=hashlib.sha256(f"{act}|{eid}|{lbl}|{at}".encode("utf-8")).hexdigest()[:32]
                    c.execute("INSERT OR IGNORE INTO user_activity VALUES(?,?,?,?,?,?)",(event_id,act,"",eid,lbl,at));c.commit();return self.send_json({"saved":True})
                if route=="/api/planning-sources" and method=="POST":
                    title=str(body.get("title") or "").strip();url=str(body.get("landing_url") or "").strip()
                    if not title or not valid_url(url):self.send_json({"error":"Enter a title and a valid source URL."},400);return
                    sid="user-source-"+uuid.uuid4().hex[:16];stamp=now()
                    guidance=str(body.get("planning_guidance") or "AI-synthesized planning guidance: confirm source content, limitations and licence before use.")[:2000]
                    c.execute("INSERT INTO planning_sources(source_id,title,publisher,category,landing_url,related_urls_json,retrieval_date,vintage,frequency,geography,formats,access,reuse,access_notes,limitations,verification_status,content_origin,planning_guidance,keywords_json,duplicate_note,review_notes,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",(sid,title[:500],str(body.get("publisher") or "")[:300],str(body.get("category") or "Planning reference")[:200],url,json.dumps(body.get("related_urls") or []),now()[:10],str(body.get("vintage") or "Not stated")[:300],str(body.get("frequency") or "Not stated")[:300],str(body.get("geography") or "Not stated")[:500],str(body.get("formats") or "Not stated")[:300],str(body.get("access") or "Official source link")[:500],str(body.get("reuse") or "Not stated; check source terms")[:700],str(body.get("access_notes") or "")[:500],str(body.get("limitations") or "")[:1000],"Needs user review","User-entered source metadata",guidance,json.dumps(body.get("keywords") or []),"Metadata only; check for an existing dataset before adding data.","New source requires review",stamp,stamp))
                    c.commit();return self.send_json({"source_id":sid,"created":True},201)
                if route.startswith("/api/planning-sources/") and route.endswith("/review") and method=="POST":
                    sid=route.split("/")[3];status=str(body.get("verification_status") or "");note=str(body.get("review_notes") or "")[:2000]
                    if status not in STATUSES:self.send_json({"error":"Choose Verified, Partly verified, or Needs user review."},400);return
                    row=c.execute("SELECT verification_status FROM planning_sources WHERE source_id=?",(sid,)).fetchone()
                    if not row:self.send_json({"error":"Source not found."},404);return
                    stamp=now();c.execute("UPDATE planning_sources SET verification_status=?,review_notes=CASE WHEN ?='' THEN review_notes ELSE ? END,updated_at=? WHERE source_id=?",(status,note,note,stamp,sid))
                    c.execute("INSERT INTO planning_source_reviews VALUES(?,?,?,?,?,?)",(uuid.uuid4().hex,sid,row[0],status,note,stamp));c.commit();return self.send_json({"source_id":sid,"verification_status":status})
                if route=="/api/datasets" and method=="POST":
                    title=body.get("title_original") or body.get("name") or body.get("title")
                    org=body.get("organisation_name_original") or body.get("organisation") or body.get("provider_custodian") or ""
                    existing=c.execute("SELECT dataset_id FROM datasets WHERE title_normalised=? AND COALESCE(LOWER(organisation_name_original),'')=LOWER(?) AND is_soft_deleted=0",(norm(title),org)).fetchone()
                    if existing:
                        self.send_json({"error":"A matching dataset already exists.","duplicate_id":existing["dataset_id"]},409);return
                    did=insert_dataset(c,body);c.commit();self.send_json({"dataset_id":did,"created":True},201);return
                if route.startswith("/api/datasets/") and method=="PUT":
                    did=route.split("/")[3];row=c.execute("SELECT * FROM datasets WHERE dataset_id=?",(did,)).fetchone()
                    if not row:self.send_json({"error":"Dataset not found"},404);return
                    aliases={"title_original":["title_original","title","name"],"description_original":["description_original","description"],"category_original":["category_original","category"],"subcategory_original":["subcategory_original","subcategory","sub_category"],"organisation_name_original":["organisation_name_original","organisation","provider_custodian"],"geography_original":["geography_original","geography","spatial_coverage"],"spatial_resolution_original":["spatial_resolution_original","spatial_resolution"],"temporal_coverage_original":["temporal_coverage_original","temporal_coverage","temporal_resolution_and_coverage"],"format_original":["format_original","format"],"accessibility_original":["accessibility_original","access_method"],"licence_original":["licence_original","licence","licence_and_cost"],"update_frequency_original":["update_frequency_original","update_frequency"]}
                    changes={}
                    for field,keys in aliases.items():
                        key=next((x for x in keys if x in body),None)
                        if key is not None:changes[field]=body[key] if body[key] not in ("",None) else None
                    if "title_original" in changes and not changes["title_original"]:self.send_json({"error":"Title cannot be blank."},400);return
                    rid=user_raw(c,body)
                    for field,new in changes.items():
                        old=row[field]
                        if str(old or "")==str(new or ""):continue
                        c.execute(f"INSERT INTO edit_history_log VALUES (?,?,?,?,?,?,?,?,?)",(uuid.uuid4().hex,"dataset",did,field,old,new,now(),"Verified from source","user edit"))
                        add_provenance(c,did,field,rid)
                    new_title=changes.get("title_original",row["title_original"])
                    org=changes.get("organisation_name_original",row["organisation_name_original"])
                    oid=stable("org-",norm(org)) if org else None
                    if org:c.execute("INSERT OR IGNORE INTO organisations VALUES (?,?,?,?,?,?)",(oid,org,norm(org),None,None,None))
                    merged={k:changes.get(k,row[k]) for k in aliases}
                    vcount,sc=completeness(merged)
                    set_parts=[];params=[]
                    for field,value in changes.items():
                        column=field
                        set_parts.append(column+"=?");params.append(value)
                    set_parts += ["title_normalised=?","organisation_id=?","completeness_score=?","verified_field_count=?","updated_at_iso=?"]
                    params += [norm(new_title),oid,sc,vcount,now()]
                    params.append(did)
                    if set_parts:c.execute("UPDATE datasets SET "+", ".join(set_parts)+" WHERE dataset_id=?",params)
                    for key in ("access_url","source_metadata_url","url"):
                        if body.get(key):add_link(c,"dataset",did,str(body[key]),new_title)
                    index_entity(c,"dataset",did);c.commit();self.send_json({"dataset_id":did,"updated_fields":list(changes)});return
                if route.startswith("/api/datasets/") and method=="POST" and route.endswith("/delete"):
                    did=route.split("/")[3];c.execute("UPDATE datasets SET is_soft_deleted=1,updated_at_iso=? WHERE dataset_id=?",(now(),did))
                    if c.total_changes==0:self.send_json({"error":"Dataset not found"},404);return
                    c.execute("INSERT INTO edit_history_log VALUES (?,?,?,?,?,?,?,?,?)",(uuid.uuid4().hex,"dataset",did,"is_soft_deleted","0","1",now(),"Verified from source","soft delete"))
                    index_entity(c,"dataset",did);c.commit();self.send_json({"dataset_id":did,"is_soft_deleted":True});return
                if route.startswith("/api/datasets/") and method=="POST" and route.endswith("/restore"):
                    did=route.split("/")[3];c.execute("UPDATE datasets SET is_soft_deleted=0,updated_at_iso=? WHERE dataset_id=?",(now(),did))
                    c.execute("INSERT INTO edit_history_log VALUES (?,?,?,?,?,?,?,?,?)",(uuid.uuid4().hex,"dataset",did,"is_soft_deleted","1","0",now(),"Verified from source","restore"))
                    index_entity(c,"dataset",did);c.commit();self.send_json({"dataset_id":did,"is_soft_deleted":False});return
                if route=="/api/import/preview":
                    preview=csv_preview(c,str(body.get("csv_text") or ""));self.send_json(preview);return
                if route=="/api/import":
                    text=str(body.get("csv_text") or "");preview=csv_preview(c,text)
                    if preview["errors"]:self.send_json({"error":"Fix validation errors before importing.","preview":preview},400);return
                    reader=csv.DictReader(io.StringIO(text));inserted=[];skipped=[];conflicts=[]
                    for row in reader:
                        title=row.get("name") or row.get("title") or row.get("title_original");org=row.get("provider_custodian") or row.get("organisation_name_original") or ""
                        hit=c.execute("SELECT dataset_id,additional_verified_attributes_json FROM datasets WHERE title_normalised=? AND COALESCE(LOWER(organisation_name_original),'')=LOWER(?) AND is_soft_deleted=0",(norm(title),org)).fetchone()
                        if hit:
                            extra=json.loads(hit["additional_verified_attributes_json"] or "{}");old_url=extra.get("access_url");new_url=row.get("access_url")
                            if old_url and new_url and normal_url(old_url)!=normal_url(new_url):
                                cid=stable("conf-import-",hit["dataset_id"],new_url)
                                c.execute("INSERT OR IGNORE INTO conflicts_register VALUES (?,?,?,?,?,'OPEN',?)",(cid,"dataset",hit["dataset_id"],"import_row",json.dumps({"access_url":{"existing":old_url,"incoming":new_url}},ensure_ascii=False),now()))
                                conflicts.append(cid)
                            else:skipped.append(hit["dataset_id"])
                        else:inserted.append(insert_dataset(c,row))
                    c.commit();self.send_json({"inserted":inserted,"duplicates_skipped":skipped,"conflicts_opened":conflicts,"preview":preview},201);return
                if route.startswith("/api/conflicts/"):
                    cid=route.split("/")[3];status=body.get("resolution_status")
                    if status not in {"ACCEPTED","REJECTED","OPEN"}:self.send_json({"error":"Status must be ACCEPTED, REJECTED, or OPEN."},400);return
                    cur=c.execute("UPDATE conflicts_register SET resolution_status=? WHERE conflict_id=?",(status,cid))
                    if not cur.rowcount:self.send_json({"error":"Conflict not found"},404);return
                    c.commit();self.send_json({"conflict_id":cid,"resolution_status":status});return
                if route.startswith("/api/courses/") and route.endswith("/domain"):
                    cid=route.split("/")[3];domain=str(body.get("domain") or "").strip()
                    if domain not in set(DOMAINS)|{"Unclassified"}:self.send_json({"error":"Choose a canonical planning domain."},400);return
                    c.execute("INSERT OR REPLACE INTO enrichment_course_domains VALUES (?,?,?,?,?,?,?,1)",(cid,domain,"Verified from source","user_manual_override_v1",1.0,"[]",domain))
                    c.commit();self.send_json({"course_id":cid,"domain":domain,"provenance_status":"Verified from source","override_by_user":True});return
                if route=="/api/search/rebuild":
                    rebuild_fts(c);c.commit();self.send_json({"rebuilt":True});return
                if route=="/api/overlaps/review":
                    a=body.get("course_id_a");b=body.get("course_id_b");shared=body.get("shared_domain");status=body.get("user_review_status")
                    if status not in {"ACCEPTED","REJECTED","UNREVIEWED"}:self.send_json({"error":"Invalid review status."},400);return
                    cur=c.execute("UPDATE enrichment_course_overlaps SET user_review_status=? WHERE course_id_a=? AND course_id_b=? AND shared_domain IS ?",(status,a,b,shared))
                    if not cur.rowcount:self.send_json({"error":"Overlap record not found."},404);return
                    c.commit();self.send_json({"user_review_status":status});return
                self.send_json({"error":"Unknown write endpoint"},404)
            finally:c.close()
        except ValueError as e:self.send_json({"error":str(e)},400)
        except Exception as e:self.send_json({"error":str(e)},500)

def main():
    if not DB.exists():raise SystemExit("Database is missing. Run pipeline/run_pipeline.py first.")
    warm=db()
    ensure_extensions(warm,BASE)
    ensure_atlas(warm,BASE)
    global SEARCH_VOCAB
    for _ in warm.execute("SELECT search_text FROM search_index"):pass
    SEARCH_VOCAB={r[0] for r in warm.execute("SELECT DISTINCT token FROM search_tokens")}
    warm.close()
    host=os.environ.get("PLANNING_HOST","127.0.0.1")
    port=int(os.environ.get("PORT") or os.environ.get("PLANNING_PORT") or "8765")
    server=ThreadingHTTPServer((host,port),Handler)
    print(f"Planning Intelligence Atlas is available at http://{host}:{port}",flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:print("\nStopping local server.")
    finally:server.server_close()

if __name__=="__main__":main()
