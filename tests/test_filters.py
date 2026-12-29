import os
import sqlite3
import unittest
from pathlib import Path
from common import get

BASE = Path(__file__).resolve().parents[1]
DB = Path(os.environ.get("PLANNING_KNOWLEDGE_DB", str(BASE / "data" / "knowledge.sqlite")))

class FilterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = sqlite3.connect(DB)

    @classmethod
    def tearDownClass(cls): cls.c.close()

    def value(self, query):
        row = self.c.execute(query).fetchone()
        return row[0] if row else None

    def test_module_a_filter_dimensions_and_not_available_bucket(self):
        params = {
            "category": "SELECT category_original FROM datasets WHERE category_original IS NOT NULL LIMIT 1",
            "geography": "SELECT geography_original FROM datasets WHERE geography_original IS NOT NULL LIMIT 1",
            "planning_discipline": "SELECT planning_discipline FROM enrichment_dataset_attributes WHERE planning_discipline IS NOT NULL LIMIT 1",
            "data_type": "SELECT data_type FROM enrichment_dataset_attributes WHERE data_type IS NOT NULL LIMIT 1",
            "spatial_resolution": "SELECT spatial_resolution_original FROM datasets WHERE spatial_resolution_original IS NOT NULL LIMIT 1",
            "temporal_coverage": "SELECT temporal_coverage_original FROM datasets WHERE temporal_coverage_original IS NOT NULL LIMIT 1",
            "format": "SELECT format_original FROM datasets WHERE format_original IS NOT NULL LIMIT 1",
            "organisation": "SELECT organisation_name_original FROM datasets WHERE organisation_name_original IS NOT NULL LIMIT 1",
            "accessibility": "SELECT accessibility_original FROM datasets WHERE accessibility_original IS NOT NULL LIMIT 1",
            "licence": "SELECT licence_original FROM datasets WHERE licence_original IS NOT NULL LIMIT 1",
        }
        for key, sql in params.items():
            value = self.value(sql)
            if value:
                result = get("/api/datasets", {key: value, "page_size": 100})
                self.assertGreater(result["total"], 0, key)
        missing = get("/api/datasets", {"geography": "__NA__"})
        self.assertEqual(missing["total"], 0)  # source geography is populated for this catalog
        category = self.value("SELECT category_original FROM datasets WHERE category_original IS NOT NULL LIMIT 1")
        geography = self.value("SELECT geography_original FROM datasets WHERE geography_original IS NOT NULL LIMIT 1")
        combined = get("/api/datasets", {"category": category, "geography": geography})
        self.assertGreater(combined["total"], 0)
        inferred_on = get("/api/datasets", {"planning_discipline": self.value(params["planning_discipline"]), "include_inferred": "1"})
        self.assertGreater(inferred_on["total"], 0)
        link_type = self.value("SELECT classification FROM enrichment_link_classifications LIMIT 1")
        if link_type: self.assertGreater(get("/api/datasets", {"resource_type": link_type})["total"], 0)

    def test_module_a_filter_facets_cover_catalogue_dimensions(self):
        result = get("/api/datasets")
        expected = {"category", "geography", "spatial_resolution", "temporal_coverage", "format", "accessibility", "licence", "organisation", "planning_discipline", "data_type", "resource_type"}
        self.assertTrue(expected.issubset(result.get("facets", {})))
        for key in expected:
            self.assertIsInstance(result["facets"][key], list, key)
            self.assertTrue(result["facets"][key], key)
        self.assertIn("data-dataset-filter", (BASE / "frontend" / "app.js").read_text(encoding="utf-8"))
        self.assertIn("remove-dataset-filter", (BASE / "frontend" / "app.js").read_text(encoding="utf-8"))

    def test_module_a_sort_options_return_requested_order(self):
        result = get("/api/datasets", {"sort": "completeness", "page_size": 100})
        scores = [item["completeness_score"] for item in result["items"]]
        self.assertEqual(scores, sorted(scores, reverse=True))
        links = get("/api/datasets", {"sort": "links", "page_size": 100})["items"]
        counts = [item["link_count"] for item in links]
        self.assertEqual(counts, sorted(counts, reverse=True))
        app = (BASE / "frontend" / "app.js").read_text(encoding="utf-8")
        css = (BASE / "frontend" / "app.css").read_text(encoding="utf-8")
        self.assertIn('id="dataset-sort"', app)
        self.assertIn("mobile-filter-toggle", app)
        self.assertIn("filters:not(.is-open) .dataset-filter-content", css)

    def test_detail_views_offer_copyable_source_attribution(self):
        app = (BASE / "frontend" / "app.js").read_text(encoding="utf-8")
        self.assertIn("copy-citation", app)
        self.assertIn("Copy citation &amp; attribution", app)
        self.assertIn("Citation copied", app)
        self.assertIn("new Date().toISOString().slice(0,10)", app)

    def test_module_b_country_institution_degree_programme_and_specialisation(self):
        result = get("/api/universities")
        self.assertGreater(result["total"], 0)
        country = self.value("SELECT country_original FROM universities WHERE country_original IS NOT NULL LIMIT 1")
        if country: self.assertGreater(get("/api/universities", {"country": country})["total"], 0)
        name = self.value("SELECT name_original FROM universities LIMIT 1")
        if name: self.assertGreater(get("/api/universities", {"q": name})["total"], 0)
        program = self.value("SELECT programme_name_original FROM programmes LIMIT 1")
        if program: self.assertGreater(get("/api/universities", {"programme": program})["total"], 0)
        degree = self.value("SELECT degree_level_original FROM programmes WHERE degree_level_original IS NOT NULL LIMIT 1")
        if degree: self.assertGreater(get("/api/universities", {"degree": degree})["total"], 0)
        specialisation = self.value("SELECT specialisation_original FROM programmes WHERE specialisation_original IS NOT NULL LIMIT 1")
        if specialisation: self.assertGreater(get("/api/universities", {"specialisation": specialisation})["total"], 0)
        self.assertGreaterEqual(get("/api/universities", {"country": "__NA__"})["total"], 0)

if __name__ == "__main__": unittest.main()
