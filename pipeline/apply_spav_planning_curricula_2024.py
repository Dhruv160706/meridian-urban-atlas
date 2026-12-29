"""Import official SPA Vijayawada AY 2024-25 planning curricula."""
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
MANIFEST = BASE / "data" / "curated" / "spav_planning_curricula_2024.json"
LEARNING = BASE / "frontend" / "assets" / "digital-learning.json"

CATEGORY_LABELS = {
    "SC": "SC · Studio course",
    "TC": "TC · Theory course",
    "JC": "JC · Joint course",
    "OE": "OE · Open elective",
    "PE": "PE · Professional elective",
}
LEARNING_RECORDS = [
    {
        "id": "spav-murp-curriculum-2024-25", "kind": "curriculum",
        "title": "Urban and Regional Planning · SPAV M.Plan curriculum",
        "provider": "SPA Vijayawada · Department of Planning",
        "url": "https://spav.ac.in/2024/pdf/Master%20of%20Urban%20and%20Regional%20Planning%20(MURP).pdf",
        "category": "Curriculum", "subject": "Urban and regional planning",
        "format": "Official course structure and detailed syllabus · AY 2024–25",
        "level": "Postgraduate", "skills": ["Regional planning", "Planning studio", "Urban planning", "Land economics", "Project appraisal", "Planning law and governance"],
        "geography": "India · SPA Vijayawada", "availability": "AY 2024–25 structure; confirm the current course cycle with the school.",
        "cost": "Free to open", "language": "See the official document",
        "description": "A four-semester, 120-credit M.Plan course structure with an integrated area-planning studio, urban and regional planning studios, elective choice pools, and a thesis. The catalogue distinguishes one-of elective options from courses every student must take.",
        "provenance": "Transcribed from SPA Vijayawada's official 2024–25 approved course structure and detailed syllabus. Current programme page describes M.Plan (URP); source document governs the academic-year snapshot.",
        "tag_basis": "Official programme and course titles; planning skills mapped editorially",
        "last_checked": "2026-11-14", "official_page_title": "M.Plan (Urban and Regional Planning) · AY 2024–25",
        "verification_status": "Verified from official department curriculum",
        "verified_fields": ["programme name", "four-semester sequence", "course titles and codes", "credits", "elective selection rules"],
        "not_verified_fields": ["whether every AY 2024–25 option is currently offered", "current admissions requirements"],
    },
    {
        "id": "spav-mepm-curriculum-2024-25", "kind": "curriculum",
        "title": "Environmental Planning and Management · SPAV M.Plan curriculum",
        "provider": "SPA Vijayawada · Department of Planning",
        "url": "https://spav.ac.in/2024/pdf/Master%20of%20Environmental%20Planning%20Management%20(MEPM).pdf",
        "category": "Curriculum", "subject": "Environmental planning",
        "format": "Official course structure and detailed syllabus · AY 2024–25",
        "level": "Postgraduate", "skills": ["Environmental planning", "EIA", "Climate adaptation", "Water planning", "Environmental monitoring", "GIS and spatial analytics"],
        "geography": "India · SPA Vijayawada", "availability": "AY 2024–25 structure; confirm the current course cycle with the school.",
        "cost": "Free to open", "language": "See the official document",
        "description": "A four-semester, 120-credit M.Plan curriculum linking an area-planning foundation to urban environmental planning, environmental monitoring, regional environmental planning, EIA, climate, energy, and thesis work. Elective alternatives are shown as choices rather than cumulative requirements.",
        "provenance": "Transcribed from SPA Vijayawada's official 2024–25 approved course structure and detailed syllabus. The live programme page continues to describe the Environmental Planning and Management programme; verify the current batch syllabus with SPAV.",
        "tag_basis": "Official programme and course titles; planning skills mapped editorially",
        "last_checked": "2026-11-14", "official_page_title": "M.Plan (Environmental Planning and Management) · AY 2024–25",
        "verification_status": "Verified from official department curriculum",
        "verified_fields": ["programme name", "four-semester sequence", "course titles and codes", "credits", "elective selection rules"],
        "not_verified_fields": ["whether every AY 2024–25 option is currently offered", "current admissions requirements"],
    },
    {
        "id": "spav-mtp-curriculum-2024-25", "kind": "curriculum",
        "title": "Transport Planning · SPAV M.Plan curriculum",
        "provider": "SPA Vijayawada · Department of Planning",
        "url": "https://spav.ac.in/2024/pdf/Master%20of%20Transport%20Planning%20(MTP).pdf",
        "category": "Curriculum", "subject": "Transport and mobility planning",
        "format": "Official course structure and detailed syllabus · AY 2024–25",
        "level": "Postgraduate", "skills": ["Transport planning", "Public transport", "Freight and logistics", "Road safety", "Transport finance", "Project appraisal"],
        "geography": "India · SPA Vijayawada", "availability": "AY 2024–25 structure. SPAV's current transport programme page uses the MTIP name; this catalogue does not assume the two curriculum versions are equivalent.",
        "cost": "Free to open", "language": "See the official document",
        "description": "A four-semester, 120-credit transport-planning structure covering geospatial methods, highways, public transport, mobility, freight, infrastructure design, regional transport, thesis and project appraisal. One-of elective pools retain the options published by SPAV.",
        "provenance": "Course rows transcribed from the official SPA Vijayawada AY 2024–25 M.Plan (Transport Planning / MTP) document. SPAV's current programme profile uses Master of Transportation and Infrastructure Planning (MTIP); direct equivalence with this historical curriculum is not asserted.",
        "tag_basis": "Official programme and course titles; planning skills mapped editorially",
        "last_checked": "2026-11-14", "official_page_title": "M.Plan (Transport Planning) · AY 2024–25",
        "verification_status": "Verified from official department curriculum",
        "verified_fields": ["AY 2024–25 programme name", "four-semester sequence", "course titles and codes", "credits", "elective selection rules"],
        "not_verified_fields": ["equivalence to SPAV's current MTIP programme", "whether every AY 2024–25 option is currently offered"],
    },
    {
        "id": "spav-planning-lecture-plans-2026-27", "kind": "curriculum",
        "title": "Planning course lecture plans · SPA Vijayawada",
        "provider": "SPA Vijayawada · Department of Planning",
        "url": "https://www.spav.ac.in/plan-lectureplans.php",
        "category": "Curriculum", "subject": "Planning education and course design",
        "format": "Official course-wise lecture-plan directory · Odd semester AY 2026–27",
        "level": "Undergraduate and postgraduate", "skills": ["Planning studio", "Regional planning", "Environmental planning", "Transport planning", "Course planning", "Studio pedagogy"],
        "geography": "India · SPA Vijayawada", "availability": "The page lists course-wise lecture plans for selected odd-semester sections in AY 2026–27; it is not a complete syllabus for every semester.",
        "cost": "Free to open", "language": "English and local-language site controls",
        "description": "A live institutional index linking individual lecture-plan PDFs for B.Plan and M.Plan courses, including Area Planning Studio, Regional Planning Studio, Regional Environmental Planning Studio, Transport Infrastructure Planning Studio, and subject lectures. Use it to inspect course sequencing and teaching plans, then compare with the approved programme structure.",
        "provenance": "Official SPAV Planning Department page reviewed 2026-11-14. Current scope identified from its AY 2026–27 heading and listed programme/semester sections; content can change during the academic year.",
        "tag_basis": "Official lecture-plan headings and course labels",
        "last_checked": "2026-11-14", "official_page_title": "Planning Department Lecture Plans · AY 2026–27",
        "verification_status": "Verified official course-plan directory",
        "verified_fields": ["official publisher", "academic-year label", "listed semester/course-plan groups", "course-plan directory link"],
        "not_verified_fields": ["whether every listed PDF is the latest revision", "even-semester coverage"],
    },
]


def stable(*parts: object) -> str:
    raw = "|".join("" if value is None else str(value) for value in parts)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def normal(value: object) -> str:
    import re
    import unicodedata
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(value or "")).casefold()).strip()


def validate(manifest: dict) -> None:
    programmes = manifest.get("programmes", [])
    if len(programmes) != 3:
        raise ValueError("Expected the three official SPA Vijayawada M.Plan curriculum records.")
    common = manifest["common_semester"]
    if common["sequence"] != 1 or sum(float(x["credits"]) for x in common["courses"]) != common["credits"]:
        raise ValueError("The common integrated semester does not reconcile to its published credit total.")
    for programme in programmes:
        terms = [common, *programme["semesters"]]
        if [term["sequence"] for term in terms] != [1, 2, 3, 4]:
            raise ValueError(f"The semester sequence is incomplete for {programme['name']}.")
        if sum(term["credits"] for term in terms) != 120:
            raise ValueError(f"The published semester credits do not total 120 for {programme['name']}.")
        for term in terms:
            rows = term["courses"]
            if len({(row["code"], row["title"]) for row in rows}) != len(rows):
                raise ValueError(f"Duplicate course rows in {programme['name']} {term['label']}.")
            core = sum(float(row["credits"]) for row in rows if not row.get("selection_group"))
            groups = {}
            for row in rows:
                if row.get("selection_group"):
                    groups.setdefault(row["selection_group"], []).append(float(row["credits"]))
            for group, options in groups.items():
                if len(set(options)) != 1:
                    raise ValueError(f"Elective options have inconsistent credits in {programme['name']} {group}.")
                core += options[0]
            if core != term["credits"]:
                raise ValueError(f"{programme['name']} {term['label']} totals {core}, not {term['credits']} credits.")
            if any(row.get("category") not in CATEGORY_LABELS for row in rows):
                raise ValueError(f"Unknown official course category in {programme['name']} {term['label']}.")
        for key in ("programme_url", "structure_url", "syllabus_url"):
            if not programme[key].startswith("https://spav.ac.in/"):
                raise ValueError(f"The {key} for {programme['name']} is not an official SPA Vijayawada URL.")
    for url in (manifest["department_url"], manifest["curriculum_landing_url"], manifest["current_lecture_plans_url"]):
        if not url.startswith("https://www.spav.ac.in/"):
            raise ValueError("An institution resource does not point to the official SPA Vijayawada website.")


def backup_database(db_path: Path) -> Path:
    backup_dir = db_path.parent / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup = backup_dir / f"knowledge-before-spav-curricula-{datetime.now().strftime('%Y%m%d_%H%M%S')}.sqlite3"
    with sqlite3.connect(db_path, timeout=30) as source, sqlite3.connect(backup) as target:
        source.backup(target)
    with sqlite3.connect(backup) as check:
        if check.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            backup.unlink(missing_ok=True)
            raise RuntimeError("The database backup did not pass its integrity check.")
    return backup


def update_learning_catalogue() -> dict:
    data = json.loads(LEARNING.read_text(encoding="utf-8-sig"))
    ids = {item.get("id") for item in data.get("items", [])}
    added = 0
    for item in LEARNING_RECORDS:
        if item["id"] not in ids:
            data["items"].append(item)
            ids.add(item["id"])
            added += 1
    path_ids = {
        "planning-foundations": ["spav-murp-curriculum-2024-25", "spav-planning-lecture-plans-2026-27"],
        "housing-and-inclusion": ["spav-murp-curriculum-2024-25"],
        "spatial-toolkit": ["spav-mepm-curriculum-2024-25", "spav-mtp-curriculum-2024-25", "spav-planning-lecture-plans-2026-27"],
        "climate-and-ecology": ["spav-mepm-curriculum-2024-25", "spav-planning-lecture-plans-2026-27"],
        "transport-and-access": ["spav-mtp-curriculum-2024-25", "spav-planning-lecture-plans-2026-27"],
    }
    for path in data.get("paths", []):
        for item_id in path_ids.get(path["id"], []):
            if item_id not in path["items"]:
                path["items"].append(item_id)
    data["last_reviewed"] = "2026-11-14"
    backup_dir = BASE / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    learning_backup = backup_dir / f"digital-learning-before-spav-curricula-{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    shutil.copy2(LEARNING, learning_backup)
    temporary = LEARNING.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(LEARNING)
    return {"new_learning_records": added, "learning_total": len(data.get("items", [])), "learning_backup": str(learning_backup)}


def apply(db_path: Path = DB, *, create_backup: bool = True) -> dict:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
    validate(manifest)
    if not db_path.is_file():
        raise SystemExit(f"Database not found: {db_path}")
    backup = backup_database(db_path) if create_backup else None
    sys.path.insert(0, str(BASE / "backend"))
    import server
    from apply_coep_planning_curricula_2025 import DOMAIN_TERMS

    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    checked = stamp[:10]
    relative_manifest = str(MANIFEST.relative_to(BASE)).replace("\\", "/")
    file_id = "file-spav-planning-curricula-2024"
    result = {"programmes_added": 0, "semesters_added": 0, "courses_added": 0,
              "resource_links_added": 0, "provenance_rows_added": 0,
              "learning_records_added": 0, "backup": str(backup) if backup else None}
    conn = sqlite3.connect(db_path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=30000")
    try:
        conn.execute("BEGIN IMMEDIATE")
        university = conn.execute("SELECT * FROM universities WHERE university_id=? AND is_soft_deleted=0", (manifest["institution_id"],)).fetchone()
        if not university:
            raise ValueError("The SPA Vijayawada institution record is missing; the database was not changed.")
        attrs = json.loads(university["additional_verified_attributes_json"] or "{}")
        attrs["planning_curriculum_sources"] = {
            "reviewed_on": checked,
            "academic_year_snapshot": "2024-25",
            "programmes": [p["name"] for p in manifest["programmes"]],
            "current_lecture_plans_url": manifest["current_lecture_plans_url"],
            "source_note": manifest["source_note"],
        }
        conn.execute("UPDATE universities SET additional_verified_attributes_json=?,source_status_original=? WHERE university_id=?",
                     (json.dumps(attrs, ensure_ascii=False), "Official planning curricula curated; individual academic-year snapshots are dated", manifest["institution_id"]))

        size = MANIFEST.stat().st_size
        conn.execute("""INSERT OR IGNORE INTO files VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
            (file_id, "official_school_curricula", relative_manifest, MANIFEST.name, ".json", "application/json", size,
             datetime.fromtimestamp(MANIFEST.stat().st_mtime, timezone.utc).isoformat(), "UTF-8", "reviewed",
             json.dumps({"source_note": manifest["source_note"], "source_urls": [manifest["curriculum_landing_url"], manifest["current_lecture_plans_url"]],
                         "note": "Official SPAV course structures are linked, not copied; the curated manifest records course metadata and source-row provenance."}, ensure_ascii=False), None))

        sources = [(manifest["curriculum_landing_url"], "SPA Vijayawada · official course structures page"),
                   (manifest["current_lecture_plans_url"], "SPA Vijayawada · AY 2026–27 course-specific lecture-plan directory")]
        for programme in manifest["programmes"]:
            sources.extend([(programme["programme_url"], f"{programme['name']} · official programme page"),
                            (programme["structure_url"], f"{programme['name']} · AY 2024–25 course structure and detailed syllabus")])
        for url, label in sources:
            link_id = "link-" + stable("spav-curriculum-2024", manifest["institution_id"], url)
            cur = conn.execute("""INSERT OR IGNORE INTO resource_links VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (link_id, "university", manifest["institution_id"], url, server.normal_url(url), label,
                 "official_source_curation", None, "NOT_YET_CHECKED", None, None))
            result["resource_links_added"] += cur.rowcount

        common = manifest["common_semester"]
        relative_programme = {p["id"]: p for p in manifest["programmes"]}
        for programme in manifest["programmes"]:
            programme_id = programme["id"]
            metadata = {"department": manifest["department"], "curriculum_version": programme["curriculum_version"],
                        "curriculum_total_semesters": 4, "curriculum_total_credits": 120,
                        "curriculum_structure_url": programme["structure_url"], "curriculum_syllabus_url": programme["syllabus_url"],
                        "curriculum_landing_url": manifest["curriculum_landing_url"],
                        "current_lecture_plans_url": manifest["current_lecture_plans_url"],
                        "curriculum_reviewed_on": checked, "verification_status": "Verified from official department curriculum",
                        "selection_notes": programme["selection_notes"], "source_note": manifest["source_note"]}
            exists = conn.execute("SELECT 1 FROM programmes WHERE programme_id=?", (programme_id,)).fetchone()
            conn.execute("""INSERT INTO programmes VALUES (?,?,?,?,?,?,?,?,?,?,?,?,0)
                ON CONFLICT(programme_id) DO UPDATE SET
                university_id=excluded.university_id,programme_name_original=excluded.programme_name_original,
                programme_name_normalised=excluded.programme_name_normalised,degree_level_original=excluded.degree_level_original,
                specialisation_original=excluded.specialisation_original,duration_original=excluded.duration_original,
                programme_url_original=excluded.programme_url_original,syllabus_url_original=excluded.syllabus_url_original,
                semester_data_available=1,additional_verified_attributes_json=excluded.additional_verified_attributes_json,is_soft_deleted=0""",
                (programme_id, manifest["institution_id"], programme["name"], normal(programme["name"]),
                 programme["degree_level"], programme["specialisation"], programme["duration"],
                 "Not stated in curriculum snapshot", programme["programme_url"], programme["syllabus_url"], 1,
                 json.dumps(metadata, ensure_ascii=False)))
            if not exists:
                result["programmes_added"] += 1
            programme_links = [(programme["programme_url"], "Official programme profile"),
                               (programme["structure_url"], "AY 2024–25 structure and detailed syllabus"),
                               (manifest["current_lecture_plans_url"], "Current AY 2026–27 lecture-plan directory · selected odd-semester courses")]
            for url, label in programme_links:
                link_id = "link-" + stable("spav-programme-curriculum-2024", programme_id, url)
                cur = conn.execute("""INSERT OR IGNORE INTO resource_links VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (link_id, "university", manifest["institution_id"], url, server.normal_url(url),
                     f"{programme['name']} · {label}", "official_source_curation", None, "NOT_YET_CHECKED", None, None))
                result["resource_links_added"] += cur.rowcount

            term_rows = [common, *programme["semesters"]]
            semester_ids = {}
            for term in term_rows:
                seq = term["sequence"]
                existing = conn.execute("SELECT semester_id FROM semesters WHERE programme_id=? AND semester_sequence_num=?", (programme_id, seq)).fetchone()
                semester_id = existing["semester_id"] if existing else "sem-" + stable("spav-curriculum-2024", programme_id, seq)
                if existing:
                    conn.execute("UPDATE semesters SET semester_label_original=? WHERE semester_id=?", (term["label"], semester_id))
                else:
                    conn.execute("INSERT INTO semesters VALUES (?,?,?,?)", (semester_id, programme_id, term["label"], seq))
                    result["semesters_added"] += 1
                semester_ids[seq] = semester_id

            row_no = 0
            for term in term_rows:
                for course in term["courses"]:
                    row_no += 1
                    course_id = "course-" + stable("spav-curriculum-2024", programme_id, f"row-{row_no:03d}")
                    category = course["category"]
                    extra = {"source_url": programme["syllabus_url"], "source_structure_url": programme["structure_url"],
                             "source_landing_page": manifest["curriculum_landing_url"], "source_reviewed_on": checked,
                             "source_status_original": "Verified from official SPA Vijayawada AY 2024-25 course structure",
                             "verification_status": "Verified from official SPA Vijayawada AY 2024-25 course structure",
                             "curriculum_version": programme["curriculum_version"], "official_course_code_present": True,
                             "source_row_id": f"{programme_id}-row-{row_no:03d}", "semester_label": term["label"],
                             "semester_sequence_num": term["sequence"], "semester_total_credits": term["credits"],
                             "official_category": category, "official_category_label": CATEGORY_LABELS[category],
                             "is_planning_studio": category == "SC" and "studio" in course["title"].casefold(),
                             "selection_group": course.get("selection_group"), "selection_rule": course.get("selection_rule"),
                             "official_title_as_published": course.get("official_title_as_published")}
                    existing = conn.execute("SELECT additional_verified_attributes_json FROM courses WHERE course_id=?", (course_id,)).fetchone()
                    old_attrs = json.loads(existing["additional_verified_attributes_json"] or "{}") if existing else {}
                    course_type = CATEGORY_LABELS[category]
                    course_values = (programme_id, semester_ids[term["sequence"]], manifest["institution_id"], course.get("code"),
                                     course["title"], normal(course["title"]), course_type, str(course["credits"]),
                                     None, None, None, json.dumps({**old_attrs, **extra}, ensure_ascii=False))
                    if existing:
                        conn.execute("""UPDATE courses SET semester_id=?,course_code_original=?,course_title_original=?,course_title_normalised=?,
                            course_type_original=?,credits_original=?,additional_verified_attributes_json=? WHERE course_id=?""",
                            (course_values[1], course_values[3], course_values[4], course_values[5], course_values[6], course_values[7], course_values[11], course_id))
                    else:
                        conn.execute("INSERT INTO courses VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,0)",
                            (course_id, *course_values))
                        result["courses_added"] += 1

                    raw_id = "raw-" + stable("spav-curriculum-2024", course_id)
                    raw_payload = {**course, "programme": programme["name"], "curriculum_version": programme["curriculum_version"],
                                   "semester": term["label"], "source_urls": {"structure": programme["structure_url"],
                                   "programme": programme["programme_url"], "landing": manifest["curriculum_landing_url"]}}
                    conn.execute("INSERT OR IGNORE INTO raw_records VALUES (?,?,?,?,?,?,?,?,?)",
                        (raw_id, file_id, relative_manifest, term["label"], f"Official course-structure row {row_no}", None,
                         json.dumps(raw_payload, ensure_ascii=False), json.dumps([programme["structure_url"], programme["programme_url"]], ensure_ascii=False), stamp))
                    provenance = [("course_title_original", course["title"]), ("course_code_original", course.get("code")),
                                  ("credits_original", course["credits"]), ("course_type_original", course_type),
                                  ("semester_id", semester_ids[term["sequence"]])]
                    for field_name, value in provenance:
                        if value is None:
                            continue
                        provenance_id = "prov-" + stable("spav-curriculum-2024", course_id, field_name)
                        cur = conn.execute("""INSERT OR IGNORE INTO field_provenance VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                            (provenance_id, "course", course_id, field_name, raw_id, file_id, relative_manifest,
                             term["label"], f"Official AY 2024-25 structure · row {row_no}",
                             "Verified from official department curriculum", stamp))
                        result["provenance_rows_added"] += cur.rowcount

                    haystack = (course["title"] + " " + category).casefold()
                    for domain, keywords in DOMAIN_TERMS.items():
                        hits = [word for word in keywords if word in haystack]
                        if hits:
                            conn.execute("""INSERT OR IGNORE INTO enrichment_course_domains
                                (course_id,domain_name,provenance_status,inference_method,confidence_score,matched_keywords_json,manual_override_domain,override_by_user)
                                VALUES (?,?,?,?,?,?,NULL,0)""",
                                (course_id, domain, "Inferred", "lexicon_keyword_match_v1", 0.85, json.dumps(hits, ensure_ascii=False)))
                    server.index_entity(conn, "course", course_id)
            server.index_entity(conn, "programme", programme_id)

        server.index_entity(conn, "university", manifest["institution_id"])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    result.update(update_learning_catalogue())
    return result


if __name__ == "__main__":
    print(json.dumps(apply(), ensure_ascii=False, indent=2))
