import os
import uuid
import unittest
from pathlib import Path
from pipeline import run_pipeline as rp

class PipelineUnitTests(unittest.TestCase):
    def test_unicode_normalisation_keeps_original_separate(self):
        original = "  Café\u200b  planning  "
        self.assertEqual(rp.norm(original), "café planning")
        self.assertEqual(original, "  Café\u200b  planning  ")

    def test_stable_identifiers_are_deterministic(self):
        self.assertEqual(rp.stable("ds-", "A", "B"), rp.stable("ds-", "A", "B"))
        self.assertNotEqual(rp.stable("ds-", "A", "B"), rp.stable("ds-", "B", "A"))

    def test_delimited_text_parser(self):
        root = Path(os.environ.get("PLANNING_TEST_WORKDIR", Path(__file__).parent))
        path = root / ("parser-test-" + uuid.uuid4().hex + ".csv")
        try:
            path.write_text("name,category\nCafé,Planning\n", encoding="utf-8")
            rows = rp.read_csv(path)
            self.assertEqual(rows[0]["name"], "Café")
            self.assertEqual(len(rp.iter_records(path, ".csv")), 1)
        finally:
            path.unlink(missing_ok=True)

    def test_markdown_table_and_url_helpers(self):
        rows = rp.markdown_rows("| Code | Course |\n|---|---|\n| URP101 | Planning Studio |")
        self.assertEqual(rows[0][2]["Code"], "URP101")
        self.assertTrue(rp.valid_url("https://example.org/data"))
        self.assertFalse(rp.valid_url("javascript:alert(1)"))
        self.assertEqual(rp.norm_url("HTTPS://Example.org//data/"), "https://example.org/data")

    def test_completeness_and_inference_vocabulary_are_deterministic(self):
        self.assertEqual(rp.score(3, 4), 75.0)
        self.assertEqual(len(rp.DOMAINS), 13)
        self.assertIn("GIS and remote sensing", rp.DOMAINS)
        self.assertEqual(rp.link_class("https://example.org/data.zip")[0], "Downloadable Data File")

if __name__ == "__main__": unittest.main()
