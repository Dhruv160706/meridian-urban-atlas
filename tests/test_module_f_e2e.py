import csv
import io
import unittest
from common import call, get, write

class ModuleFE2ETests(unittest.TestCase):
    def test_create_edit_delete_restore_import_reindex_export(self):
        status, created = write("/api/datasets", "POST", {"title_original":"Test fixture: planning pipeline", "category_original":"Test only", "description_original":"fixture"})
        self.assertEqual(status, 201)
        did = created["dataset_id"]
        status, edited = write("/api/datasets/" + did, "PUT", {"description_original":"updated fixture"})
        self.assertEqual(status, 200)
        self.assertIn("description_original", edited["updated_fields"])
        detail = get("/api/detail", {"type":"dataset", "id":did})
        self.assertEqual(detail["description_original"], "updated fixture")
        self.assertTrue(any(x["field_name"] == "description_original" for x in detail["provenance"]))
        self.assertGreaterEqual(len(get("/api/history")["items"]), 1)
        status, deleted = write("/api/datasets/" + did + "/delete", "POST", {})
        self.assertEqual(status, 200); self.assertTrue(deleted["is_soft_deleted"])
        status, restored = write("/api/datasets/" + did + "/restore", "POST", {})
        self.assertEqual(status, 200); self.assertFalse(restored["is_soft_deleted"])
        text = "name,provider_custodian,category,access_url\nFixture import A,Test lab,Test,https://example.org/a\nFixture import A,Test lab,Test,https://example.org/a\nFixture import B,Test lab,Test,https://example.org/b\n"
        status, preview = write("/api/import/preview", "POST", {"csv_text":text})
        self.assertEqual(status, 200); self.assertEqual(preview["rows"], 3); self.assertEqual(len(preview["duplicates"]), 1)
        status, imported = write("/api/import", "POST", {"csv_text":text})
        self.assertEqual(status, 201); self.assertEqual(len(imported["inserted"]), 2); self.assertEqual(len(imported["duplicates_skipped"]), 1)
        write("/api/search/rebuild", "POST", {})
        self.assertGreater(len(get("/api/search", {"q":"Fixture import A"})["datasets"]), 0)
        status, export = call("/api/export.csv", raw=True)
        self.assertEqual(status, 200); self.assertTrue(export.startswith(b"\xef\xbb\xbf"))
        rows = list(csv.DictReader(io.StringIO(export.decode("utf-8-sig"))))
        self.assertTrue(any(x.get("title_original") == "Fixture import A" for x in rows))
        self.assertTrue(any(x.get("title_original") == "Test fixture: planning pipeline" for x in rows))

if __name__ == "__main__": unittest.main()
