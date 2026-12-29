import json
import os
import re
import sqlite3
import time
import unittest
from pathlib import Path
from common import get

BASE = Path(__file__).resolve().parents[1]
DB = Path(os.environ.get("PLANNING_KNOWLEDGE_DB", str(BASE / "data" / "knowledge.sqlite")))
QUERIES = ["Urban Climate", "Transportation Planning", "Remote Sensing", "urban heat island", "land surface temperature", "census population", "housing", "regional planning", "geospatial", "climate resilience", "transport mobility", "transporation", "remte sensing", "quantum chromodynamics astrophysics xyz999"]

class SearchRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = []
        for query in QUERIES:
            started = time.perf_counter()
            result = get("/api/search", {"q": query})
            elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
            cls.results.append({"query": query, "dataset_count": len(result["datasets"]), "university_count": len(result["universities"]), "programme_count": len(result["programmes"]), "course_count": len(result["courses"]), "top_dataset": result["datasets"][0]["title_original"] if result["datasets"] else None, "top_university": result["universities"][0]["name_original"] if result["universities"] else None, "latency_ms": elapsed_ms, "match_type": result.get("match_type"), "corrected_query": result.get("corrected_query"), "suggestion_count": len(result.get("suggestions", []))})
        c = sqlite3.connect(DB)
        text = " ".join(x[0] for x in c.execute("SELECT search_text FROM search_index"))
        cls.non_ascii = re.findall(r"[^\x00-\x7F]{1,}", text)
        c.close()
        if cls.non_ascii:
            query = cls.non_ascii[0][:24]
            started = time.perf_counter(); result = get("/api/search", {"q": query})
            cls.results.append({"query": query, "dataset_count": len(result["datasets"]), "university_count": len(result["universities"]), "programme_count": len(result["programmes"]), "course_count": len(result["courses"]), "top_dataset": result["datasets"][0]["title_original"] if result["datasets"] else None, "top_university": result["universities"][0]["name_original"] if result["universities"] else None, "latency_ms": round((time.perf_counter()-started)*1000,2), "match_type": result.get("match_type"), "corrected_query": result.get("corrected_query"), "suggestion_count": len(result.get("suggestions", [])), "international_term": True})
        report_dir = BASE / "artifacts" / "reports"; report_dir.mkdir(parents=True, exist_ok=True)
        (report_dir / "search_regression.json").write_text(json.dumps(cls.results, ensure_ascii=False, indent=2), encoding="utf-8")

    def test_all_regression_queries_return_well_formed_results(self):
        self.assertGreaterEqual(len(self.results), 14)
        for row in self.results:
            self.assertIn("latency_ms", row)
            self.assertGreaterEqual(row["dataset_count"] + row["university_count"] + row["programme_count"] + row["course_count"], 0)
        zero = next(x for x in self.results if x["query"].startswith("quantum chromodynamics"))
        self.assertEqual(zero["dataset_count"] + zero["university_count"] + zero["programme_count"] + zero["course_count"], 0)
        self.assertGreater(zero["suggestion_count"], 0)

    def test_typo_fallback_and_match_explanations(self):
        typo = get("/api/search", {"q": "transporation"})
        self.assertEqual(typo.get("match_type"), "Fuzzy Typo Fallback")
        self.assertTrue(typo.get("corrected_query"))
        if typo["datasets"]:
            self.assertIn("match_explanation", typo["datasets"][0])
            self.assertEqual(typo["datasets"][0]["match_explanation"]["match_type"], "Fuzzy Typo Fallback")

if __name__ == "__main__": unittest.main()
