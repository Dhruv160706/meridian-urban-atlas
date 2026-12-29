import unittest
from pathlib import Path
from tests.common import get

BASE = Path(__file__).resolve().parents[1]


class GoalUpgradeTests(unittest.TestCase):
    def test_global_projects_and_places_enriched(self):
        projects = get("/api/atlas/projects")["items"]
        ids = {p["project_id"] for p in projects}
        for pid in ("gpe-paris", "bogota-metro-l1", "melbourne-srl-east", "sg-gsw-mp2025", "lagos-blue-line", "sf-waterfront-plan"):
            self.assertIn(pid, ids)
        places = {p["place_id"] for p in get("/api/atlas/places")["items"]}
        for pl in ("paris-fr", "bogota-co", "melbourne-au", "lagos-ng", "san-francisco-us", "tokyo-jp", "enschede-nl"):
            self.assertIn(pl, places)

    def test_refresh_status_and_news_endpoints(self):
        st = get("/api/atlas/refresh/status")
        self.assertIn("running", st)
        self.assertGreaterEqual(len(st["sources"]), 3)
        self.assertGreater(st["news_count"], 0)
        news = get("/api/atlas/news", {"limit": "10"})
        self.assertTrue(news["items"])
        self.assertTrue(all(x.get("source_url", "").startswith("http") for x in news["items"]))

    def test_schools_enriched_and_manifest_valid(self):
        unis = get("/api/universities")["items"]
        names = {u["name_original"] for u in unis}
        self.assertIn("IISc Bengaluru — CiSTUP", names)
        self.assertIn("University of Twente — ITC (PLAN Dept.)", names)
        self.assertIn("UP School of Urban and Regional Planning (UP SURP)".replace("UP School of Urban and Regional Planning (UP SURP)", "University of the Philippines — SURP"), names)
        showcase = (BASE / "frontend" / "school-showcase.js").read_text(encoding="utf-8")
        for needle in ("iisc-cistup", "harvard-gsd-upd", "itc-utwente-plan", "utokyo-due", "knust-planning"):
            self.assertIn(needle, showcase)
        self.assertTrue((BASE / "frontend" / "manifest.webmanifest").is_file())
        self.assertTrue((BASE / "frontend" / "urbanos.js").is_file())
        self.assertTrue((BASE / "frontend" / "urbanos-views.js").is_file())
        self.assertTrue((BASE / "frontend" / "urbanos.css").is_file())
        app_js = (BASE / "frontend" / "app.js").read_text(encoding="utf-8")
        self.assertIn("isVerifiedSchool", app_js)

    def test_wave3_zero_queued_schools_and_massive_expansion(self):
        unis = get("/api/universities")["items"]
        queued = [u for u in unis if "queued" in str(u.get("source_status_original") or "").lower()]
        self.assertEqual(len(queued), 0, f"Expected 0 queued schools, got {queued}")
        asum = get("/api/atlas/summary")
        self.assertGreaterEqual(asum["organizations"], 150)
        self.assertGreaterEqual(asum["places"], 100)
        self.assertGreaterEqual(asum["projects"], 185)
        self.assertGreaterEqual(asum["research"], 165)
        self.assertGreaterEqual(get("/api/summary")["planning_sources"], 60)
        self.assertGreaterEqual(get("/api/atlas/news")["total"], 50)


if __name__ == "__main__":
    unittest.main()
