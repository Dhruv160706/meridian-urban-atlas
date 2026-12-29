import json
import os
import sqlite3
import unittest
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
BASE_URL = os.environ.get("TEST_BASE_URL", "http://127.0.0.1:8766")


def fetch_json(path):
    with urllib.request.urlopen(BASE_URL + path, timeout=15) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


class ScrapedExpansionTests(unittest.TestCase):
    def setUp(self):
        self.db_path = Path(os.environ.get("PLANNING_KNOWLEDGE_DB", BASE / "data" / "knowledge.sqlite"))

    def test_expanded_corpus_counts_and_preserved_user_records(self):
        with sqlite3.connect(self.db_path) as conn:
            datasets = conn.execute("SELECT COUNT(*) FROM datasets WHERE is_soft_deleted=0").fetchone()[0]
            projects = conn.execute("SELECT COUNT(*) FROM atlas_projects").fetchone()[0]
            routes = conn.execute("SELECT COUNT(*) FROM atlas_project_geometries").fetchone()[0]
            research = conn.execute("SELECT COUNT(*) FROM atlas_research_outputs").fetchone()[0]
            sources = conn.execute("SELECT COUNT(*) FROM planning_sources").fetchone()[0]
            courses = conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
            favs = conn.execute("SELECT COUNT(*) FROM user_favourites").fetchone()[0]
            user_ds = conn.execute("SELECT COUNT(*) FROM datasets WHERE origin='user'").fetchone()[0]
            null_geo = conn.execute(
                "SELECT COUNT(*) FROM datasets WHERE is_soft_deleted=0 AND (geography_original IS NULL OR trim(geography_original)='')"
            ).fetchone()[0]
        self.assertGreaterEqual(datasets, 1650)
        self.assertGreaterEqual(projects, 140)
        self.assertGreaterEqual(routes, 22)
        self.assertGreaterEqual(research, 150)
        self.assertGreaterEqual(sources, 34)
        self.assertGreaterEqual(courses, 1150)
        self.assertGreaterEqual(favs, 3)
        self.assertEqual(user_ds, 6)
        self.assertEqual(null_geo, 0)

    def test_map_routes_have_valid_geojson_and_non_osm_sources(self):
        status, payload = fetch_json("/api/atlas/map")
        self.assertEqual(status, 200)
        routes = payload.get("routes", [])
        self.assertGreaterEqual(len(routes), 22)
        for route in routes:
            geom = route.get("geometry") or {}
            self.assertIn(geom.get("type"), ("LineString", "MultiLineString"))
            src = (route.get("source_url") or "").lower()
            self.assertTrue(src.startswith("https://") or src.startswith("http://"))
            self.assertNotIn("openstreetmap.org", src)
            self.assertNotIn("osm.org", src)

    def test_dataset_scope_filter_and_geography_boundary(self):
        status_in, india_res = fetch_json("/api/datasets?scope=india&page_size=20")
        self.assertEqual(status_in, 200)
        self.assertGreaterEqual(india_res["total"], 100)
        status_city, city_res = fetch_json("/api/datasets?scope=city&page_size=20")
        self.assertEqual(status_city, 200)
        self.assertGreaterEqual(city_res["total"], 40)
        self.assertTrue(all(d.get("geography_original") for d in india_res.get("items", [])))
        self.assertTrue(all(any(k in d["geography_original"].lower() for k in ("india", "bengaluru", "mumbai", "delhi", "chennai", "ahmedabad", "pune", "hyderabad")) for d in india_res.get("items", [])))

    def test_projects_and_research_expanded_endpoints(self):
        _, proj = fetch_json("/api/atlas/projects")
        self.assertGreaterEqual(len(proj["items"]), 140)
        wb_items = [p for p in proj["items"] if "USD" in str(p.get("currency") or "")]
        self.assertGreater(len(wb_items), 10)
        _, res = fetch_json("/api/atlas/research")
        self.assertGreaterEqual(len(res["items"]), 150)
        publishers = {r.get("publisher") for r in res["items"] if r.get("publisher")}
        self.assertGreaterEqual(len(publishers), 8)

    def test_frontend_upgrades_present(self):
        atlas_js = (BASE / "frontend" / "atlas.js").read_text(encoding="utf-8")
        app_js = (BASE / "frontend" / "app.js").read_text(encoding="utf-8")
        self.assertIn("function atlasFormatCost", atlas_js)
        self.assertIn("routes:true", atlas_js)
        self.assertIn("researchPublisher", atlas_js)
        self.assertIn("zoom-map-route", atlas_js)
        self.assertIn('data-action="dataset-scope"', app_js)


if __name__ == "__main__":
    unittest.main()
