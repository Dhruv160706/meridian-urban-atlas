import re
import unittest
from pathlib import Path

from tests.common import get, write

BASE = Path(__file__).resolve().parents[1]


class AntigravityUpgradeTests(unittest.TestCase):
    def test_courses_and_universities_are_not_truncated(self):
        courses = get("/api/courses")["items"]
        universities = get("/api/universities")["items"]
        self.assertGreater(len(courses), 1000)
        self.assertGreaterEqual(len(universities), 81)

    def test_personal_activity_deduplicates_identical_events(self):
        payload = {
            "type": "view",
            "id": "antigravity-dedup-probe",
            "label": "Antigravity Dedup Probe",
            "at": "2026-11-30T01:02:03Z",
        }
        status1, _ = write("/api/personal/activity", "POST", payload)
        status2, _ = write("/api/personal/activity", "POST", payload)
        self.assertEqual(status1, 200)
        self.assertEqual(status2, 200)
        matches = [
            item
            for item in get("/api/personal")["activity"]
            if item.get("id") == "antigravity-dedup-probe" and item.get("at") == "2026-11-30T01:02:03Z"
        ]
        self.assertEqual(len(matches), 1)

    def test_custom_collection_create_and_delete_roundtrip(self):
        status, snapshot = write(
            "/api/personal/collections",
            "POST",
            {"name": "QA Verification Pack", "notes": "Temporary roundtrip", "tags": ["india", "studio"], "items": []},
        )
        self.assertEqual(status, 200)
        created = next((c for c in snapshot["collections"] if c["name"] == "QA Verification Pack"), None)
        self.assertIsNotNone(created)
        del_status, after = write(f"/api/personal/collections/{created['id']}", "DELETE", {})
        self.assertEqual(del_status, 200)
        self.assertFalse(any(c["id"] == created["id"] for c in after["collections"]))

    def test_atlas_project_precision_and_country_filters_and_map_country_code(self):
        all_projects = get("/api/atlas/projects")["items"]
        mapped = get("/api/atlas/projects", {"precision": "mapped"})["items"]
        unmapped = get("/api/atlas/projects", {"precision": "unmapped"})["items"]
        india = get("/api/atlas/projects", {"country": "IN"})["items"]

        self.assertEqual(len(mapped) + len(unmapped), len(all_projects))
        self.assertTrue(mapped)
        self.assertTrue(all(x.get("place_id") and x.get("geometry_precision") != "unmapped" for x in mapped))
        self.assertTrue(india)
        self.assertTrue(all(x.get("place_country_code") == "IN" for x in india))

        features = get("/api/atlas/map")["items"]
        places = [f for f in features if f.get("type") == "place"]
        self.assertTrue(places)
        self.assertTrue(all("country_code" in f for f in places))
        self.assertTrue(any(f.get("country_code") == "IN" for f in places))

    def test_map_svg_overflow_wheel_gating_and_worker_india_filter(self):
        atlas_css = (BASE / "frontend" / "atlas.css").read_text(encoding="utf-8")
        app_css = (BASE / "frontend" / "app.css").read_text(encoding="utf-8")
        atlas_js = (BASE / "frontend" / "atlas.js").read_text(encoding="utf-8")
        worker_js = (BASE / "frontend" / "atlas-map-worker.js").read_text(encoding="utf-8")
        polish_js = (BASE / "frontend" / "atlas-polish.js").read_text(encoding="utf-8")

        self.assertIn("overflow:hidden!important", atlas_css)
        self.assertIn("--atlas-forest-btn:#1c5d4d", atlas_css)
        self.assertIn("--btn-primary-bg:#2563eb", app_css)
        self.assertIn("!atlasState.wheelZoom&&!e.ctrlKey&&!e.metaKey", atlas_js)
        self.assertIn("check-india", atlas_js)
        self.assertIn("respondIndiaPoints", worker_js)
        self.assertNotIn("MutationObserver", polish_js)

    def test_frontend_upgrades_studio_learning_showcase_and_shell(self):
        app_js = (BASE / "frontend" / "app.js").read_text(encoding="utf-8")
        studio_js = (BASE / "frontend" / "studio.js").read_text(encoding="utf-8")
        learning_js = (BASE / "frontend" / "learning.js").read_text(encoding="utf-8")
        showcase_js = (BASE / "frontend" / "school-showcase.js").read_text(encoding="utf-8")

        for needle in ("AbortController", "renderSeq", "openCollectionBuilder", "openDomainOverrideDialog", "delete-collection", "discovery-starter-grid", "curriculum-structure-grid"):
            self.assertIn(needle, app_js)
        for needle in ("STUDIO_SAFEGUARDS", "studioSafeguardsMarkup", "data-template-print", "studioRenderSelector", "studio-selector-controls"):
            self.assertIn(needle, studio_js)
        for needle in ("learning-level", "levelBucket"):
            self.assertIn(needle, learning_js)
        for needle in ("swapFallback", "data-showcase-scope"):
            self.assertIn(needle, showcase_js)

    def test_no_blocking_native_dialogs_and_balanced_css_braces(self):
        frontend = BASE / "frontend"
        for js_file in frontend.glob("*.js"):
            txt = js_file.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"\b(?:prompt|confirm|alert)\s*\(", txt), f"Blocking dialog in {js_file.name}")
        for css_file in frontend.glob("*.css"):
            txt = css_file.read_text(encoding="utf-8")
            self.assertEqual(txt.count("{"), txt.count("}"), f"Unbalanced braces in {css_file.name}")

    def test_atlas_modules_and_featured_references_resolve_cleanly(self):
        orgs = get("/api/atlas/organizations", {"q": "CEPT"})["items"]
        self.assertTrue(orgs)
        for route in ("/api/atlas/infrastructure-pulse", "/api/atlas/changes", "/api/atlas/review", "/api/atlas/places"):
            data = get(route)
            self.assertIsInstance(data, dict, route)
        for did in (
            "planning-osm-india-geofabrik",
            "planning-smart-cities-india-catalog",
            "census-population-finder",
            "planning-ghsl-urban-centre-database-r2024a",
            "planning-ghs-wup-pop-r2025a",
            "planning-un-wup-2025",
        ):
            rec = get("/api/detail", {"type": "dataset", "id": did})
            self.assertEqual(rec["dataset_id"], did)
        for sid in (
            "niti-urban-planning-capacity-2021",
            "census-india-tables-api",
            "niua-gis-urban-planning",
            "itdp-complete-streets",
        ):
            rec = get("/api/detail", {"type": "planning_source", "id": sid})
            self.assertEqual(rec["source_id"], sid)


if __name__ == "__main__":
    unittest.main()
