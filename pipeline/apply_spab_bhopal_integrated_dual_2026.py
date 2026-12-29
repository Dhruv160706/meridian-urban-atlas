"""Apply SPA Bhopal's 2026-onward integrated B.Plan-M.Plan URP curriculum."""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DB = BASE / "data" / "knowledge.sqlite"
MANIFEST = BASE / "data" / "curated" / "spab_bhopal_integrated_dual_2026.json"


def stable(*parts: object) -> str:
    raw = "|".join("" if item is None else str(item) for item in parts)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def normal(value: object) -> str:
    import re
    import unicodedata
    text = unicodedata.normalize("NFC", str(value or "")).casefold()
    return re.sub(r"\s+", " ", text).strip()


def validate(manifest: dict) -> None:
    programme = manifest["programme"]
    courses = manifest.get("courses", [])
    terms = programme.get("semesters", [])
    codes = [course.get("code") for course in courses]
    if len(courses) != 80 or len(set(codes)) != len(codes):
        raise ValueError("The integrated URP curriculum must contain 80 unique course and elective-option rows.")
    if [term.get("sequence") for term in terms] != list(range(1, 11)):
        raise ValueError("The integrated curriculum must preserve ten ordered semesters.")
    if any(course.get("semester") not in range(1, 11) for course in courses):
        raise ValueError("A course is outside the ten-semester integrated route.")
    source = manifest["source"]
    if not (BASE / source["local_copy"]).is_file():
        raise ValueError("The official integrated curriculum PDF is missing.")
    for key in ("related_bplan_local_copy", "related_murp_local_copy"):
        if not (BASE / source[key]).is_file():
            raise ValueError(f"A referenced parallel curriculum source is missing: {source[key]}")

    learning = json.loads((BASE / "frontend" / "assets" / "digital-learning.json").read_text(encoding="utf-8"))
    code_to_guide = {code: guide["id"] for guide in learning["subject_guides"] for code in guide.get("course_codes", [])}
    if any(not course.get("guide") or code_to_guide.get(course["code"]) != course["guide"] for course in courses):
        raise ValueError("Every integrated course must point to its existing subject reading route.")

    group_rules = {(int(row["semester"]), row["group"]): row for row in programme.get("selection_groups", [])}
    by_semester = {sequence: [] for sequence in range(1, 11)}
    for course in courses:
        by_semester[course["semester"]].append(course)
    for sequence, rows in by_semester.items():
        groups: dict[str, list[dict]] = {}
        total = 0
        for row in rows:
            if row.get("group"):
                groups.setdefault(row["group"], []).append(row)
            elif row.get("counts_in_semester_total", True):
                total += int(str(row["credits"]).rstrip("*"))
        for group, options in groups.items():
            rule = group_rules.get((sequence, group))
            credits = {int(str(option["credits"]).rstrip("*")) for option in options}
            if not rule or len(credits) != 1 or len(options) != rule["options"]:
                raise ValueError(f"Semester {sequence} choice group {group} does not match its source rule.")
            if not all(option.get("selection") for option in options):
                raise ValueError(f"Semester {sequence} choice group {group} has no visible selection rule.")
            total += next(iter(credits)) * int(rule["choose"])
        if total != programme["semester_total_credits"]:
            raise ValueError(f"Semester {sequence} does not total the published 20 credits after choices.")
        if {group for term, group in group_rules if term == sequence} != set(groups):
            raise ValueError(f"Semester {sequence} has a missing or unused selection-group rule.")

    bplan = json.loads((BASE / "data" / "curated" / "spab_bhopal_bplan_2026.json").read_text(encoding="utf-8"))
    murp = json.loads((BASE / "data" / "curated" / "spab_bhopal_murp_2026.json").read_text(encoding="utf-8"))
    new_by_code = {course["code"]: course for course in courses}
    bplan_by_code = {course["code"]: course for course in bplan["courses"]}
    murp_by_code = {course["code"]: course for course in murp["courses"]}
    for code in (course["code"] for course in courses if course["semester"] <= 6):
        new, old = new_by_code[code], bplan_by_code.get(code)
        if not old or (new["title"], new["credits"]) != (old["title"], old["credits"]):
            raise ValueError(f"The shared B.Plan course {code} differs from its separately listed 2026 curriculum.")
    for course in courses:
        if course["semester"] >= 8:
            old = murp_by_code.get(course["code"])
            if not old or (course["title"], course["credits"]) != (old["title"], old["credits"]):
                raise ValueError(f"The advanced URP course {course['code']} differs from the separately listed MURP curriculum.")
    if programme["semester_total_credits"] * len(terms) != programme["programme_total_credits"]:
        raise ValueError("Semester and integrated degree credit totals do not reconcile.")


def apply(db_path: Path = DB, *, create_backup: bool = True) -> dict:
    if not db_path.exists():
        raise SystemExit(f"Database not found: {db_path}")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    validate(manifest)
    source = manifest["source"]
    programme = manifest["programme"]
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = None
    if create_backup:
        backup_dir = db_path.parent / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)
        backup = backup_dir / f"knowledge-before-spab-integrated-dual-2026-{stamp}.sqlite3"
        with sqlite3.connect(db_path) as original, sqlite3.connect(backup) as target:
            original.backup(target)

    sys.path.insert(0, str(BASE / "backend"))
    sys.path.insert(0, str(BASE / "pipeline"))
    import server
    import run_pipeline

    learning = json.loads((BASE / "frontend" / "assets" / "digital-learning.json").read_text(encoding="utf-8"))
    guide_by_code = {code: guide["id"] for guide in learning["subject_guides"] for code in guide.get("course_codes", [])}
    guide_by_id = {guide["id"]: guide for guide in learning["subject_guides"]}
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    source_id = "file-" + stable("spab-integrated-dual-2026", source["document_url"])
    related_sources = {
        source["related_bplan_document_url"]: {
            "namespace": "spab-bplan-2026", "path": source["related_bplan_local_copy"],
            "title": "B.Plan 2026-onward parallel course details",
        },
        source["related_murp_document_url"]: {
            "namespace": "spab-murp-2026", "path": source["related_murp_local_copy"],
            "title": "MURP 2026-batch-onward parallel course details",
        },
    }
    related_source_ids = {url: "file-" + stable(meta["namespace"], url) for url, meta in related_sources.items()}
    result = {"courses_added": 0, "courses_updated": 0, "semesters_added": 0,
              "provenance_rows_added": 0, "source_links_added": 0, "domains_added": 0,
              "overlap_candidates_added": 0, "backup": str(backup) if backup else None}
    conn = sqlite3.connect(db_path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=30000")
    try:
        conn.execute("BEGIN IMMEDIATE")
        university = conn.execute("SELECT * FROM universities WHERE university_id=?", (programme["university_id"],)).fetchone()
        if not university:
            raise ValueError("SPA Bhopal was not found in the local catalogue.")
        degree = conn.execute("SELECT * FROM programmes WHERE programme_id=?", (programme["programme_id"],)).fetchone()
        if degree:
            existing = json.loads(degree["additional_verified_attributes_json"] or "{}")
            if not existing.get("curriculum_version", "").startswith("BPlan-MPlan Dual Degree"):
                raise ValueError("The target programme ID is already used by an unrelated programme.")
        else:
            conn.execute(
                "INSERT INTO programmes VALUES (?,?,?,?,?,?,?,?,?,?,1,?,0)",
                (programme["programme_id"], programme["university_id"], programme["title"], normal(programme["title"]),
                 programme["degree_level"], programme["specialisation"], programme["duration"], None,
                 source["programme_url"], source["landing_url"], "{}"),
            )
            degree = conn.execute("SELECT * FROM programmes WHERE programme_id=?", (programme["programme_id"],)).fetchone()

        file_sources = [(source_id, source["local_copy"], source["document_url"], source["landing_url"],
                         source["document_title"], source["department_file_label"])]
        for url, meta in related_sources.items():
            file_sources.append((related_source_ids[url], meta["path"], url, source["landing_url"], meta["title"], Path(meta["path"]).name))
        for fid, local_path, url, landing, title, label in file_sources:
            path = BASE / local_path
            conn.execute("INSERT OR IGNORE INTO files VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                         (fid, "official_school_curricula", local_path, path.name, ".pdf", "application/pdf",
                          path.stat().st_size, None, "binary", "parsed",
                          json.dumps({"source_url": url, "landing_url": landing, "document_title": title,
                                      "department_file_label": label}, ensure_ascii=False), None))
        document_raw_id = "raw-" + stable("spab-integrated-dual-2026", "source-document")
        conn.execute("INSERT OR IGNORE INTO raw_records VALUES (?,?,?,?,?,?,?,?,?)",
                     (document_raw_id, source_id, source["local_copy"], "Document register", "PDF cover and department syllabus listing",
                      None, json.dumps(source, ensure_ascii=False), json.dumps([source["landing_url"], source["document_url"]]), now))

        attrs = json.loads(degree["additional_verified_attributes_json"] or "{}")
        attrs.update({
            "department": source["department"], "curriculum_version": source["department_file_label"],
            "curriculum_document_title": source["document_title"], "curriculum_approved_by": source["approved_by"],
            "curriculum_document_date": source["document_date"], "curriculum_reviewed_on": source["reviewed_on"],
            "curriculum_total_semesters": 10, "curriculum_credits_per_semester": 20,
            "curriculum_total_credits": programme["programme_total_credits"], "curriculum_course_option_rows": 80,
            "curriculum_source_url": source["document_url"], "curriculum_landing_url": source["landing_url"],
            "curriculum_source_note": source["notes"], "curriculum_major_specialisations": programme["major_specialisations"],
            "curriculum_major_rule": programme["major_rule"], "curriculum_exit_options": programme["exit_options"],
            "curriculum_selection_groups": programme["selection_groups"],
            "curriculum_stream_captured": "Urban and Regional Planning (URP)",
            "curriculum_source_status": "Verified from official SPA Bhopal department curriculum listing and PDF",
        })
        conn.execute(
            """UPDATE programmes SET programme_name_original=?,programme_name_normalised=?,degree_level_original=?,
               specialisation_original=?,duration_original=?,programme_url_original=?,syllabus_url_original=?,
               semester_data_available=1,additional_verified_attributes_json=? WHERE programme_id=?""",
            (programme["title"], normal(programme["title"]), programme["degree_level"], programme["specialisation"],
             programme["duration"], source["programme_url"], source["landing_url"], json.dumps(attrs, ensure_ascii=False),
             programme["programme_id"]),
        )
        university_attrs = json.loads(university["additional_verified_attributes_json"] or "{}")
        university_attrs["integrated_dual_degree_curriculum_version"] = source["department_file_label"]
        university_attrs["integrated_dual_degree_curriculum_source"] = source["landing_url"]
        university_attrs["source_urls"] = list(dict.fromkeys([*(university_attrs.get("source_urls") or []),
            source["landing_url"], source["document_url"], source["related_bplan_document_url"], source["related_murp_document_url"]]))
        conn.execute("UPDATE universities SET additional_verified_attributes_json=? WHERE university_id=?",
                     (json.dumps(university_attrs, ensure_ascii=False), programme["university_id"]))

        term_by_sequence = {term["sequence"]: term for term in programme["semesters"]}
        term_ids = {}
        for term in programme["semesters"]:
            term_id = "sem-" + stable("spab-integrated-dual-2026", programme["programme_id"], term["sequence"])
            existing = conn.execute("SELECT semester_id FROM semesters WHERE programme_id=? AND semester_sequence_num=?",
                                    (programme["programme_id"], term["sequence"])).fetchone()
            if existing:
                term_id = existing["semester_id"]
                conn.execute("UPDATE semesters SET semester_label_original=? WHERE semester_id=?", (term["label"], term_id))
            else:
                conn.execute("INSERT INTO semesters VALUES (?,?,?,?)", (term_id, programme["programme_id"], term["label"], term["sequence"]))
                result["semesters_added"] += 1
            term_ids[term["sequence"]] = term_id

        for course in manifest["courses"]:
            term = term_by_sequence[course["semester"]]
            course_id = "course-" + stable("spab-integrated-dual-2026", programme["programme_id"], course["code"])
            guide_id = guide_by_code[course["code"]]
            attrs = {
                "source_url": source["document_url"], "source_landing_page": source["landing_url"],
                "source_reviewed_on": source["reviewed_on"],
                "verification_status": "Verified from official department curriculum",
                "curriculum_version": source["department_file_label"], "curriculum_approved_by": source["approved_by"],
                "source_page": course["source_page"], "semester_sequence_num": course["semester"],
                "semester_label": term["label"], "semester_focus": term["focus"],
                "semester_total_credits": programme["semester_total_credits"], "semester_note": term["note"],
                "semester_source_blocks": term.get("blocks", []), "course_source_block": course.get("block") or course.get("semester_source_block"),
                "course_learning_domain": course.get("learning_domain"), "evaluation_method": course.get("evaluation"),
                "selection_group": course.get("group"), "selection_rule": course.get("selection"),
                "official_category": course.get("type"), "is_planning_studio": bool(course.get("studio")),
                "recommended_reading_guide": guide_id, "recommended_reading_title": guide_by_id[guide_id]["title"],
            }
            description_url = course.get("description_source_url") or course.get("detail_source_document_url")
            description_page = course.get("description_source_page") or course.get("detail_source_page")
            if description_url:
                attrs["description_source_url"] = description_url
                attrs["description_source_page"] = description_page
            title, course_type, description = course["title"], course.get("type"), course.get("description")
            old = conn.execute("SELECT course_id,additional_verified_attributes_json FROM courses WHERE programme_id=? AND course_code_original=?",
                               (programme["programme_id"], course["code"])).fetchone()
            if old:
                course_id = old["course_id"]
                attrs = {**json.loads(old["additional_verified_attributes_json"] or "{}"), **attrs}
                conn.execute("""UPDATE courses SET semester_id=?,course_title_original=?,course_title_normalised=?,
                               course_type_original=?,credits_original=?,syllabus_description_original=COALESCE(?,syllabus_description_original),
                               additional_verified_attributes_json=? WHERE course_id=?""",
                             (term_ids[course["semester"]], title, normal(title), course_type, course["credits"], description,
                              json.dumps(attrs, ensure_ascii=False), course_id))
                result["courses_updated"] += 1
            else:
                conn.execute("INSERT INTO courses VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,0)",
                             (course_id, programme["programme_id"], term_ids[course["semester"]], programme["university_id"],
                              course["code"], title, normal(title), course_type, course["credits"], None, description, None,
                              json.dumps(attrs, ensure_ascii=False)))
                result["courses_added"] += 1

            scheme_raw_id = "raw-" + stable("spab-integrated-dual-2026", course["code"])
            scheme_ref = f"Integrated semester scheme PDF page {course['source_page']}"
            conn.execute("INSERT OR IGNORE INTO raw_records VALUES (?,?,?,?,?,?,?,?,?)",
                         (scheme_raw_id, source_id, source["local_copy"], term["label"], scheme_ref, None,
                          json.dumps({**course, "term": term, "source": source}, ensure_ascii=False),
                          json.dumps([source["landing_url"], source["document_url"]]), now))
            fields = {"course_code_original": course["code"], "course_title_original": title,
                      "credits_original": course["credits"], "course_type_original": course_type,
                      "semester_id": term_ids[course["semester"]]}
            for field_name, value in fields.items():
                conn.execute("INSERT OR IGNORE INTO field_provenance VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                             ("prov-" + stable("spab-integrated-dual-2026", course_id, field_name), "course", course_id,
                              field_name, scheme_raw_id, source_id, source["local_copy"], term["label"], scheme_ref,
                              "Verified from official SPA Bhopal integrated curriculum", now))
                result["provenance_rows_added"] += conn.execute("SELECT changes()").fetchone()[0]
            if description and description_url:
                desc_source_id = related_source_ids.get(description_url)
                source_meta = related_sources.get(description_url)
                if not desc_source_id or not source_meta:
                    raise ValueError(f"Unregistered parallel course-description source for {course['code']}.")
                namespace = source_meta["namespace"]
                detail_raw_id = "raw-" + stable(namespace, course["code"])
                detail_ref = f"Parallel curriculum course-detail PDF page {description_page}"
                detail_path = source_meta["path"]
                conn.execute("INSERT OR IGNORE INTO field_provenance VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                             ("prov-" + stable("spab-integrated-dual-2026-description", course_id), "course", course_id,
                              "syllabus_description_original", detail_raw_id, desc_source_id, detail_path, term["label"],
                              detail_ref, "Verified from matching official parallel curriculum course code", now))
                result["provenance_rows_added"] += conn.execute("SELECT changes()").fetchone()[0]

            domain_text = " ".join((title, description or "", course_type or "")).casefold()
            domains = [(domain, [word for word in words if word in domain_text])
                       for domain, words in run_pipeline.DOMAINS.items() if any(word in domain_text for word in words)]
            if not domains:
                domains = [("Unclassified", [])]
            for domain, hits in domains:
                cur = conn.execute("""INSERT OR IGNORE INTO enrichment_course_domains
                    (course_id,domain_name,provenance_status,inference_method,confidence_score,matched_keywords_json,manual_override_domain,override_by_user)
                    VALUES (?,?,?,?,?,?,NULL,0)""",
                    (course_id, domain, "Inferred", "lexicon_keyword_match_v1", 0.85 if hits else 0.25,
                     json.dumps(hits, ensure_ascii=False)))
                result["domains_added"] += cur.rowcount
            server.index_entity(conn, "course", course_id)

        source_links = [(source["landing_url"], "URP Department · integrated dual degree curriculum listing"),
                        (source["document_url"], "SPA Bhopal · integrated B.Plan-M.Plan URP scheme and syllabus"),
                        (source["related_bplan_document_url"], "SPA Bhopal · standalone B.Plan 2026-onward parallel course details"),
                        (source["related_murp_document_url"], "SPA Bhopal · standalone MURP 2026-onward parallel course details")]
        for url, anchor in source_links:
            conn.execute("INSERT OR IGNORE INTO resource_links VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                         ("link-" + stable("spab-integrated-dual-2026", programme["university_id"], url), "university",
                          programme["university_id"], url, normal(url), anchor, "official_source_curation", "200", "OK", url, now))
            result["source_links_added"] += conn.execute("SELECT changes()").fetchone()[0]

        new_rows = conn.execute("SELECT course_id,university_id,course_title_normalised FROM courses WHERE programme_id=?",
                                (programme["programme_id"],)).fetchall()
        others = conn.execute("SELECT course_id,university_id,course_title_normalised FROM courses WHERE university_id<>? AND is_soft_deleted=0",
                              (programme["university_id"],)).fetchall()
        for first in new_rows:
            first_title = normal(first["course_title_normalised"])
            for other in others:
                other_title = normal(other["course_title_normalised"])
                similarity = difflib.SequenceMatcher(None, first_title, other_title).ratio()
                if similarity < 0.88:
                    continue
                course_a, course_b = sorted((first["course_id"], other["course_id"]))
                common = conn.execute("SELECT domain_name FROM enrichment_course_domains WHERE course_id=? INTERSECT SELECT domain_name FROM enrichment_course_domains WHERE course_id=?",
                                      (course_a, course_b)).fetchone()
                common_domain = common[0] if common else None
                if conn.execute("SELECT 1 FROM enrichment_course_overlaps WHERE course_id_a=? AND course_id_b=? AND shared_domain IS ?",
                                (course_a, course_b, common_domain)).fetchone():
                    continue
                conn.execute("INSERT OR IGNORE INTO enrichment_course_overlaps VALUES (?,?,?,?,?,'UNREVIEWED')",
                             (course_a, course_b, "EXACT_MATCH" if first_title == other_title else "FUZZY_MATCH",
                              round(similarity, 4), common_domain))
                result["overlap_candidates_added"] += conn.execute("SELECT changes()").fetchone()[0]

        conn.execute("INSERT OR IGNORE INTO source_link_checks VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                     ("check-" + stable("spab-integrated-dual-2026", source["document_url"]), now,
                      source["document_url"], "200", "Official integrated syllabus downloaded and reviewed",
                      source["document_url"], "application/pdf", str(len(manifest["courses"])),
                      ",".join(course["code"] for course in manifest["courses"]),
                      "PDF cover, exit table and semester summary tables on pages 6, 28, 38, 48, 58, 64, 74 and 86 visually checked; parallel course descriptions preserve their own source pages.", document_raw_id))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Back up and apply the reviewed integrated curriculum")
    parser.add_argument("--database", type=Path, default=DB)
    args = parser.parse_args()
    if not args.apply:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        validate(manifest)
        print(f"Validated {len(manifest['courses'])} course options across ten semesters; no database writes performed.")
        return
    print(json.dumps(apply(args.database), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
