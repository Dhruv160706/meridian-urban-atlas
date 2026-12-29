import unittest
from pathlib import Path
from common import get, write


class AtlasApiTests(unittest.TestCase):
    def test_overview_does_not_wait_for_map_and_keeps_a_bounded_error_state(self):
        atlas_source = (Path(__file__).resolve().parents[1] / "frontend" / "atlas.js").read_text(encoding="utf-8")
        start = atlas_source.index("async function renderOverview")
        end = atlas_source.index("function renderProjects", start)
        overview = atlas_source[start:end]
        self.assertIn('await Promise.all([api("/atlas/summary"),api("/atlas/projects"),api("/atlas/research"),api("/atlas/organizations"),api("/atlas/changes")', overview)
        self.assertNotIn('api("/atlas/map")', overview.split('target.innerHTML=', 1)[0])
        self.assertIn('api("/atlas/map",{signal:controller.signal})', overview)
        self.assertIn('setTimeout(()=>controller.abort(),12000)', overview)
        self.assertIn('requestAnimationFrame(scheduleMap)', overview)
        self.assertIn('requestIdleCallback(()=>startMap(),{timeout:900})', overview)
        self.assertIn('atlas-map-loading-error', overview)
        self.assertNotIn('await mapTask', overview)

    def test_seed_records_and_geometry_are_evidence_labelled(self):
        summary = get("/api/atlas/summary")
        self.assertGreaterEqual(summary["projects"], 3)
        self.assertGreaterEqual(summary["organizations"], 8)
        self.assertGreaterEqual(summary["research"], 5)
        self.assertIn("not comprehensive", summary["source_coverage"]["project_records"])
        self.assertIn(f"{get('/api/summary')['datasets']:,} records", summary["source_coverage"]["dataset_catalog"])
        map_data = get("/api/atlas/map")
        self.assertIn(f"{len(map_data['routes'])} source-backed", summary["source_coverage"]["geometry"])
        self.assertNotIn("india", [item["id"] for item in map_data["items"]])
        project_places = [item for item in map_data["items"] if item.get("project_items")]
        self.assertTrue(project_places)
        self.assertTrue(all(project.get("title") and project.get("project_id") for place in project_places for project in place["project_items"]))
        projects = get("/api/atlas/projects")["items"]
        statuses = {x["status"] for x in projects}
        self.assertTrue({"Completed", "Status Unclear"}.issubset(statuses))
        self.assertTrue(statuses.issubset({"Proposed", "Approved", "Under Construction", "Completed", "Status Unclear"}))
        mumbai = next(x for x in get("/api/atlas/places")["items"] if x["place_id"] == "mumbai")
        self.assertIn("approximate", mumbai["geometry_precision"])
        map_items = map_data["items"]
        self.assertTrue(all(x["precision"] for x in map_items))
        self.assertTrue(all("route geometry" not in x["precision"].lower() or "no project route" in x["precision"].lower() for x in map_items))

    def test_connected_project_record_exposes_its_direct_source(self):
        organization = get("/api/atlas/detail", {"type": "organization", "id": "royal-government-bhutan"})
        relation = next(
            item for item in organization["relations"]
            if item["other_type"] == "project" and item["other_id"] == "arup-gelephu-mindfulness-city"
        )
        project = get("/api/atlas/detail", {"type": "project", "id": relation["other_id"]})
        self.assertEqual(relation["source_url"], project["source_url"])
        self.assertIn("/projects/gelephu-mindfulness-city-gmc/", relation["source_url"])
        atlas_js = (Path(__file__).resolve().parents[1] / "frontend" / "atlas.js").read_text(encoding="utf-8")
        self.assertIn("function atlasRelatedRecordMarkup(r)", atlas_js)
        self.assertIn("project:'Project information',research:'Research information'", atlas_js)
        self.assertIn('map(atlasRelatedRecordMarkup)', atlas_js)
        self.assertIn('Why this link appears', atlas_js)

    def test_review_queue_surfaces_unreachable_sources(self):
        rows = get("/api/atlas/review?status=OPEN")["items"]
        self.assertTrue(any("NIUA" in x["title"] for x in rows))
        self.assertTrue(any("NCRTC" in x["title"] for x in rows))
        item = next(x for x in rows if x["review_id"] == "review-mumbai-status")
        status, out = write("/api/atlas/review/" + item["review_id"], "POST", {"status":"RESOLVED", "note":"Test-only review."})
        self.assertEqual(status, 200)
        self.assertEqual(out["status"], "RESOLVED")
        write("/api/atlas/review/" + item["review_id"], "POST", {"status":"OPEN", "note":""})

    def test_project_add_update_audit_search_and_saved_item(self):
        body = {
            "title":"Test-only Atlas project",
            "sector":"Transport",
            "status":"Status Unclear",
            "place_id":"india",
            "source_url":"https://example.org/fixture",
            "source_reported_date":"2026-10-31",
            "evidence_summary":"Test fixture evidence from an isolated database only.",
        }
        status, created = write("/api/atlas/projects", "POST", body)
        self.assertEqual(status, 201)
        pid = created["project_id"]
        status, updated = write("/api/atlas/projects/" + pid + "/update", "POST", {
            "status":"Completed",
            "source_url":"https://example.org/fixture",
            "source_reported_date":"2026-11-01",
            "verification_status":"Single-Source",
            "evidence_summary":"Test fixture status evidence from an isolated database only.",
        })
        self.assertEqual(status, 200)
        self.assertEqual(updated["updated_fields"], ["status"])
        detail = get("/api/atlas/detail", {"type":"project", "id":pid})
        self.assertTrue(any(x["new_value"] == "Completed" for x in detail["history"]))
        self.assertTrue(any(x["event_type"] == "status_transition" for x in get("/api/atlas/changes", {"from":"2026-11-01","to":"2026-11-30"})["items"]))
        self.assertTrue(any(x["id"] == pid for x in get("/api/atlas/search", {"q":"Test-only Atlas project"})["items"]))
        status, _ = write("/api/personal/favourites", "POST", {"type":"project", "id":pid, "label":body["title"]})
        self.assertEqual(status, 200)
        library = get("/api/personal")
        self.assertTrue(any(x["type"] == "project" and x["id"] == pid for x in library["bookmarks"]))
        write("/api/personal/favourites", "DELETE", {"type":"project", "id":pid})

    def test_invalid_lifecycle_status_is_rejected(self):
        status, result = write("/api/atlas/projects", "POST", {
            "title":"Invalid test fixture", "sector":"Transport", "status":"Mostly done",
            "source_url":"https://example.org/fixture", "evidence_summary":"Test-only invalid lifecycle label.",
        })
        self.assertEqual(status, 400)
        self.assertIn("supported lifecycle", result["error"])


if __name__ == "__main__":
    unittest.main()
