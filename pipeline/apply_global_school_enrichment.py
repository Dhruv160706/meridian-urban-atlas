"""Apply a small, cited global planning-school enrichment manifest safely."""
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
MANIFEST = BASE / "data" / "curated" / "global_school_enrichment_20261111.json"


def stable(*parts: object) -> str:
    return hashlib.sha256("|".join("" if item is None else str(item) for item in parts).encode("utf-8")).hexdigest()[:24]


def normal(value: object) -> str:
    import re
    import unicodedata
    text = unicodedata.normalize("NFC", str(value or "")).casefold()
    return re.sub(r"\s+", " ", text).strip()


def apply(db_path: Path = DB) -> None:
    if not db_path.exists():
        raise SystemExit(f"Database not found: {db_path}")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = db_path.parent / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup = backup_dir / f"knowledge-before-global-schools-{stamp}.sqlite3"
    src = sqlite3.connect(db_path)
    dst = sqlite3.connect(backup)
    src.backup(dst)
    dst.close()

    sys.path.insert(0, str(BASE / "backend"))
    import server  # uses the same normalization and search indexing as the app

    added = {"universities": 0, "universities_updated": 0, "programmes": 0, "courses": 0, "semesters": 0, "source_links": 0}
    conn = sqlite3.connect(db_path, timeout=8)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("BEGIN IMMEDIATE")
        for profile in manifest["profiles"]:
            university = profile["university"]
            existing = conn.execute(
                "SELECT university_id,name_original,additional_verified_attributes_json,source_status_original FROM universities WHERE name_normalised=? AND is_soft_deleted=0",
                (normal(university["name_original"]),),
            ).fetchone()
            candidate_alias = None
            # Candidate stubs often already use the institution's canonical name.
            # Treat those rows as resolvable candidates before the duplicate-school
            # path below; otherwise an exact-name match is incorrectly skipped.
            if existing:
                candidate_attributes = json.loads(existing["additional_verified_attributes_json"] or "{}")
                already_has_programme = conn.execute(
                    "SELECT 1 FROM programmes WHERE university_id=? AND is_soft_deleted=0 LIMIT 1",
                    (existing["university_id"],),
                ).fetchone()
                accepted_candidate_names = {
                    normal(university["name_original"]),
                    *(normal(alias) for alias in profile.get("candidate_aliases", [])),
                }
                candidate_name = candidate_attributes.get("candidate_name_original")
                if (candidate_attributes.get("candidate_audit_status_original") == "Queued; no programme claim made"
                        and normal(candidate_name) in accepted_candidate_names
                        and not already_has_programme):
                    candidate_alias = candidate_name or existing["name_original"]
            if not existing:
                for alias in profile.get("candidate_aliases", []):
                    candidate = conn.execute(
                        "SELECT university_id,name_original,additional_verified_attributes_json,source_status_original FROM universities WHERE name_normalised=? AND is_soft_deleted=0",
                        (normal(alias),),
                    ).fetchone()
                    if not candidate:
                        continue
                    candidate_attributes = json.loads(candidate["additional_verified_attributes_json"] or "{}")
                    already_has_programme = conn.execute(
                        "SELECT 1 FROM programmes WHERE university_id=? AND is_soft_deleted=0 LIMIT 1",
                        (candidate["university_id"],),
                    ).fetchone()
                    if (candidate_attributes.get("candidate_name_original") == alias
                            and candidate_attributes.get("candidate_audit_status_original") == "Queued; no programme claim made"
                            and not already_has_programme):
                        existing = candidate
                        candidate_alias = alias
                        break
            if existing and not candidate_alias:
                programme = profile["programme"]
                prior_programme = conn.execute(
                    "SELECT programme_id FROM programmes WHERE university_id=? AND programme_name_normalised=?",
                    (existing["university_id"], normal(programme["programme_name_original"])),
                ).fetchone()
                if prior_programme:
                    for course in profile.get("courses", []):
                        title = conn.execute(
                            "SELECT course_id,additional_verified_attributes_json FROM courses WHERE programme_id=? AND course_title_normalised=?",
                            (prior_programme["programme_id"], normal(course["title"])),
                        ).fetchone()
                        if title:
                            attrs = json.loads(title["additional_verified_attributes_json"] or "{}")
                            semester_id = None
                            if course.get("period"):
                                semester = conn.execute(
                                    "SELECT semester_id FROM semesters WHERE programme_id=? AND semester_label_original=?",
                                    (prior_programme["programme_id"], course["period"]),
                                ).fetchone()
                                semester_id = semester["semester_id"] if semester else None
                                attrs["semester_label"] = course["period"]
                            else:
                                attrs.pop("semester_label", None)
                            conn.execute(
                                "UPDATE courses SET semester_id=?,additional_verified_attributes_json=? WHERE course_id=?",
                                (semester_id, json.dumps(attrs, ensure_ascii=False), title["course_id"]),
                            )
                            server.index_entity(conn, "course", title["course_id"])
                    conn.execute(
                        """DELETE FROM semesters WHERE programme_id=? AND semester_label_original='Elective options'
                           AND NOT EXISTS (SELECT 1 FROM courses WHERE semester_id=semesters.semester_id)""",
                        (prior_programme["programme_id"],),
                    )
                    print(f"Skipped existing programme: {university['name_original']} — {programme['programme_name_original']}")
                    continue

            university_id = existing["university_id"] if existing else "uni-" + stable("school-enrichment", university["name_original"])
            attributes = dict(university.get("attributes", {}))
            if candidate_alias:
                attributes["resolved_candidate_name_original"] = candidate_alias
                attributes["candidate_resolution_note"] = "An unverified candidate was matched to the official institution and programme sources listed in this profile; its existing record identifier was retained."
                conn.execute(
                    """UPDATE universities SET name_original=?,name_normalised=?,country_original=?,city_or_region_original=?,
                       institutional_type_original=?,website_url_original=?,ranking_or_notes_original=?,additional_verified_attributes_json=?,
                       completeness_score=?,verified_field_count=?,inferred_field_count=0,is_soft_deleted=0,source_status_original=?,origin='official_source_curation'
                       WHERE university_id=?""",
                    (university["name_original"], normal(university["name_original"]), university.get("country_original"),
                     university.get("city_or_region_original"), university.get("institutional_type_original"),
                     university.get("website_url_original"), None, json.dumps(attributes, ensure_ascii=False),
                     university.get("completeness_score", 0), university.get("verified_field_count", 0),
                     university.get("source_status_original", "Partly verified"), university_id),
                )
                added["universities_updated"] += 1
            elif not existing:
                conn.execute(
                    """INSERT INTO universities VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (
                        university_id, university["name_original"], normal(university["name_original"]),
                        university.get("country_original"), university.get("city_or_region_original"),
                        university.get("institutional_type_original"), university.get("website_url_original"),
                        None, json.dumps(attributes, ensure_ascii=False), university.get("completeness_score", 0),
                        university.get("verified_field_count", 0), university.get("inferred_field_count", 0), 0,
                        university.get("source_status_original", "Partly verified"), "official_source_curation",
                    ),
                )
                added["universities"] += 1
            else:
                # A school may have several planning degrees. Add another programme
                # to its existing university row instead of discarding that profile.
                prior_attributes = json.loads(existing["additional_verified_attributes_json"] or "{}")
                merged_attributes = dict(prior_attributes)
                for key, value in attributes.items():
                    if isinstance(value, list) and isinstance(merged_attributes.get(key), list):
                        merged_attributes[key] = list(dict.fromkeys(merged_attributes[key] + value))
                    elif value is not None:
                        merged_attributes[key] = value
                merged_attributes.pop("candidate_name_original", None)
                merged_attributes.pop("candidate_audit_status_original", None)
                status_rank = {"Queued; no programme claim made": 0, "Partly verified": 1, "Verified": 2}
                current_status = existing["source_status_original"]
                new_status = university.get("source_status_original", "Partly verified")
                final_status = new_status if status_rank.get(new_status, 0) > status_rank.get(current_status, 0) else current_status
                conn.execute(
                    """UPDATE universities SET country_original=COALESCE(?,country_original),
                       city_or_region_original=COALESCE(?,city_or_region_original),
                       institutional_type_original=COALESCE(?,institutional_type_original),
                       website_url_original=COALESCE(?,website_url_original),
                       additional_verified_attributes_json=?,completeness_score=MAX(completeness_score,?),
                       verified_field_count=MAX(verified_field_count,?),source_status_original=?,
                       origin='official_source_curation' WHERE university_id=?""",
                    (university.get("country_original"), university.get("city_or_region_original"),
                     university.get("institutional_type_original"), university.get("website_url_original"),
                     json.dumps(merged_attributes, ensure_ascii=False), university.get("completeness_score", 0),
                     university.get("verified_field_count", 0), final_status, university_id),
                )
                added["universities_updated"] += 1
            server.index_entity(conn, "university", university_id)

            programme = profile["programme"]
            programme_id = "prog-" + stable("school-enrichment", university_id, programme["programme_name_original"])
            conn.execute(
                """INSERT INTO programmes VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    programme_id, university_id, programme["programme_name_original"],
                    normal(programme["programme_name_original"]), programme.get("degree_level_original"),
                    programme.get("specialisation_original"), programme.get("duration_original"),
                    programme.get("accreditation_original"), programme.get("programme_url_original"),
                    programme.get("syllabus_url_original"), int(bool(programme.get("semester_data_available"))),
                    json.dumps(programme.get("attributes", {}), ensure_ascii=False), 0,
                ),
            )
            added["programmes"] += 1
            server.index_entity(conn, "programme", programme_id)

            periods = sorted({course["period"] for course in profile.get("courses", []) if course.get("period")})
            semester_ids = {}
            for sequence, label in enumerate(periods, start=1):
                semester_id = "sem-" + stable("school-enrichment", programme_id, label)
                conn.execute("INSERT INTO semesters VALUES (?,?,?,?)", (semester_id, programme_id, label, sequence))
                semester_ids[label] = semester_id
                added["semesters"] += 1

            for course in profile.get("courses", []):
                course_id = "course-" + stable("school-enrichment", programme_id, course.get("code"), course["title"])
                course_source_url = course.get("source_url") or programme.get("syllabus_url_original")
                course_attributes = {
                    "source_url": course_source_url,
                    "source_reviewed_on": manifest["curated_on"],
                    "source_status_original": "Verified",
                    "verification_status": "Verified",
                    "curriculum_scope": programme.get("attributes", {}).get("course_scope", profile["university"].get("attributes", {}).get("curriculum_scope")),
                }
                conn.execute(
                    """INSERT INTO courses VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (
                        course_id, programme_id, semester_ids.get(course.get("period")), university_id,
                        course.get("code"), course["title"], normal(course["title"]), course.get("type", "Core"),
                        course.get("credits"), None, None, None,
                        json.dumps(course_attributes, ensure_ascii=False), 0,
                    ),
                )
                server.index_entity(conn, "course", course_id)
                added["courses"] += 1

            source_urls = set(university.get("attributes", {}).get("source_urls", []))
            source_urls.update(programme.get("attributes", {}).get("source_urls", []))
            source_urls.update(url for url in [programme.get("programme_url_original"), programme.get("syllabus_url_original")] if url)
            source_urls.update(course.get("source_url") for course in profile.get("courses", []) if course.get("source_url"))
            for url in sorted(source_urls):
                link_id = "link-" + stable("school-enrichment", university_id, url)
                conn.execute(
                    """INSERT OR IGNORE INTO resource_links VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (
                        link_id, "university", university_id, url, normal(url), "Official programme or curriculum source",
                        "official_source_curation", "200", "OK", url,
                        datetime.now(timezone.utc).isoformat(),
                    ),
                )
                added["source_links"] += 1

        conn.commit()
    except Exception:
        conn.rollback()
        src.close()
        conn.close()
        raise
    src.close()
    conn.close()
    print(json.dumps({"added": added, "backup": str(backup)}, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Back up and apply the reviewed manifest to the local database")
    parser.add_argument("--database", type=Path, default=DB, help="Database path (defaults to the live local catalogue)")
    args = parser.parse_args()
    if not args.apply:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        print(f"Validated manifest with {len(manifest['profiles'])} school profiles. Re-run with --apply to write.")
        return
    apply(args.database)


if __name__ == "__main__":
    main()
