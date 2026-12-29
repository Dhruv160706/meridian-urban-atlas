import json
import unittest
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parents[1]


class LearningLibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (BASE / "frontend" / "index.html").read_text(encoding="utf-8")
        cls.app = (BASE / "frontend" / "app.js").read_text(encoding="utf-8")
        cls.learning_js = (BASE / "frontend" / "learning.js").read_text(encoding="utf-8")
        cls.studio_js = (BASE / "frontend" / "studio.js").read_text(encoding="utf-8")
        cls.studio_extra = (BASE / "frontend" / "studio-extra.js").read_text(encoding="utf-8")
        cls.school_showcase = (BASE / "frontend" / "school-showcase.js").read_text(encoding="utf-8")
        cls.catalogue = json.loads((BASE / "frontend" / "assets" / "digital-learning.json").read_text(encoding="utf-8"))

    def test_navigation_and_assets_are_connected(self):
        self.assertTrue('data-module="R"' in self.html or 'data-uo-lens="network"' in self.html)
        self.assertIn("/frontend/urbanos-views.js?", self.html)
        self.assertIn("/frontend/assets/digital-learning.json", (BASE / "frontend" / "urbanos-views.js").read_text(encoding="utf-8"))
        self.assertIn("/frontend/assets/digital-learning.json", self.learning_js)
        self.assertIn('state.module==="R"', self.app)
        self.assertIn("window.renderLearning = renderLearning", self.learning_js)

    def test_catalogue_has_unique_valid_resources_and_paths(self):
        items = self.catalogue["items"]
        ids = [item["id"] for item in items]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(items), 50)
        for item in items:
            for field in ("title", "provider", "url", "subject", "description", "provenance"):
                self.assertTrue(item.get(field), f"{item.get('id')} is missing {field}")
            self.assertEqual(urlparse(item["url"]).scheme, "https", item["id"])
        known = set(ids)
        self.assertGreaterEqual(len(self.catalogue["paths"]), 5)
        for path in self.catalogue["paths"]:
            self.assertTrue(path["items"], path["id"])
            self.assertTrue(set(path["items"]).issubset(known), path["id"])
        guides = self.catalogue["reading_guides"]
        self.assertEqual(len(guides), 11)
        for guide in guides:
            self.assertTrue(guide["items"], guide["id"])
            self.assertTrue(set(guide["items"]).issubset(known), guide["id"])
            for resource_id in guide["items"]:
                resource = next(item for item in items if item["id"] == resource_id)
                self.assertIn(resource["kind"], ("reading", "curriculum"), guide["id"])
        self.assertIn("data-reading-guide", self.learning_js)
        self.assertIn("PLANNING STUDIO · READING ROUTES", self.learning_js)
        self.assertIn("window.openLearningGuide", self.learning_js)
        self.assertIn("data-template-reading", self.studio_js)
        for route_id in (
            "studio-reading-urban-area", "studio-reading-regional", "studio-reading-transport",
            "studio-reading-urban-design", "studio-reading-housing", "studio-reading-climate",
            "studio-reading-infrastructure", "studio-reading-governance",
        ):
            self.assertIn(route_id, self.studio_js)
        for route_id in ("studio-reading-area-appreciation", "studio-reading-local-area-plan", "studio-reading-site-layout"):
            self.assertIn(route_id, self.studio_extra)

    def test_planning_video_channels_are_prominent_and_sourced(self):
        videos = [item for item in self.catalogue["items"] if item["kind"] == "video"]
        ids = {item["id"] for item in videos}
        self.assertGreaterEqual(len(videos), 9)
        self.assertTrue({"city-beautiful-channel", "terraspatial-channel", "esri-youtube", "qgis-youtube", "unhabitat-global-urban-lectures", "iirs-outreach-youtube"}.issubset(ids))
        self.assertIn("YouTube & video channels", self.learning_js)
        self.assertIn("Browse planning YouTube channels", self.learning_js)
        self.assertTrue(all(item["url"].startswith("https://www.youtube.com/") for item in videos))

    def test_school_facilities_and_student_work_are_connected(self):
        self.assertIn("/frontend/school-showcase.js?", self.html)
        self.assertIn("window.SCHOOL_SHOWCASE", (BASE / "frontend" / "urbanos-views.js").read_text(encoding="utf-8"))
        self.assertIn("window.renderSchoolShowcase", self.school_showcase)
        for entry in ("spa-bhopal-gis", "spa-delhi-gis", "cept-cupp", "cept-cwas", "cept-coe-transport", "mit-city-form", "spabhopal-area-appreciation", "cept-portfolio", "mit-entwine", "ucl-bsp-expo"):
            self.assertIn(entry, self.school_showcase)
        self.assertIn('schoolExplorerTab:"programmes"', self.app)
        self.assertIn('data-school-explore="facilities"', self.app)

    def test_learning_visuals_use_attributed_local_sources(self):
        self.assertIn("learning-visual-grid", self.learning_js)
        self.assertIn("Healthy-Street-Dividend.jpg", self.learning_js)
        self.assertIn("Transport-Schemes-08-scaled.jpg", self.learning_js)
        self.assertIn("ITDP India", self.learning_js)

    def test_learning_plan_is_local_persistent_exportable_and_not_a_credential(self):
        self.assertIn('const PLAN_KEY = "nagarlens.learning.plan.v1"', self.learning_js)
        self.assertIn('localStorage.setItem(PLAN_KEY, JSON.stringify(plan))', self.learning_js)
        self.assertIn('data-learning-plan-toggle', self.learning_js)
        self.assertIn('data-learning-progress', self.learning_js)
        self.assertIn('data-learning-note', self.learning_js)
        self.assertIn('data-learning-export-plan', self.learning_js)
        self.assertIn('Download plan backup · JSON', self.learning_js)
        self.assertIn('not a provider certificate', self.learning_js)

    def test_dashboard_shelf_has_distinguished_tools_twins_and_case_studies(self):
        dashboards = [item for item in self.catalogue["items"] if item["kind"] == "dashboard"]
        self.assertEqual(len(dashboards), 15)
        self.assertEqual(sum("interactive" in item["dashboard_groups"] for item in dashboards), 12)
        self.assertEqual(sum("twin" in item["dashboard_groups"] for item in dashboards), 4)
        self.assertEqual(sum("case-study" in item["dashboard_groups"] for item in dashboards), 2)
        self.assertIn('data-learning-jump-dashboards', self.learning_js)
        self.assertIn('data-dashboard-type', self.learning_js)
        self.assertIn('state.tab === "dashboards"', self.learning_js)
        self.assertIn("publisherReference", self.learning_js)
        self.assertIn("item.action_label", self.learning_js)
        self.assertIn("Dashboards & twins", self.learning_js)
        ids = {item["id"] for item in dashboards}
        self.assertTrue({
            "dashboard-shift-transport", "dashboard-wri-citymetrics", "dashboard-energy-access-explorer",
            "dashboard-btp-congestion", "dashboard-mumbai-climate-action", "dashboard-bhubaneswar-climate-twin",
            "dashboard-tinai", "dashboard-singapore-virtual", "dashboard-innpact-narsapur-twin",
        }.issubset(ids))
        for item in dashboards:
            self.assertTrue(item.get("display_type"), item["id"])
            self.assertTrue(item.get("dashboard_groups"), item["id"])
            self.assertTrue(item.get("availability"), item["id"])
            self.assertTrue(item.get("access"), item["id"])
            self.assertTrue(item.get("action_label"), item["id"])
            self.assertTrue(item.get("provenance"), item["id"])
            self.assertEqual(urlparse(item["url"]).scheme, "https", item["id"])
        self.assertIn("current platform access was not confirmed", next(item for item in dashboards if item["id"] == "dashboard-singapore-virtual")["availability"])
        self.assertIn("timed out", next(item for item in dashboards if item["id"] == "dashboard-btp-congestion")["availability"])
        self.assertIn("data-dashboard-groups", self.learning_js)
        self.assertIn("Public project case", " ".join(item["access"] for item in dashboards))

    def test_shared_nptel_workbook_links_and_saved_resource_handling(self):
        nptel = [item for item in self.catalogue["items"] if item["url"].startswith("https://nptel.ac.in/courses/")]
        self.assertEqual(len(nptel), 20)
        for item in nptel:
            self.assertTrue(item.get("official_page_title"), item["id"])
            self.assertTrue(item.get("host_institute"), item["id"])
            self.assertTrue(item.get("instructors"), item["id"])
            self.assertEqual(item.get("verification_status"), "Partly verified", item["id"])
            self.assertEqual(item.get("current_run"), "Not confirmed", item["id"])
            self.assertTrue(item.get("workbook_title"), item["id"])
        self.assertEqual(
            next(item for item in nptel if item["url"].endswith("109107182"))["title"],
            "Handling Large-Scale Unit Level Data",
        )
        self.assertIn("item.host_institute", self.learning_js)
        self.assertIn("Course faculty:", self.learning_js)
        self.assertIn('data-type="planning_source"', self.learning_js)
        self.assertIn('x.type==="planning_source"&&safeHref(x.id)', self.app)

    def test_workbook_leads_and_skill_area_discovery(self):
        items = {item["id"]: item for item in self.catalogue["items"]}
        self.assertEqual(len(items), 150)
        expected = {
            "mitx-leadership-in-planning", "cravis-climate-atlas",
            "ceew-events-webinars", "esri-serious-games-case",
        }
        self.assertTrue(expected.issubset(items))
        self.assertEqual(items["mitx-leadership-in-planning"]["current_run"], "Not confirmed")
        self.assertEqual(items["ceew-events-webinars"]["kind"], "platform")
        self.assertEqual(items["esri-serious-games-case"]["kind"], "reading")
        for resource_id in expected:
            item = items[resource_id]
            self.assertTrue(item.get("provenance"), resource_id)
            self.assertTrue(item.get("last_checked"), resource_id)
            self.assertEqual(urlparse(item["url"]).scheme, "https", resource_id)
        self.assertIn("esri-serious-games-case", next(g for g in self.catalogue["subject_guides"] if g["id"] == "subject-reading-gis-data")["items"])
        self.assertIn("esri-serious-games-case", next(g for g in self.catalogue["reading_guides"] if g["id"] == "studio-reading-climate")["items"])
        self.assertIn('id="learning-skill-focus"', self.learning_js)
        self.assertIn("SKILL_FOCUSES", self.learning_js)
        self.assertIn("matchesSkillFocus", self.learning_js)
        self.assertIn("skillFocus = event.target.value", self.learning_js)

    def test_subject_reading_routes_cover_the_sourced_spab_curriculum(self):
        guides = self.catalogue["subject_guides"]
        self.assertEqual(len(guides), 20)
        known_resources = {item["id"]: item for item in self.catalogue["items"]}
        course_codes = [code for guide in guides for code in guide["course_codes"]]
        curricula = [
            json.loads((BASE / "data" / "curated" / filename).read_text(encoding="utf-8"))
            for filename in ("spab_bhopal_bplan_2026.json", "spab_bhopal_murp_2026.json")
        ]
        expected_codes = {course["code"] for curriculum in curricula for course in curriculum["courses"]}
        for guide in guides:
            self.assertEqual(len(guide["course_codes"]), len(set(guide["course_codes"])), guide["id"])
        self.assertEqual(set(course_codes), expected_codes)
        for guide in guides:
            self.assertGreaterEqual(len(guide["items"]), 3, guide["id"])
            self.assertTrue(set(guide["items"]).issubset(known_resources), guide["id"])
            self.assertTrue(all(known_resources[item]["kind"] in ("reading", "curriculum") for item in guide["items"]))
        self.assertIn("Recommended reading by planning subject", self.learning_js)
        self.assertIn('data-action="learning-guide"', self.app)
        self.assertIn("SPA Bhopal B.Plan / MURP topics", self.learning_js)


if __name__ == "__main__":
    unittest.main()
