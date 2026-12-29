import json
import os
import sqlite3
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DB = Path(os.environ.get("PLANNING_KNOWLEDGE_DB", str(BASE / "data" / "knowledge.sqlite")))

class ReconciliationTests(unittest.TestCase):
    def test_every_file_obeys_record_accounting(self):
        c = sqlite3.connect(DB)
        rows = c.execute("SELECT relative_path,repository_assignment,source_count,loaded_count,merged_duplicate_count,excluded_count,unexplained_delta,exclusions_json FROM file_reconciliation").fetchall()
        self.assertGreaterEqual(len(rows), 100)
        for path, repo, source, loaded, merged, excluded, delta, notes in rows:
            self.assertEqual(source, loaded + merged + excluded, path)
            self.assertEqual(delta, 0, path)
            self.assertTrue(json.loads(notes), path)
            self.assertIn(repo, {"Repo_A_Spatial_Data", "Repo_B_Planning_Schools"})
        self.assertEqual(c.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        c.close()

if __name__ == "__main__": unittest.main()
