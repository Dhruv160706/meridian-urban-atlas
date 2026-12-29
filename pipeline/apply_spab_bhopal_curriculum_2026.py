"""Apply the official SPA Bhopal B.Plan 2026-onward curriculum to the local catalogue."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DB = BASE / "data" / "knowledge.sqlite"
MANIFEST = BASE / "data" / "curated" / "spab_bhopal_bplan_2026.json"


def stable(*parts: object) -> str:
    raw = "|".join("" if item is None else str(item) for item in parts)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def normal(value: object) -> str:
    import re
    import unicodedata
    text = unicodedata.normalize("NFC", str(value or "")).casefold()
    return re.sub(r"\s+", " ", text).strip()


def validate(manifest: dict) -> None:
    courses = manifest.get("courses", [])
    semesters = manifest.get("programme", {}).get("semesters", [])
    codes = [course.get("code") for course in courses]
    sequences = [term.get("sequence") for term in semesters]
    if len(courses) != 62 or len(codes) != len(set(codes)):
        raise ValueError("The reviewed curriculum must contain 62 uniquely coded course options.")
    if sequences != list(range(1, 9)):
        raise ValueError("The curriculum must describe eight ordered semesters.")
    if any(course.get("semester") not in sequences for course in courses):
        raise ValueError("A course refers to a semester outside this curriculum.")
    if sum(bool(course.get("studio")) for course in courses) != 6:
        # Semesters 7 and 8 each offer two thesis/project routes; both routes
        # are described in the journey but are not tagged as ordinary studios.
        raise ValueError("The curriculum should retain the six named planning labs.")
    learning = json.loads((BASE / "frontend" / "assets" / "digital-learning.json").read_text(encoding="utf-8"))
    guide_codes = [
        code for guide in learning.get("subject_guides", [])
        for code in guide.get("course_codes", []) if code.startswith("BPLN")
    ]
    if len(guide_codes) != len(set(guide_codes)) or set(guide_codes) != set(codes):
        raise ValueError("Every course needs exactly one unique subject reading route.")


def apply(db_path: Path = DB, *, create_backup: bool = True) -> dict:
    if not db_path.exists():
        raise SystemExit(f"Database not found: {db_path}")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    validate(manifest)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = None
    if create_backup:
        backup_dir = db_path.parent / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)
        backup = backup_dir / f"knowledge-before-spab-bplan-2026-{stamp}.sqlite3"
        with sqlite3.connect(db_path) as source, sqlite3.connect(backup) as target:
            source.backup(target)

    sys.path.insert(0, str(BASE / "backend"))
    sys.path.insert(0, str(BASE / "pipeline"))
    import server
    import run_pipeline

    source = manifest["source"]
    programme = manifest["programme"]
    learning = json.loads((BASE / "frontend" / "assets" / "digital-learning.json").read_text(encoding="utf-8"))
    reading_guides_by_course = {
        code: guide["id"] for guide in learning.get("subject_guides", []) for code in guide.get("course_codes", [])
    }
    reading_guides_by_id = {guide["id"]: guide for guide in learning.get("subject_guides", [])}
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    source_id = "file-" + stable("spab-bplan-2026", source["document_url"])
    result = {"courses_added": 0, "courses_updated": 0, "semesters_added": 0,
              "provenance_rows_added": 0, "source_links_added": 0, "domains_added": 0,
              "overlap_candidates_added": 0, "backup": str(backup) if backup else None}

    conn = sqlite3.connect(db_path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=30000")
    try:
        conn.execute("BEGIN IMMEDIATE")
        university = conn.execute(
            "SELECT * FROM universities WHERE university_id=?", (programme["university_id"],)
        ).fetchone()
        degree = conn.execute(
            "SELECT * FROM programmes WHERE programme_id=? AND university_id=?",
            (programme["programme_id"], programme["university_id"]),
        ).fetchone()
        if not university or not degree:
            raise ValueError("The existing SPA Bhopal university and B.Plan programme records were not found.")

        # Preserve the approved source in the local catalogue's raw/provenance layers.
        local_pdf = BASE / source["local_copy"]
        file_row = (
            source_id, "official_school_curricula", source["local_copy"],
            Path(source["local_copy"]).name, ".pdf", "application/pdf",
            local_pdf.stat().st_size if local_pdf.exists() else None,
            None, "binary", "parsed",
            json.dumps({"source_url": source["document_url"], "landing_url": source["landing_url"],
                        "document_title": source["document_title"], "department_file_label": source["department_file_label"],
                        "approved_by": source["approved_by"], "document_date": source["document_date"]}, ensure_ascii=False),
            None,
        )
        conn.execute("INSERT OR IGNORE INTO files VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", file_row)
        document_raw_id = "raw-" + stable("spab-bplan-2026", "source-document")
        conn.execute(
            "INSERT OR IGNORE INTO raw_records VALUES (?,?,?,?,?,?,?,?,?)",
            (document_raw_id, source_id, source["local_copy"], "Document register", "PDF cover and department listing",
             None, json.dumps(source, ensure_ascii=False), json.dumps([source["landing_url"], source["document_url"]]), now),
        )

        attrs = json.loads(degree["additional_verified_attributes_json"] or "{}")
        attrs.update({
            "curriculum_version": source["department_file_label"],
            "curriculum_document_title": source["document_title"],
            "curriculum_approved_by": source["approved_by"],
            "curriculum_document_date": source["document_date"],
            "curriculum_reviewed_on": source["reviewed_on"],
            "curriculum_total_semesters": 8,
            "curriculum_credits_per_semester": 20,
            "curriculum_source_url": source["document_url"],
            "curriculum_landing_url": source["landing_url"],
            "curriculum_source_note": source["notes"],
            "source_status_original": "Verified from official department curriculum",
        })
        conn.execute(
            """UPDATE programmes SET duration_original=?,syllabus_url_original=?,semester_data_available=1,
               additional_verified_attributes_json=? WHERE programme_id=?""",
            (programme["duration"], source["landing_url"], json.dumps(attrs, ensure_ascii=False), programme["programme_id"]),
        )
        university_attrs = json.loads(university["additional_verified_attributes_json"] or "{}")
        university_attrs["bplan_curriculum_version"] = source["department_file_label"]
        university_attrs["bplan_curriculum_approved_by"] = source["approved_by"]
        university_attrs["bplan_curriculum_source"] = source["landing_url"]
        university_attrs["source_urls"] = list(dict.fromkeys(
            [*(university_attrs.get("source_urls") or []), source["landing_url"], source["institution_url"], source["document_url"]]
        ))
        university_attrs["version_notes"] = (
            "Current B.Plan course rows follow the department-published 'B.Plan 2026 onwards' syllabus, "
            "approved by SPA Bhopal's Board of Governors on 3 February 2025. A separate 2018 Senate-approved "
            "The B.Plan and MURP 2026-batch-onward curricula are kept in separate programme records; the older 2018 B.Plan syllabus is not mixed into current semester records."
        )
        conn.execute(
            "UPDATE universities SET website_url_original=COALESCE(website_url_original,?),additional_verified_attributes_json=? WHERE university_id=?",
            (source["institution_url"], json.dumps(university_attrs, ensure_ascii=False), programme["university_id"]),
        )

        term_ids: dict[int, str] = {}
        term_by_sequence = {term["sequence"]: term for term in programme["semesters"]}
        for term in programme["semesters"]:
            term_id = "sem-" + stable("spab-bplan-2026", programme["programme_id"], term["sequence"])
            existing = conn.execute(
                "SELECT semester_id FROM semesters WHERE programme_id=? AND semester_sequence_num=?",
                (programme["programme_id"], term["sequence"]),
            ).fetchone()
            if existing:
                term_id = existing["semester_id"]
                conn.execute(
                    "UPDATE semesters SET semester_label_original=? WHERE semester_id=?",
                    (term["label"], term_id),
                )
            else:
                conn.execute("INSERT INTO semesters VALUES (?,?,?,?)", (term_id, programme["programme_id"], term["label"], term["sequence"]))
                result["semesters_added"] += 1
            term_ids[term["sequence"]] = term_id

        for course in manifest["courses"]:
            term = term_by_sequence[course["semester"]]
            course_id = "course-" + stable("spab-bplan-2026", programme["programme_id"], course["code"])
            domain_text = " ".join((course["title"], course.get("description", ""), course.get("type", ""))).casefold()
            domains = []
            for domain, keywords in run_pipeline.DOMAINS.items():
                hits = [keyword for keyword in keywords if keyword in domain_text]
                if hits:
                    domains.append((domain, hits))
            if not domains:
                domains = [("Unclassified", [])]

            course_attrs = {
                "source_url": source["document_url"],
                "source_landing_page": source["landing_url"],
                "source_reviewed_on": source["reviewed_on"],
                "source_status_original": "Verified from official department curriculum",
                "verification_status": "Verified from official department curriculum",
                "curriculum_version": source["department_file_label"],
                "curriculum_approved_by": source["approved_by"],
                "source_page": term["source_page"],
                "detail_page": course.get("detail_page"),
                "learning_domain": None,
                "evaluation_method": course["evaluation"],
                "semester_label": term["label"],
                "semester_sequence_num": course["semester"],
                "semester_focus": term["focus"],
                "semester_total_credits": programme["semester_total_credits"],
                "semester_note": term["note"],
                "counts_in_semester_total": course.get("counts_in_semester_total", True),
                "selection_group": course.get("group"),
                "selection_rule": course.get("selection"),
                "official_category": course["type"],
                "is_planning_studio": bool(course.get("studio")),
                "recommended_reading_guide": reading_guides_by_course[course["code"]],
                "recommended_reading_title": reading_guides_by_id[reading_guides_by_course[course["code"]]]["title"],
            }
            existing = conn.execute(
                "SELECT course_id,additional_verified_attributes_json FROM courses WHERE programme_id=? AND course_code_original=?",
                (programme["programme_id"], course["code"]),
            ).fetchone()
            if existing:
                course_id = existing["course_id"]
                existing_attrs = json.loads(existing["additional_verified_attributes_json"] or "{}")
                merged_attrs = {**existing_attrs, **course_attrs}
                conn.execute(
                    """UPDATE courses SET semester_id=?,course_title_original=?,course_title_normalised=?,
                       course_type_original=?,credits_original=?,syllabus_description_original=COALESCE(?,syllabus_description_original),
                       additional_verified_attributes_json=? WHERE course_id=?""",
                    (term_ids[course["semester"]], course["title"], normal(course["title"]), course["type"],
                     course["credits"], course.get("description"), json.dumps(merged_attrs, ensure_ascii=False), course_id),
                )
                result["courses_updated"] += 1
            else:
                conn.execute(
                    "INSERT INTO courses VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,0)",
                    (course_id, programme["programme_id"], term_ids[course["semester"]], programme["university_id"],
                     course["code"], course["title"], normal(course["title"]), course["type"], course["credits"],
                     None, course.get("description"), None, json.dumps(course_attrs, ensure_ascii=False)),
                )
                result["courses_added"] += 1

            raw_id = "raw-" + stable("spab-bplan-2026", course["code"])
            row_ref = f"Semester summary PDF page {term['source_page']}"
            if course.get("detail_page"):
                row_ref += f"; course details PDF page {course['detail_page']}"
            raw_payload = {**course, "semester": term, "source": source}
            conn.execute(
                """INSERT OR IGNORE INTO raw_records VALUES (?,?,?,?,?,?,?,?,?)""",
                (raw_id, source_id, source["local_copy"], term["label"], row_ref, None,
                 json.dumps(raw_payload, ensure_ascii=False), json.dumps([source["document_url"], source["landing_url"]]), now),
            )
            field_values = {
                "course_code_original": course["code"],
                "course_title_original": course["title"],
                "credits_original": course["credits"],
                "course_type_original": course["type"],
                "semester_id": term_ids[course["semester"]],
            }
            for field_name in field_values:
                provenance_id = "prov-" + stable("spab-bplan-2026", course_id, field_name)
                cur = conn.execute(
                    """INSERT OR IGNORE INTO field_provenance VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (provenance_id, "course", course_id, field_name, raw_id, source_id, source["local_copy"],
                     term["label"], row_ref, "Verified from official SPA Bhopal curriculum", now),
                )
                result["provenance_rows_added"] += cur.rowcount

            for domain, hits in domains:
                cur = conn.execute(
                    """INSERT OR IGNORE INTO enrichment_course_domains
                       (course_id,domain_name,provenance_status,inference_method,confidence_score,matched_keywords_json,manual_override_domain,override_by_user)
                       VALUES (?,?,?,?,?,?,NULL,0)""",
                    (course_id, domain, "Inferred", "lexicon_keyword_match_v1", 0.85 if hits else 0.25,
                     json.dumps(hits, ensure_ascii=False)),
                )
                result["domains_added"] += cur.rowcount
            server.index_entity(conn, "course", course_id)

        for url, anchor in (
            (source["landing_url"], "URP Department · B.Plan syllabus list"),
            (source["document_url"], "B.Plan 2026 onwards · approved scheme and syllabus PDF"),
            (source["institution_url"], "SPA Bhopal · Bachelor of Planning programme"),
        ):
            link_id = "link-" + stable("spab-bplan-2026", programme["university_id"], url)
            cur = conn.execute(
                """INSERT OR IGNORE INTO resource_links VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (link_id, "university", programme["university_id"], url, normal(url), anchor,
                 "official_source_curation", "200", "OK", url, now),
            )
            result["source_links_added"] += cur.rowcount

        # Keep the curriculum comparator's heuristic overlaps current; the UI labels
        # every such match as a lead for human review, never as course equivalence.
        new_rows = conn.execute(
            "SELECT course_id,university_id,course_title_normalised FROM courses WHERE programme_id=?",
            (programme["programme_id"],),
        ).fetchall()
        others = conn.execute(
            "SELECT course_id,university_id,course_title_normalised FROM courses WHERE university_id<>? AND is_soft_deleted=0",
            (programme["university_id"],),
        ).fetchall()
        import difflib
        for first in new_rows:
            a = normal(first["course_title_normalised"])
            for other in others:
                b = normal(other["course_title_normalised"])
                similarity = difflib.SequenceMatcher(None, a, b).ratio()
                if similarity < 0.88:
                    continue
                course_a, course_b = sorted((first["course_id"], other["course_id"]))
                common = conn.execute(
                    "SELECT domain_name FROM enrichment_course_domains WHERE course_id=? INTERSECT SELECT domain_name FROM enrichment_course_domains WHERE course_id=?",
                    (course_a, course_b),
                ).fetchone()
                conn.execute(
                    "INSERT OR IGNORE INTO enrichment_course_overlaps VALUES (?,?,?,?,?,'UNREVIEWED')",
                    (course_a, course_b, "EXACT_MATCH" if a == b else "FUZZY_MATCH", round(similarity, 4), common[0] if common else None),
                )
                result["overlap_candidates_added"] += 1

        conn.execute("INSERT OR IGNORE INTO source_link_checks VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                     ("check-" + stable("spab-bplan-2026", source["document_url"]), now,
                      source["document_url"], "200", "Official document downloaded and parsed", source["document_url"],
                      "application/pdf", str(len(manifest["courses"])), ",".join(course["code"] for course in manifest["courses"]),
                      "Download copy stored locally; source page and approval vintage recorded in course attributes.", document_raw_id))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Back up the database and apply this reviewed curriculum")
    parser.add_argument("--database", type=Path, default=DB)
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    validate(manifest)
    if not args.apply:
        print(f"Validated {len(manifest['courses'])} course options across {len(manifest['programme']['semesters'])} semesters.")
        return
    print(json.dumps(apply(args.database), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
