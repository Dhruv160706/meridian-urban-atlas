"""Add COEP Technological University's official NEP planning curricula safely."""
from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DB = BASE / "data" / "knowledge.sqlite"
MANIFEST = BASE / "data" / "curated" / "coep_planning_curricula_2025.json"
DOMAIN_TERMS = {
    "Planning theory and history": ["planning theory", "theory", "history"],
    "Settlements and demography": ["demography", "population", "settlement"],
    "Urban and regional planning": ["urban planning", "regional planning", "land use", "planning", "urban development"],
    "Transport and mobility": ["transport", "mobility", "traffic", "transit"],
    "Housing and community planning": ["housing", "community", "inequality"],
    "Environment and ecology": ["environment", "ecology", "conservation", "water"],
    "Climate and resilience": ["climate", "resilience", "disaster", "adaptation"],
    "Infrastructure and utilities": ["infrastructure", "utilities", "services"],
    "Urban design and morphology": ["urban design", "urban form", "place making", "studio"],
    "GIS and remote sensing": ["gis", "geo-informatics", "remote sensing", "spatial", "surveying"],
    "Law and governance": ["legislation", "governance", "policy", "ethics"],
    "Economics and finance": ["economics", "economic", "finance", "valuation", "appraisal", "real estate"],
    "Research methods and analytics": ["research", "statistics", "quantitative", "qualitative", "analytics", "data"],
}


def stable(*parts: object) -> str:
    raw = "|".join("" if item is None else str(item) for item in parts)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def normal(value: object) -> str:
    import re
    import unicodedata
    text = unicodedata.normalize("NFC", str(value or "")).casefold()
    return re.sub(r"\s+", " ", text).strip()


def validate(manifest: dict) -> None:
    programmes = manifest.get("programmes", [])
    if len(programmes) != 2:
        raise ValueError("Expected the official COEP B.Plan and M.Plan records.")
    for programme in programmes:
        semesters = programme.get("semesters", [])
        sequences = [term["sequence"] for term in semesters]
        if sequences != list(range(1, len(sequences) + 1)):
            raise ValueError(f"Semester sequence is incomplete for {programme['name']}.")
        courses = programme.get("courses", [])
        if len({(course.get("semester"), course["title"], course.get("selection_group")) for course in courses}) != len(courses):
            raise ValueError(f"Duplicate course rows found in {programme['name']}.")
        totals = []
        for term in semesters:
            rows = [course for course in courses if course.get("semester") == term["sequence"]]
            total = sum(float(course["credits"]) for course in rows if course.get("credits") is not None and not course.get("selection_group"))
            groups: dict[str, list[float]] = {}
            for course in rows:
                if course.get("selection_group") and course.get("credits") is not None:
                    groups.setdefault(course["selection_group"], []).append(float(course["credits"]))
            for group, choices in groups.items():
                if len(set(choices)) != 1:
                    raise ValueError(f"Inconsistent credit values in elective group {group}.")
                total += choices[0]
            if round(total, 4) != float(term["credits"]):
                raise ValueError(f"{programme['name']} {term['label']} totals {total}, not {term['credits']} credits.")
            totals.append(float(term["credits"]))
        if round(sum(totals), 4) != float(programme["credits_total"]):
            raise ValueError(f"Semester credits do not reconcile for {programme['name']}.")
        for course in courses:
            if course.get("semester") is not None and course["semester"] not in sequences:
                raise ValueError(f"Course is assigned to a missing semester in {programme['name']}.")
    urls = [manifest["institution"]["curriculum_url"]]
    urls += [programme[key] for programme in programmes for key in ("programme_url", "structure_url", "syllabus_url")]
    if any(not value.startswith("https://www.coeptech.ac.in/") for value in urls):
        raise ValueError("All curriculum links must point to COEP's official site.")


def apply(db_path: Path = DB, *, create_backup: bool = True) -> dict:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
    validate(manifest)
    if not db_path.is_file():
        raise SystemExit(f"Database not found: {db_path}")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = None
    if create_backup:
        backup_dir = db_path.parent / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)
        backup = backup_dir / f"knowledge-before-coep-curricula-{stamp}.sqlite3"
        with sqlite3.connect(db_path, timeout=30) as source, sqlite3.connect(backup) as target:
            source.backup(target)
        with sqlite3.connect(backup) as check:
            if check.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                backup.unlink(missing_ok=True)
                raise RuntimeError("The database backup did not pass its integrity check.")

    sys.path.insert(0, str(BASE / "backend"))
    import server

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    checked = now[:10]
    institution = manifest["institution"]
    manifest_rel = str(MANIFEST.relative_to(BASE)).replace("\\", "/")
    file_id = "file-coep-planning-curricula-2025"
    result = {"programmes_added": 0, "semesters_added": 0, "courses_added": 0,
              "resource_links_added": 0, "provenance_rows_added": 0,
              "backup": str(backup) if backup else None}

    conn = sqlite3.connect(db_path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=30000")
    try:
        conn.execute("BEGIN IMMEDIATE")
        # Reuse a compatible school record if one is already present under an alias.
        university = conn.execute(
            "SELECT * FROM universities WHERE name_normalised IN (?,?) AND is_soft_deleted=0 LIMIT 1",
            (normal(institution["name"]), normal("College of Engineering Pune")),
        ).fetchone()
        uid = university["university_id"] if university else institution["id"]
        attrs = json.loads(university["additional_verified_attributes_json"] or "{}") if university else {}
        attrs.update({
            "department": "Department of Planning",
            "programme_names": [programme["name"] for programme in manifest["programmes"]],
            "curriculum_source_url": institution["curriculum_url"],
            "curriculum_reviewed_on": checked,
            "curriculum_version_notes": manifest["source_note"],
            "source_status_original": "Verified from official department curriculum",
        })
        fields_count = sum(bool(value) for value in (
            institution["name"], institution["country"], institution["city_or_region"],
            institution["website_url"], institution["department_url"], institution["curriculum_url"],
        ))
        conn.execute("""INSERT INTO universities
            (university_id,name_original,name_normalised,country_original,city_or_region_original,
             institutional_type_original,website_url_original,ranking_or_notes_original,
             additional_verified_attributes_json,completeness_score,verified_field_count,
             inferred_field_count,is_soft_deleted,source_status_original,origin)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,0,?,'official_source_curation')
            ON CONFLICT(university_id) DO UPDATE SET
              name_original=excluded.name_original,name_normalised=excluded.name_normalised,
              country_original=excluded.country_original,city_or_region_original=excluded.city_or_region_original,
              institutional_type_original=excluded.institutional_type_original,
              website_url_original=excluded.website_url_original,
              additional_verified_attributes_json=excluded.additional_verified_attributes_json,
              completeness_score=MAX(universities.completeness_score,excluded.completeness_score),
              verified_field_count=MAX(universities.verified_field_count,excluded.verified_field_count),
              source_status_original=excluded.source_status_original""",
            (uid,institution["name"],normal(institution["name"]),institution["country"],
             institution["city_or_region"],institution["institutional_type"],institution["website_url"],
             institution["curriculum_url"],json.dumps(attrs,ensure_ascii=False),100.0,fields_count,0,
             "Verified from official department curriculum"))

        local_manifest = MANIFEST.stat()
        conn.execute("""INSERT OR IGNORE INTO files VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
            (file_id,"official_school_curricula",manifest_rel,MANIFEST.name,".json","application/json",
             local_manifest.st_size,datetime.fromtimestamp(local_manifest.st_mtime,timezone.utc).isoformat(),
             "UTF-8","reviewed",json.dumps({"source_note":manifest["source_note"],"source_urls":[institution["curriculum_url"],institution["department_url"]],"note":"Curated metadata transcribed from official COEP structure PDFs; remote source PDFs are linked, not copied."},ensure_ascii=False),None))
        for doc_index, programme in enumerate(manifest["programmes"],1):
            programme_id = programme["id"]
            extra = {"department":"Department of Planning","curriculum_version":programme["curriculum_version"],
                     "curriculum_total_semesters":len(programme["semesters"]),
                     "curriculum_total_credits":programme["credits_total"],
                     "curriculum_structure_url":programme["structure_url"],
                     "curriculum_syllabus_url":programme["syllabus_url"],
                     "curriculum_landing_url":institution["curriculum_url"],
                     "curriculum_reviewed_on":checked,"source_status_original":"Verified from official department curriculum",
                     "source_note":manifest["source_note"]}
            programme_existed = conn.execute("SELECT 1 FROM programmes WHERE programme_id=?",(programme_id,)).fetchone() is not None
            conn.execute("""INSERT INTO programmes VALUES (?,?,?,?,?,?,?,?,?,?,1,?,0)
                ON CONFLICT(programme_id) DO UPDATE SET
                programme_name_original=excluded.programme_name_original,
                programme_name_normalised=excluded.programme_name_normalised,
                degree_level_original=excluded.degree_level_original,
                duration_original=excluded.duration_original,
                programme_url_original=excluded.programme_url_original,
                syllabus_url_original=excluded.syllabus_url_original,
                semester_data_available=1,
                additional_verified_attributes_json=excluded.additional_verified_attributes_json""",
                (programme_id,uid,programme["name"],normal(programme["name"]),programme["degree_level"],
                 None,programme["duration"],None,programme["programme_url"],programme["syllabus_url"],
                 json.dumps(extra,ensure_ascii=False)))
            if not programme_existed:
                result["programmes_added"] += 1

            semester_ids = {}
            for term in programme["semesters"]:
                seq=term["sequence"]
                existing=conn.execute("SELECT semester_id FROM semesters WHERE programme_id=? AND semester_sequence_num=?",(programme_id,seq)).fetchone()
                term_id=existing["semester_id"] if existing else "sem-"+stable("coep-curriculum-2025",programme_id,seq)
                if existing:
                    conn.execute("UPDATE semesters SET semester_label_original=? WHERE semester_id=?",(term["label"],term_id))
                else:
                    conn.execute("INSERT INTO semesters VALUES (?,?,?,?)",(term_id,programme_id,term["label"],seq))
                    result["semesters_added"] += 1
                semester_ids[seq]=term_id

            all_urls=(institution["curriculum_url"],programme["programme_url"],programme["structure_url"],programme["syllabus_url"])
            for url in all_urls:
                link_id="link-"+stable("coep-curriculum-2025",uid,url)
                cur=conn.execute("""INSERT OR IGNORE INTO resource_links VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (link_id,"university",uid,url,server.normal_url(url),
                     "COEP Department of Planning · official curriculum source",
                     "official_source_curation",None,"NOT_YET_CHECKED",None,None))
                result["resource_links_added"] += cur.rowcount

            for row_no, course in enumerate(programme["courses"],1):
                seq=course.get("semester")
                semester_id=semester_ids.get(seq) if seq is not None else None
                source_row_id=f"{programme_id}-row-{row_no:03d}"
                course_id="course-"+stable("coep-curriculum-2025",programme_id,source_row_id)
                course_attrs={"source_url":programme["syllabus_url"],
                    "source_structure_url":programme["structure_url"],
                    "source_landing_page":institution["curriculum_url"],
                    "source_reviewed_on":checked,"source_status_original":"Verified from official department curriculum",
                    "verification_status":"Verified from official department curriculum",
                    "curriculum_version":programme["curriculum_version"],
                    "official_course_code_present":False,"source_row_id":source_row_id,
                    "semester_label":next((term["label"] for term in programme["semesters"] if term["sequence"]==seq),None),
                    "semester_sequence_num":seq,"semester_total_credits":next((term["credits"] for term in programme["semesters"] if term["sequence"]==seq),None),
                    "official_category":course.get("type"),"is_planning_studio":bool(course.get("studio")),
                    "selection_group":course.get("selection_group"),"selection_rule":course.get("selection_rule"),
                    "elective_pool_note":course.get("selection_rule") if seq is None else None}
                old=conn.execute("SELECT course_id,additional_verified_attributes_json FROM courses WHERE course_id=?",(course_id,)).fetchone()
                values=(programme_id,semester_id,uid,None,course["title"],normal(course["title"]),course.get("type"),
                        None if course.get("credits") is None else str(course["credits"]),None,None,
                        json.dumps(course_attrs,ensure_ascii=False))
                if old:
                    old_attrs=json.loads(old["additional_verified_attributes_json"] or "{}")
                    conn.execute("""UPDATE courses SET semester_id=?,course_title_original=?,course_title_normalised=?,
                        course_type_original=?,credits_original=?,additional_verified_attributes_json=? WHERE course_id=?""",
                        (semester_id,course["title"],normal(course["title"]),course.get("type"),values[7],
                         json.dumps({**old_attrs,**course_attrs},ensure_ascii=False),course_id))
                else:
                    conn.execute("INSERT INTO courses VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,0)",
                        (course_id,programme_id,semester_id,uid,None,course["title"],normal(course["title"]),
                         course.get("type"),values[7],None,None,None,json.dumps(course_attrs,ensure_ascii=False)))
                    result["courses_added"] += 1

                raw_id="raw-"+stable("coep-curriculum-2025",course_id)
                term_label=course_attrs["semester_label"] or "Official programme elective list"
                raw_payload={**course,"programme":programme["name"],"curriculum_version":programme["curriculum_version"],
                             "source_urls":{"structure":programme["structure_url"],"syllabus":programme["syllabus_url"],"landing":institution["curriculum_url"]}}
                conn.execute("INSERT OR IGNORE INTO raw_records VALUES (?,?,?,?,?,?,?,?,?)",
                    (raw_id,file_id,manifest_rel,term_label,f"Official structure PDF · source row {row_no}",None,
                     json.dumps(raw_payload,ensure_ascii=False),json.dumps(list(all_urls),ensure_ascii=False),now))
                provenance_fields={"course_title_original":course["title"],"course_type_original":course.get("type"),
                                   "credits_original":course.get("credits"),"semester_id":semester_id}
                for field_name,value in provenance_fields.items():
                    if value is None: continue
                    provenance_id="prov-"+stable("coep-curriculum-2025",course_id,field_name)
                    cur=conn.execute("""INSERT OR IGNORE INTO field_provenance VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                        (provenance_id,"course",course_id,field_name,raw_id,file_id,manifest_rel,term_label,
                         f"Official structure PDF · row {row_no}","Verified from official department curriculum",now))
                    result["provenance_rows_added"] += cur.rowcount

                haystack=(course["title"]+" "+str(course.get("type") or "")).casefold()
                for domain,keywords in DOMAIN_TERMS.items():
                    hits=[keyword for keyword in keywords if keyword in haystack]
                    if hits:
                        conn.execute("""INSERT OR IGNORE INTO enrichment_course_domains
                            (course_id,domain_name,provenance_status,inference_method,confidence_score,matched_keywords_json,manual_override_domain,override_by_user)
                            VALUES (?,?,?,?,?,?,NULL,0)""",
                            (course_id,domain,"Inferred","lexicon_keyword_match_v1",0.85,json.dumps(hits,ensure_ascii=False)))
                server.index_entity(conn,"course",course_id)
            server.index_entity(conn,"programme",programme_id)

        server.index_entity(conn,"university",uid)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return result


if __name__ == "__main__":
    print(json.dumps(apply(),ensure_ascii=False,indent=2))
