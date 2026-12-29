import json
import sqlite3
import unittest
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit
from pipeline.run_pipeline import valid_url

BASE = Path(__file__).resolve().parents[1]
DB = Path(__import__("os").environ.get("PLANNING_KNOWLEDGE_DB", str(BASE / "data" / "knowledge.sqlite")))

class LinkAuditTests(unittest.TestCase):
    def test_all_resource_links_are_syntactically_valid_and_reported(self):
        c = sqlite3.connect(DB)
        rows = c.execute("SELECT l.url_original,l.link_health_status,COALESCE(e.classification,'Unclassified') FROM resource_links l LEFT JOIN enrichment_link_classifications e ON e.link_id=l.link_id").fetchall()
        self.assertGreater(len(rows), 0)
        bad = [u for u, _, _ in rows if not valid_url(u) or not urlsplit(u).hostname]
        counts = {"total":len(rows),"by_status":dict(Counter(x[1] for x in rows)),"by_type":dict(Counter(x[2] for x in rows)),"invalid_count":len(bad)}
        report_dir = BASE / "artifacts" / "reports"; report_dir.mkdir(parents=True, exist_ok=True)
        (report_dir / "link_audit.json").write_text(json.dumps(counts, indent=2), encoding="utf-8")
        self.assertEqual(bad, [])
        c.close()

if __name__ == "__main__": unittest.main()
