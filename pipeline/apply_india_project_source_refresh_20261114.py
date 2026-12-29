"""Apply useful official project links and city-reference locations to India projects."""
from __future__ import annotations

import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DB = BASE / "data" / "knowledge.sqlite"
MANIFEST = BASE / "data" / "curated" / "india_project_link_and_location_refresh_20261114.json"


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = DB.parent / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup = backup_dir / f"knowledge-before-india-project-source-refresh-{stamp}.sqlite3"
    with sqlite3.connect(DB, timeout=30) as source, sqlite3.connect(backup) as target:
        source.backup(target)
    with sqlite3.connect(backup) as check:
        if check.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            backup.unlink(missing_ok=True)
            raise RuntimeError("The pre-import backup failed its integrity check.")

    sys.path.insert(0, str(BASE / "backend"))
    from atlas import ensure_atlas

    conn = sqlite3.connect(DB, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=30000")
    try:
        ensure_atlas(conn, BASE)
        expected_ids = list(manifest["projects"])
        rows = conn.execute(
            "SELECT project_id,title,place_id,source_url,secondary_urls_json,location_precision,location_source_url "
            "FROM atlas_projects WHERE project_id IN (" + ",".join("?" for _ in expected_ids) + ")",
            expected_ids,
        ).fetchall()
        if len(rows) != len(expected_ids):
            raise RuntimeError(f"Expected {len(expected_ids)} curated project rows; found {len(rows)}.")
        bad = []
        for row in rows:
            if not row["source_url"] or "openstreetmap.org" in row["source_url"].lower() or "osm.org" in row["source_url"].lower():
                bad.append(row["project_id"] + ": invalid project source")
            if "openstreetmap.org" in (row["secondary_urls_json"] or "").lower() or "osm.org" in (row["secondary_urls_json"] or "").lower():
                bad.append(row["project_id"] + ": OSM URL in secondary sources")
            if row["location_source_url"]:
                bad.append(row["project_id"] + ": unexpected location-source link")
        if bad:
            raise RuntimeError("Project-source checks failed: " + "; ".join(bad))
        unmapped = conn.execute(
            "SELECT place_id FROM atlas_projects WHERE project_id='paimana-701745'"
        ).fetchone()[0]
        if unmapped is not None:
            raise RuntimeError("The ambiguously located suburban station project must remain unmapped.")
        checks = {
            "projects_updated": len(rows),
            "city_references": conn.execute(
                "SELECT count(*) FROM atlas_places WHERE place_type IN ('City / municipality','City / metropolitan area') AND country_code='IN'"
            ).fetchone()[0],
            "project_geometry_records": conn.execute("SELECT count(*) FROM atlas_project_geometries").fetchone()[0],
            "favourites_preserved": conn.execute("SELECT count(*) FROM user_favourites").fetchone()[0],
            "migration_25": bool(conn.execute("SELECT 1 FROM atlas_schema_migrations WHERE version=25").fetchone()),
            "osm_urls_in_project_source_fields": conn.execute(
                "SELECT count(*) FROM atlas_projects WHERE lower(COALESCE(source_url,'')||COALESCE(secondary_urls_json,'')||COALESCE(location_source_url,'')) LIKE '%openstreetmap.org%' OR lower(COALESCE(source_url,'')||COALESCE(secondary_urls_json,'')||COALESCE(location_source_url,'')) LIKE '%osm.org%'"
            ).fetchone()[0],
        }
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
        fk_errors = conn.execute("PRAGMA foreign_key_check").fetchall()
        if integrity != "ok" or fk_errors or checks["osm_urls_in_project_source_fields"]:
            raise RuntimeError(f"Database validation failed: integrity={integrity}, foreign_keys={len(fk_errors)}, checks={checks}")
    finally:
        conn.close()
    print(json.dumps({"backup": str(backup), "checks": checks, "integrity": integrity}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
