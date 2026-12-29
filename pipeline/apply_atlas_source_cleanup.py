"""Safely migrate Atlas source links away from raw OpenStreetMap pages."""
from __future__ import annotations

import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DB = BASE / "data" / "knowledge.sqlite"


def main() -> None:
    if not DB.is_file():
        raise SystemExit(f"Database not found: {DB}")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = DB.parent / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup = backup_dir / f"knowledge-before-atlas-source-cleanup-{stamp}.sqlite3"
    with sqlite3.connect(DB, timeout=30) as source, sqlite3.connect(backup) as target:
        source.backup(target)
    with sqlite3.connect(backup) as check:
        if check.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            backup.unlink(missing_ok=True)
            raise RuntimeError("The pre-cleanup database backup failed its integrity check.")

    sys.path.insert(0, str(BASE / "backend"))
    from atlas import ensure_atlas
    conn = sqlite3.connect(DB, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=30000")
    try:
        ensure_atlas(conn, BASE)
        remaining = {}
        for table, field in (
            ("atlas_projects", "location_source_url"),
            ("atlas_projects", "source_url"),
            ("atlas_places", "source_url"),
            ("atlas_relations", "source_url"),
            ("atlas_update_events", "source_url"),
            ("atlas_field_history", "source_url"),
            ("atlas_review_queue", "source_url"),
        ):
            remaining[f"{table}.{field}"] = conn.execute(
                f"SELECT count(*) FROM {table} WHERE lower(COALESCE({field},'')) LIKE '%openstreetmap.org%' OR lower(COALESCE({field},'')) LIKE '%osm.org%'"
            ).fetchone()[0]
        if any(remaining.values()):
            raise RuntimeError(f"Raw OSM source links remain in Atlas source fields: {remaining}")
        totals = {
            "projects": conn.execute("SELECT count(*) FROM atlas_projects").fetchone()[0],
            "project_geometries": conn.execute("SELECT count(*) FROM atlas_project_geometries").fetchone()[0],
            "curriculum_migrations": [row[0] for row in conn.execute("SELECT version FROM atlas_schema_migrations WHERE version IN (23,24) ORDER BY version")],
        }
    finally:
        conn.close()
    print(json.dumps({"backup":str(backup),"totals":totals,"remaining_osm_source_links":remaining},ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
