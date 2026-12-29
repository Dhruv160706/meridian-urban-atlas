"""Check required fields, IDs, and recorded cross-references in structured data."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {"Verified", "Partly verified", "Seed-only", "Unverified"}
CONCEPT_FIELDS = {"id", "name", "departments", "sub_topic", "level", "definition", "explanation", "formula_or_norm", "origin_and_critiques", "prerequisites", "related_concepts", "india_application", "global_example", "tools_data", "studio_use", "institutes_taught", "readings", "misconceptions", "verification_status", "sources", "tags", "last_verified"}
READING_FIELDS = {"id", "authors", "year", "title", "publisher_or_journal", "isbn_or_doi", "departments", "level", "type", "why_read", "open_access_link", "assigned_by", "verification_status", "sources", "last_verified"}


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def main():
    issues = []
    concepts = load("concepts.json")
    readings = load("readings.json")
    institute_data = load("institutes.json")
    for label, records, fields in (("concept", concepts, CONCEPT_FIELDS), ("reading", readings, READING_FIELDS)):
        ids = [r.get("id") for r in records]
        duplicates = [k for k, v in Counter(ids).items() if not k or v > 1]
        if duplicates:
            issues.append(f"{label}: missing or duplicate IDs: {duplicates}")
        for i, rec in enumerate(records, 1):
            missing = sorted(k for k in fields if k not in rec)
            if missing:
                issues.append(f"{label} row {i} ({rec.get('id')}): missing fields {missing}")
            if rec.get("verification_status") not in ALLOWED:
                issues.append(f"{label} {rec.get('id')}: invalid verification status {rec.get('verification_status')!r}")
            if not isinstance(rec.get("sources"), list):
                issues.append(f"{label} {rec.get('id')}: sources must be a list")
    concept_ids = {r.get("id") for r in concepts}
    reading_ids = {r.get("id") for r in readings}
    for c in concepts:
        for field in ("prerequisites", "related_concepts"):
            for ref in c.get(field, []) or []:
                if ref not in concept_ids:
                    issues.append(f"concept {c.get('id')}: {field} points to missing concept {ref}")
        for ref in c.get("readings", []) or []:
            if ref not in reading_ids:
                issues.append(f"concept {c.get('id')}: points to missing reading {ref}")
    for filename in ("concept_master.csv", "course_crosswalk.csv"):
        with (ROOT / "crosswalk" / filename).open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
            if not rows:
                issues.append(f"{filename}: no data rows")
    for key in ("profiles", "candidates"):
        if not isinstance(institute_data.get(key), list):
            issues.append(f"institutes.json: {key} must be a list")
    if issues:
        print("SCHEMA CHECK FAILED")
        for issue in issues:
            print("- " + issue)
        return 1
    print(f"Schema check passed: {len(concepts)} concepts, {len(readings)} readings, {len(institute_data['profiles'])} institute profiles, {len(institute_data['candidates'])} candidates")
    return 0


if __name__ == "__main__":
    sys.exit(main())
