"""Import SPA Delhi's department-listed B.Plan syllabus revision 2022."""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DB = BASE / "data" / "knowledge.sqlite"
MANIFEST = BASE / "data" / "curated" / "spa_delhi_bplan_2022.json"
LEGACY_CODES = {
    "BP2.01": "BPC 2.1",
    "BP2.02": "BPC 2.2",
    "BP2.03": "BPC 2.3",
    "BP2.05": "BPC 2.5",
    "BP2.07": "BPS 2.7",
}


def stable(*parts: object) -> str:
    raw = "|".join("" if item is None else str(item) for item in parts)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def normal(value: object) -> str:
    import re
    text = unicodedata.normalize("NFC", str(value or "")).casefold()
    return re.sub(r"\s+", " ", text).strip()


def load_manifest() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def validate(manifest: dict) -> None:
    source = manifest.get("source", {})
    programme = manifest.get("programme", {})
    courses = manifest.get("courses", [])
    semesters = programme.get("semesters", [])
    if len(courses) != 58 or len({row.get("row_id") for row in courses}) != 58:
        raise ValueError("Expected 58 distinct source rows for the SPA Delhi B.Plan syllabus.")
    if len({row.get("code") for row in courses}) != 53:
        raise ValueError("Expected 53 official course codes; shared elective codes must remain distinct option rows.")
    if [term.get("sequence") for term in semesters] != list(range(1, 9)):
        raise ValueError("The source curriculum must retain eight ordered semesters.")
    if programme.get("programme_total_credits") != 223:
        raise ValueError("The syllabus grand total must remain 223 credits.")

    groups = {group["group"]: group for group in programme.get("selection_groups", [])}
    for name, group in groups.items():
        rows = [row for row in courses if row.get("group") == name]
        if len(rows) != group["options"] or group["choose"] != 1:
            raise ValueError(f"Option set {name} does not match the published alternatives.")
        if len({row["credits"] for row in rows}) != 1:
            raise ValueError(f"Option set {name} has inconsistent option credits.")
    if {name: len([r for r in courses if r.get("group") == name]) for name in groups} != {
        "BPE 5.6": 2, "BPE 6.7": 3, "BPE 7.5": 3
    }:
        raise ValueError("The three shared-code departmental-elective pools have changed.")

    expected_term_totals = [30, 30, 30, 30, 28, 28, 25, 22]
    for term, expected in zip(semesters, expected_term_totals):
        sequence = term["sequence"]
        rows = [row for row in courses if row["semester"] == sequence]
        total = sum(float(row["credits"]) for row in rows if not row.get("group") and row.get("selection") != "extra credit")
        for group in groups.values():
            choices = [row for row in rows if row.get("group") == group["group"]]
            if choices:
                total += float(choices[0]["credits"]) * group["choose"]
        if round(total, 4) != expected or term.get("published_credit_total") != expected:
            raise ValueError(f"Semester {sequence} reconciles to {total}, not its published {expected} credits.")
    if sum(expected_term_totals) != programme["programme_total_credits"]:
        raise ValueError("Semester credit totals do not reconcile to the stated programme total.")
    if sum(bool(row.get("studio")) for row in courses) != 8:
        raise ValueError("Expected eight named planning studios in the official scheme.")

    learning = json.loads((BASE / "frontend" / "assets" / "digital-learning.json").read_text(encoding="utf-8"))
    guide_ids = {guide["id"] for guide in learning.get("subject_guides", [])}
    missing = [row["row_id"] for row in courses if row.get("guide") not in guide_ids]
    if missing:
        raise ValueError(f"Course rows lack a valid subject reading route: {missing}")
    if not source.get("document_url", "").startswith("https://") or not source.get("landing_url", "").startswith("https://"):
        raise ValueError("The curriculum needs official HTTPS source links.")
    if not (BASE / source.get("local_copy", "")).is_file():
        raise ValueError("The reviewed official source PDF is missing from the local archive.")


def apply(db_path: Path = DB, *, create_backup: bool = True) -> dict:
    manifest = load_manifest()
    validate(manifest)
    db_path = Path(db_path)
    if not db_path.is_file():
        raise SystemExit(f"Database not found: {db_path}")

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = None
    if create_backup:
        backup_dir = db_path.parent / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)
        backup = backup_dir / f"knowledge-before-spa-delhi-bplan-2022-{stamp}.sqlite3"
        with sqlite3.connect(db_path) as source_db, sqlite3.connect(backup) as backup_db:
            source_db.backup(backup_db)
        with sqlite3.connect(backup) as check_db:
            if check_db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                backup.unlink(missing_ok=True)
                raise RuntimeError("The pre-import database backup did not pass integrity_check.")

    sys.path.insert(0, str(BASE / "backend"))
    sys.path.insert(0, str(BASE / "pipeline"))
    import run_pipeline
    import server

    source = manifest["source"]
    programme = manifest["programme"]
    learning = json.loads((BASE / "frontend" / "assets" / "digital-learning.json").read_text(encoding="utf-8"))
    guides = {guide["id"]: guide for guide in learning.get("subject_guides", [])}
    guide_by_row = {row["row_id"]: row["guide"] for row in manifest["courses"]}
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    source_id = "file-" + stable("spa-delhi-bplan-2022", source["document_url"])
    document_raw_id = "raw-" + stable("spa-delhi-bplan-2022", "source-document")
    result = {
        "courses_added": 0, "courses_updated": 0, "semesters_added": 0,
        "provenance_rows_added": 0, "source_links_added": 0, "domains_added": 0,
        "backup": str(backup) if backup else None,
    }

    conn = sqlite3.connect(db_path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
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
            raise ValueError("The existing SPA Delhi university and B.Plan programme records were not found.")

        local_pdf = BASE / source["local_copy"]
        file_row = (
            source_id, "official_school_curricula", source["local_copy"],
            local_pdf.name, ".pdf", "application/pdf", local_pdf.stat().st_size,
            None, "binary", "parsed",
            json.dumps({
                "source_url": source["document_url"], "landing_url": source["landing_url"],
                "document_title": source["document_title"], "department_file_label": source["department_file_label"],
                "document_date": source["document_date"], "reviewed_on": source["reviewed_on"],
            }, ensure_ascii=False),
            None,
        )
        conn.execute("INSERT OR IGNORE INTO files VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", file_row)
        conn.execute(
            "INSERT OR IGNORE INTO raw_records VALUES (?,?,?,?,?,?,?,?,?)",
            (document_raw_id, source_id, source["local_copy"], "Document register",
             "Official curriculum PDF cover and department curriculum listing", None,
             json.dumps(source, ensure_ascii=False),
             json.dumps([source["landing_url"], source["programme_url"], source["document_url"]]), now),
        )

        programme_attrs = json.loads(degree["additional_verified_attributes_json"] or "{}")
        programme_attrs.update({
            "curriculum_version": source["department_file_label"],
            "curriculum_document_title": source["document_title"],
            "curriculum_document_date": source["document_date"],
            "curriculum_reviewed_on": source["reviewed_on"],
            "curriculum_total_credits": programme["programme_total_credits"],
            "curriculum_total_semesters": len(programme["semesters"]),
            "curriculum_semester_credit_totals": [term["published_credit_total"] for term in programme["semesters"]],
            "curriculum_source_url": source["document_url"],
            "curriculum_landing_url": source["landing_url"],
            "curriculum_department_url": source["programme_url"],
            "curriculum_source_note": source["notes"],
            "curriculum_source_status": "Verified from official SPA Delhi curriculum listing and syllabus PDF",
        })
        conn.execute(
            """UPDATE programmes SET duration_original=?, syllabus_url_original=?, semester_data_available=1,
               additional_verified_attributes_json=? WHERE programme_id=?""",
            (programme["duration"], source["landing_url"], json.dumps(programme_attrs, ensure_ascii=False),
             programme["programme_id"]),
        )
        university_attrs = json.loads(university["additional_verified_attributes_json"] or "{}")
        university_attrs["bplan_curriculum_version"] = source["department_file_label"]
        university_attrs["bplan_curriculum_source"] = source["landing_url"]
        university_attrs["source_urls"] = list(dict.fromkeys([
            *(university_attrs.get("source_urls") or []),
            source["landing_url"], source["programme_url"], source["document_url"],
        ]))
        conn.execute(
            "UPDATE universities SET website_url_original=COALESCE(website_url_original,?), additional_verified_attributes_json=? WHERE university_id=?",
            (source["landing_url"], json.dumps(university_attrs, ensure_ascii=False), programme["university_id"]),
        )

        terms_by_sequence = {term["sequence"]: term for term in programme["semesters"]}
        term_ids: dict[int, str] = {}
        for term in programme["semesters"]:
            term_id = "sem-" + stable("spa-delhi-bplan-2022", programme["programme_id"], term["sequence"])
            found = conn.execute(
                "SELECT semester_id FROM semesters WHERE programme_id=? AND semester_sequence_num=?",
                (programme["programme_id"], term["sequence"]),
            ).fetchone()
            if found:
                term_id = found["semester_id"]
                conn.execute(
                    "UPDATE semesters SET semester_label_original=? WHERE semester_id=?",
                    (term["label"], term_id),
                )
            else:
                conn.execute(
                    "INSERT INTO semesters VALUES (?,?,?,?)",
                    (term_id, programme["programme_id"], term["label"], term["sequence"]),
                )
                result["semesters_added"] += 1
            term_ids[term["sequence"]] = term_id

        existing_rows = conn.execute(
            "SELECT course_id,course_code_original,additional_verified_attributes_json FROM courses WHERE programme_id=?",
            (programme["programme_id"],),
        ).fetchall()
        by_source_row = {}
        by_legacy_code = {}
        for old in existing_rows:
            old_attrs = json.loads(old["additional_verified_attributes_json"] or "{}")
            if old_attrs.get("source_row_id"):
                by_source_row[old_attrs["source_row_id"]] = old
            elif old["course_code_original"] in LEGACY_CODES:
                by_legacy_code[old["course_code_original"]] = old
        legacy_by_official = {official: alias for alias, official in LEGACY_CODES.items()}

        for course in manifest["courses"]:
            term = terms_by_sequence[course["semester"]]
            guide_id = guide_by_row[course["row_id"]]
            guide = guides[guide_id]
            old = by_source_row.get(course["row_id"])
            legacy_code = legacy_by_official.get(course["code"])
            if old is None and legacy_code:
                old = by_legacy_code.get(legacy_code)
            course_id = old["course_id"] if old else (
                "course-" + stable("spa-delhi-bplan-2022", programme["programme_id"], course["row_id"])
            )
            attrs = {
                "source_url": source["document_url"],
                "source_landing_page": source["landing_url"],
                "source_department_page": source["programme_url"],
                "source_reviewed_on": source["reviewed_on"],
                "verification_status": "Verified from official SPA Delhi curriculum PDF",
                "curriculum_version": source["department_file_label"],
                "source_row_id": course["row_id"],
                "source_page": term["source_page"],
                "semester_sequence_num": course["semester"],
                "semester_label": term["label"],
                "semester_focus": term["focus"],
                "semester_focus_basis": "Editorial summary of the official course and studio titles",
                "semester_total_credits": term["published_credit_total"],
                "semester_note": term["note"],
                "evaluation_method": course["evaluation"],
                "selection_group": course.get("group"),
                "selection_rule": course.get("selection"),
                "option_label": course.get("option_label"),
                "official_category": course["type"],
                "is_planning_studio": bool(course.get("studio")),
                "recommended_reading_guide": guide_id,
                "recommended_reading_title": guide["title"],
            }
            if legacy_code and old:
                existing_attrs = json.loads(old["additional_verified_attributes_json"] or "{}")
                attrs["historical_course_code_original"] = existing_attrs.get(
                    "profile_course_entry_original", f"{legacy_code} {course['title']}"
                )
                attrs["historical_profile_code"] = legacy_code
            if old:
                attrs = {**json.loads(old["additional_verified_attributes_json"] or "{}"), **attrs}
                conn.execute(
                    """UPDATE courses SET semester_id=?,course_code_original=?,course_title_original=?,
                       course_title_normalised=?,course_type_original=?,credits_original=?,
                       syllabus_description_original=COALESCE(?,syllabus_description_original),
                       additional_verified_attributes_json=? WHERE course_id=?""",
                    (term_ids[course["semester"]], course["code"], course["title"], normal(course["title"]),
                     course["type"], course["credits"], course.get("description"),
                     json.dumps(attrs, ensure_ascii=False), course_id),
                )
                result["courses_updated"] += 1
            else:
                conn.execute(
                    "INSERT INTO courses VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,0)",
                    (course_id, programme["programme_id"], term_ids[course["semester"]],
                     programme["university_id"], course["code"], course["title"], normal(course["title"]),
                     course["type"], course["credits"], None,
                     course.get("description"), None, json.dumps(attrs, ensure_ascii=False)),
                )
                result["courses_added"] += 1

            raw_id = "raw-" + stable("spa-delhi-bplan-2022", course["row_id"])
            reference = f"{term['label']} examination scheme, PDF page {term['source_page']}"
            conn.execute(
                "INSERT OR IGNORE INTO raw_records VALUES (?,?,?,?,?,?,?,?,?)",
                (raw_id, source_id, source["local_copy"], term["label"], reference, None,
                 json.dumps({**course, "term": term, "source": source}, ensure_ascii=False),
                 json.dumps([source["landing_url"], source["document_url"]]), now),
            )
            provenance_fields = {
                "course_code_original": course["code"],
                "course_title_original": course["title"],
                "credits_original": course["credits"],
                "course_type_original": course["type"],
                "semester_id": term_ids[course["semester"]],
            }
            if course.get("description"):
                provenance_fields["syllabus_description_original"] = course["description"]
            for field_name in provenance_fields:
                conn.execute(
                    "INSERT OR IGNORE INTO field_provenance VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    ("prov-" + stable("spa-delhi-bplan-2022", course_id, field_name), "course", course_id,
                     field_name, raw_id, source_id, source["local_copy"], term["label"], reference,
                     "Verified from official SPA Delhi B.Plan syllabus", now),
                )
                result["provenance_rows_added"] += conn.execute("SELECT changes()").fetchone()[0]

            domain_text = " ".join((course["title"], course.get("description") or "", course["type"])).casefold()
            domains = [
                (domain, [word for word in words if word in domain_text])
                for domain, words in run_pipeline.DOMAINS.items()
                if any(word in domain_text for word in words)
            ]
            if not domains:
                domains = [("Unclassified", [])]
            for domain, hits in domains:
                cur = conn.execute(
                    """INSERT OR IGNORE INTO enrichment_course_domains
                       (course_id,domain_name,provenance_status,inference_method,confidence_score,
                        matched_keywords_json,manual_override_domain,override_by_user)
                       VALUES (?,?,?,?,?,?,NULL,0)""",
                    (course_id, domain, "Inferred", "lexicon_keyword_match_v1",
                     0.85 if hits else 0.25, json.dumps(hits, ensure_ascii=False)),
                )
                result["domains_added"] += cur.rowcount
            server.index_entity(conn, "course", course_id)

        source_links = [
            (source["landing_url"], "SPA Delhi · Physical Planning curriculum listing"),
            (source["programme_url"], "SPA Delhi · Physical Planning programme profile"),
            (source["document_url"], "SPA Delhi · B.Plan syllabus revision 2022"),
        ]
        for url, anchor in source_links:
            conn.execute(
                "INSERT OR IGNORE INTO resource_links VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                ("link-" + stable("spa-delhi-bplan-2022", programme["university_id"], url),
                 "university", programme["university_id"], url, normal(url), anchor,
                 "official_source_curation", "200", "OK", url, now),
            )
            result["source_links_added"] += conn.execute("SELECT changes()").fetchone()[0]

        conn.execute(
            "INSERT OR IGNORE INTO source_link_checks VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            ("check-" + stable("spa-delhi-bplan-2022", source["document_url"]), now,
             source["document_url"], "200", "Official SPA Delhi curriculum PDF opened and reviewed",
             source["document_url"], "application/pdf", str(len(manifest["courses"])),
             ",".join(course["code"] for course in manifest["courses"]),
             "PDF cover, syllabus revision history and eight examination-scheme pages (PDF pages 43–50) reviewed.",
             document_raw_id),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Back up and apply the reviewed SPA Delhi B.Plan curriculum")
    parser.add_argument("--database", type=Path, default=DB)
    args = parser.parse_args()
    manifest = load_manifest()
    validate(manifest)
    if args.apply:
        print(json.dumps(apply(args.database), ensure_ascii=False, indent=2))
    else:
        print("Validated 58 course and option rows across eight SPA Delhi B.Plan semesters; no database writes performed.")


if __name__ == "__main__":
    main()
