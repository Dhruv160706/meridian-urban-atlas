"""Apply SPA Bhopal's department-published MURP 2026-onward curriculum."""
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
MANIFEST = BASE / "data" / "curated" / "spab_bhopal_murp_2026.json"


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
    if len(courses) != 37 or len(set(codes)) != len(codes):
        raise ValueError("The reviewed MURP curriculum must contain 37 uniquely coded course and elective-option rows.")
    if [term.get("sequence") for term in terms] != [1, 2, 3, 4]:
        raise ValueError("The MURP scheme must retain four ordered semesters.")
    if any(course.get("semester") not in range(1, 5) for course in courses):
        raise ValueError("A course refers to a semester outside this four-semester programme.")
    if sum(bool(course.get("studio")) for course in courses) != 3:
        raise ValueError("The three named MURP planning labs must remain distinct.")
    guide_ids = {guide["id"] for guide in json.loads(
        (BASE / "frontend" / "assets" / "digital-learning.json").read_text(encoding="utf-8")
    ).get("subject_guides", [])}
    if any(course.get("guide") not in guide_ids for course in courses):
        raise ValueError("Every MURP course must point to an existing subject reading route.")
    learning = json.loads((BASE / "frontend" / "assets" / "digital-learning.json").read_text(encoding="utf-8"))
    code_to_guide = {code: guide["id"] for guide in learning["subject_guides"] for code in guide.get("course_codes", [])}
    if any(code_to_guide.get(course["code"]) != course["guide"] for course in courses):
        raise ValueError("MURP subject-route metadata and the learning catalogue do not match.")
    by_term: dict[int, list[dict]] = {sequence: [] for sequence in range(1, 5)}
    for course in courses:
        by_term[course["semester"]].append(course)
    expected_groups = {2: {"MPUR2205": 3}, 3: {"MPUR2306": 3, "MPUR2307": 2}, 4: {"MPUR2404": 3, "MPUR2405": 4}}
    for sequence, rows in by_term.items():
        groups: dict[str, list[dict]] = {}
        total = 0
        for row in rows:
            if row.get("group"):
                groups.setdefault(row["group"], []).append(row)
            else:
                total += int(row["credits"])
        for group, options in groups.items():
            credits = {int(option["credits"]) for option in options}
            if len(credits) != 1 or not all(option.get("selection") for option in options):
                raise ValueError(f"Elective group {group} has inconsistent credits or no choice rule.")
            total += next(iter(credits))
        if total != programme["semester_total_credits"]:
            raise ValueError(f"Semester {sequence} does not add to its published 20-credit total when one option is selected.")
        if expected_groups.get(sequence, {}) != {key: len(value) for key, value in groups.items()}:
            raise ValueError(f"Semester {sequence} elective groups do not match the official choice table.")
    if programme["semester_total_credits"] * len(terms) != programme["programme_total_credits"]:
        raise ValueError("Semester and programme credit totals disagree.")
    source = manifest["source"]
    if not (BASE / source["local_copy"]).is_file():
        raise ValueError("The downloaded official MURP curriculum PDF is missing.")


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
        backup = backup_dir / f"knowledge-before-spab-murp-2026-{stamp}.sqlite3"
        with sqlite3.connect(db_path) as origin, sqlite3.connect(backup) as target:
            origin.backup(target)

    sys.path.insert(0, str(BASE / "backend"))
    sys.path.insert(0, str(BASE / "pipeline"))
    import server
    import run_pipeline

    learning = json.loads((BASE / "frontend" / "assets" / "digital-learning.json").read_text(encoding="utf-8"))
    guide_by_code = {code: guide["id"] for guide in learning["subject_guides"] for code in guide.get("course_codes", [])}
    guide_by_id = {guide["id"]: guide for guide in learning["subject_guides"]}
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    source_id = "file-" + stable("spab-murp-2026", source["document_url"])
    result = {"courses_added": 0, "courses_updated": 0, "semesters_added": 0,
              "provenance_rows_added": 0, "source_links_added": 0, "domains_added": 0,
              "overlap_candidates_added": 0, "backup": str(backup) if backup else None}
    conn = sqlite3.connect(db_path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=30000")
    try:
        conn.execute("BEGIN IMMEDIATE")
        university = conn.execute("SELECT * FROM universities WHERE university_id=?", (programme["university_id"],)).fetchone()
        degree = conn.execute(
            "SELECT * FROM programmes WHERE programme_id=? AND university_id=?",
            (programme["programme_id"], programme["university_id"]),
        ).fetchone()
        if not university or not degree:
            raise ValueError("The existing SPA Bhopal institution and planning programme records were not found.")
        already_linked = conn.execute(
            "SELECT COUNT(*) FROM courses WHERE programme_id=?", (programme["programme_id"],)
        ).fetchone()[0]
        if already_linked and not json.loads(degree["additional_verified_attributes_json"] or "{}").get("curriculum_version", "").startswith("MURP 2026"):
            raise ValueError("The target planning programme already contains unrelated courses; refusing to merge curricula.")

        local_pdf = BASE / source["local_copy"]
        file_row = (
            source_id, "official_school_curricula", source["local_copy"], local_pdf.name,
            ".pdf", "application/pdf", local_pdf.stat().st_size, None, "binary", "parsed",
            json.dumps({"source_url": source["document_url"], "landing_url": source["landing_url"],
                        "document_title": source["document_title"], "department_file_label": source["department_file_label"],
                        "approved_by": source["approved_by"], "document_date": source["document_date"]}, ensure_ascii=False), None,
        )
        conn.execute("INSERT OR IGNORE INTO files VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", file_row)
        document_raw_id = "raw-" + stable("spab-murp-2026", "source-document")
        conn.execute(
            "INSERT OR IGNORE INTO raw_records VALUES (?,?,?,?,?,?,?,?,?)",
            (document_raw_id, source_id, source["local_copy"], "Document register", "PDF cover and official department listing",
             None, json.dumps(source, ensure_ascii=False),
             json.dumps([source["landing_url"], source["document_url"], source["brochure_url"]]), now),
        )

        programme_attrs = json.loads(degree["additional_verified_attributes_json"] or "{}")
        programme_attrs.update({
            "department": source["department"], "curriculum_version": source["department_file_label"],
            "curriculum_document_title": source["document_title"], "curriculum_approved_by": source["approved_by"],
            "curriculum_document_date": source["document_date"], "curriculum_reviewed_on": source["reviewed_on"],
            "curriculum_total_semesters": 4, "curriculum_credits_per_semester": 20,
            "curriculum_total_credits": programme["programme_total_credits"],
            "curriculum_source_url": source["document_url"], "curriculum_landing_url": source["landing_url"],
            "curriculum_source_note": source["notes"], "curriculum_major_specialisations": programme["major_specialisations"],
            "curriculum_major_rule": programme["major_rule"], "curriculum_exit_options": programme["exit_options"],
            "curriculum_credit_conflict_note": programme["credit_conflict_note"],
            "source_status_original": "Verified from official department curriculum",
        })
        conn.execute(
            """UPDATE programmes SET programme_name_original=?,programme_name_normalised=?,degree_level_original=?,
               specialisation_original=?,duration_original=?,programme_url_original=?,syllabus_url_original=?,
               semester_data_available=1,additional_verified_attributes_json=? WHERE programme_id=?""",
            (programme["title"], normal(programme["title"]), programme["degree_level"], programme["specialisation"],
             programme["duration"], source["programme_url"], source["landing_url"],
             json.dumps(programme_attrs, ensure_ascii=False), programme["programme_id"]),
        )
        university_attrs = json.loads(university["additional_verified_attributes_json"] or "{}")
        university_attrs.update({
            "murp_curriculum_version": source["department_file_label"],
            "murp_curriculum_approved_by": source["approved_by"],
            "murp_curriculum_source": source["landing_url"],
            "source_urls": list(dict.fromkeys([*(university_attrs.get("source_urls") or []), source["landing_url"],
                                                 source["document_url"], source["brochure_url"], source["programme_url"]])),
            "version_notes": "The official department listing provides separate current B.Plan and MURP 2026-batch-onward syllabi. B.Plan and M.Plan course rows remain separate programme records. The older 2018 B.Plan curriculum is not mixed into the current B.Plan rows.",
        })
        conn.execute("UPDATE universities SET additional_verified_attributes_json=? WHERE university_id=?",
                     (json.dumps(university_attrs, ensure_ascii=False), programme["university_id"]))

        term_ids: dict[int, str] = {}
        term_by_sequence = {term["sequence"]: term for term in programme["semesters"]}
        for term in programme["semesters"]:
            term_id = "sem-" + stable("spab-murp-2026", programme["programme_id"], term["sequence"])
            existing = conn.execute("SELECT semester_id FROM semesters WHERE programme_id=? AND semester_sequence_num=?",
                                    (programme["programme_id"], term["sequence"])).fetchone()
            if existing:
                term_id = existing["semester_id"]
                conn.execute("UPDATE semesters SET semester_label_original=? WHERE semester_id=?", (term["label"], term_id))
            else:
                conn.execute("INSERT INTO semesters VALUES (?,?,?,?)",
                             (term_id, programme["programme_id"], term["label"], term["sequence"]))
                result["semesters_added"] += 1
            term_ids[term["sequence"]] = term_id

        for course in manifest["courses"]:
            term = term_by_sequence[course["semester"]]
            course_id = "course-" + stable("spab-murp-2026", programme["programme_id"], course["code"])
            guide_id = guide_by_code[course["code"]]
            attrs = {
                "source_url": source["document_url"], "source_landing_page": source["landing_url"],
                "source_reviewed_on": source["reviewed_on"],
                "source_status_original": "Verified from official department curriculum",
                "verification_status": "Verified from official department curriculum",
                "curriculum_version": source["department_file_label"], "curriculum_approved_by": source["approved_by"],
                "source_page": course["source_page"], "detail_page": course.get("detail_page"),
                "course_block": course.get("block"), "learning_domain": course["learning_domain"],
                "evaluation_method": course["evaluation"], "semester_label": term["label"],
                "semester_sequence_num": course["semester"], "semester_focus": term["focus"],
                "semester_total_credits": programme["semester_total_credits"], "semester_note": term["note"],
                "selection_group": course.get("group"), "selection_rule": course.get("selection"),
                "official_category": course["type"], "is_planning_studio": bool(course.get("studio")),
                "recommended_reading_guide": guide_id, "recommended_reading_title": guide_by_id[guide_id]["title"],
            }
            title = course["title"]
            course_type = course["type"]
            desc = course.get("description")
            row = conn.execute("SELECT course_id,additional_verified_attributes_json FROM courses WHERE programme_id=? AND course_code_original=?",
                               (programme["programme_id"], course["code"])).fetchone()
            if row:
                course_id = row["course_id"]
                attrs = {**json.loads(row["additional_verified_attributes_json"] or "{}"), **attrs}
                conn.execute(
                    """UPDATE courses SET semester_id=?,course_title_original=?,course_title_normalised=?,course_type_original=?,
                       credits_original=?,syllabus_description_original=COALESCE(?,syllabus_description_original),
                       additional_verified_attributes_json=? WHERE course_id=?""",
                    (term_ids[course["semester"]], title, normal(title), course_type, course["credits"], desc,
                     json.dumps(attrs, ensure_ascii=False), course_id),
                )
                result["courses_updated"] += 1
            else:
                conn.execute(
                    "INSERT INTO courses VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,0)",
                    (course_id, programme["programme_id"], term_ids[course["semester"]], programme["university_id"],
                     course["code"], title, normal(title), course_type, course["credits"], None, desc, None,
                     json.dumps(attrs, ensure_ascii=False)),
                )
                result["courses_added"] += 1
            raw_id = "raw-" + stable("spab-murp-2026", course["code"])
            row_ref = f"Semester scheme PDF page {course['source_page']}"
            if course.get("detail_page"):
                row_ref += f"; course detail PDF page {course['detail_page']}"
            conn.execute("INSERT OR IGNORE INTO raw_records VALUES (?,?,?,?,?,?,?,?,?)",
                         (raw_id, source_id, source["local_copy"], term["label"], row_ref, None,
                          json.dumps({**course, "semester": term, "source": source}, ensure_ascii=False),
                          json.dumps([source["document_url"], source["landing_url"]]), now))
            field_values = {"course_code_original": course["code"], "course_title_original": title,
                            "credits_original": course["credits"], "course_type_original": course_type,
                            "semester_id": term_ids[course["semester"]]}
            for field_name in field_values:
                conn.execute("INSERT OR IGNORE INTO field_provenance VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                             ("prov-" + stable("spab-murp-2026", course_id, field_name), "course", course_id,
                              field_name, raw_id, source_id, source["local_copy"], term["label"], row_ref,
                              "Verified from official SPA Bhopal curriculum", now))
                result["provenance_rows_added"] += conn.execute("SELECT changes()").fetchone()[0]
            domain_text = " ".join((title, desc or "", course_type)).casefold()
            domains = []
            for domain, keywords in run_pipeline.DOMAINS.items():
                hits = [keyword for keyword in keywords if keyword in domain_text]
                if hits:
                    domains.append((domain, hits))
            if not domains:
                domains = [("Unclassified", [])]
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

        source_links = (
            (source["landing_url"], "URP Department · current curriculum listing"),
            (source["document_url"], "MURP 2026 batch onwards · approved scheme and syllabus PDF"),
            (source["programme_url"], "SPA Bhopal · URP programme overview"),
            (source["brochure_url"], "SPA Bhopal · JAAP PG 2026 programme information brochure"),
        )
        for url, anchor in source_links:
            conn.execute("INSERT OR IGNORE INTO resource_links VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                         ("link-" + stable("spab-murp-2026", programme["university_id"], url), "university",
                          programme["university_id"], url, normal(url), anchor, "official_source_curation", "200", "OK", url, now))
            result["source_links_added"] += conn.execute("SELECT changes()").fetchone()[0]

        new_rows = conn.execute("SELECT course_id,university_id,course_title_normalised FROM courses WHERE programme_id=?",
                                 (programme["programme_id"],)).fetchall()
        others = conn.execute("SELECT course_id,university_id,course_title_normalised FROM courses WHERE university_id<>? AND is_soft_deleted=0",
                              (programme["university_id"],)).fetchall()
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
                conn.execute("INSERT OR IGNORE INTO enrichment_course_overlaps VALUES (?,?,?,?,?,'UNREVIEWED')",
                             (course_a, course_b, "EXACT_MATCH" if a == b else "FUZZY_MATCH", round(similarity, 4), common[0] if common else None))
                result["overlap_candidates_added"] += conn.execute("SELECT changes()").fetchone()[0]
        conn.execute("INSERT OR IGNORE INTO source_link_checks VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                     ("check-" + stable("spab-murp-2026", source["document_url"]), now, source["document_url"],
                      "200", "Official curriculum downloaded and reviewed", source["document_url"], "application/pdf",
                      str(len(manifest["courses"])), ",".join(course["code"] for course in manifest["courses"]),
                      "PDF pages 1, 4, 14, 24 and 36 visually checked; semester tables and approval metadata transcribed.", document_raw_id))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Back up the database and apply the reviewed MURP curriculum")
    parser.add_argument("--database", type=Path, default=DB)
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    validate(manifest)
    if not args.apply:
        print(f"Validated {len(manifest['courses'])} MURP course/options across {len(manifest['programme']['semesters'])} semesters.")
        return
    print(json.dumps(apply(args.database), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
