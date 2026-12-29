import os
import sqlite3
import unittest
import uuid
from pathlib import Path

from pipeline import run_pipeline as rp


class PipelinePreservationTests(unittest.TestCase):
    def test_refresh_snapshot_keeps_personal_atlas_and_dataset_edits(self):
        root = Path(os.environ.get("PLANNING_TEST_WORKDIR", Path(__file__).parent))
        old_path = root / ("preserve-old-" + uuid.uuid4().hex + ".sqlite")
        snapshot = root / ("preserve-copy-" + uuid.uuid4().hex + ".sqlite")
        new_path = root / ("preserve-new-" + uuid.uuid4().hex + ".sqlite")
        old = None
        new = None
        try:
            old = sqlite3.connect(old_path)
            old.row_factory = sqlite3.Row
            old.executescript(rp.SCHEMA)
            rp.ensure_extensions(old, rp.BASE)
            rp.ensure_atlas(old, rp.BASE)
            old.execute("INSERT INTO datasets(dataset_id,title_original,title_normalised,origin,is_soft_deleted) VALUES(?,?,?,?,0)",
                        ("source-fixture", "Original title", "original title", "source"))
            old.execute("INSERT INTO datasets(dataset_id,title_original,title_normalised,origin,is_soft_deleted) VALUES(?,?,?,?,0)",
                        ("user-fixture", "Personal dataset", "personal dataset", "user"))
            old.execute("INSERT INTO universities(university_id,name_original,name_normalised,country_original,source_status_original,origin,is_soft_deleted) VALUES(?,?,?,?,?,?,0)",
                        ("curated-school-fixture","Curated Planning School","curated planning school","Example country","Partly verified","official_source_curation"))
            old.execute("INSERT INTO programmes(programme_id,university_id,programme_name_original,programme_name_normalised,semester_data_available,is_soft_deleted) VALUES(?,?,?,?,1,0)",
                        ("curated-programme-fixture","curated-school-fixture","Planning degree","planning degree"))
            old.execute("INSERT INTO semesters VALUES(?,?,?,?)",("curated-term-fixture","curated-programme-fixture","Year 1 · Semester 1",1))
            old.execute("INSERT INTO courses(course_id,programme_id,semester_id,university_id,course_title_original,course_title_normalised,course_type_original,additional_verified_attributes_json,is_soft_deleted) VALUES(?,?,?,?,?,?,?,?,0)",
                        ("curated-course-fixture","curated-programme-fixture","curated-term-fixture","curated-school-fixture","Planning studio","planning studio","Core",'{}'))
            old.execute("INSERT INTO resource_links VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                        ("curated-source-fixture","university","curated-school-fixture","https://example.org/planning","https://example.org/planning","Official programme page","official_source_curation","200","OK","https://example.org/planning","2026-11-01T00:00:00Z"))
            old.execute("INSERT INTO user_favourites VALUES(?,?,?,?)",("dataset","user-fixture","Personal dataset","2026-11-01"))
            old.execute("INSERT INTO user_collections VALUES(?,?,?,?,?,?)",("collection-fixture","Saved planning set","Notes","[]","2026-11-01","2026-11-01"))
            old.execute("INSERT INTO user_collection_items VALUES(?,?,?,?,?)",("collection-fixture","dataset","user-fixture","Personal dataset","2026-11-01"))
            old.execute("UPDATE atlas_projects SET status='Stalled' WHERE project_id='mumbai-coastal-road-south'")
            old.execute("INSERT INTO atlas_field_history VALUES(?,?,?,?,?,?,?,?,?,?,?)",("history-fixture","project","mumbai-coastal-road-south","status","Status Unclear","Stalled","2026-11-01",None,"https://example.org/status","Single-Source","Fixture evidence"))
            old.execute("INSERT INTO edit_history_log VALUES(?,?,?,?,?,?,?,?,?)",("edit-fixture","dataset","source-fixture","title_original","Original title","Edited title","2026-11-01","Verified from source","test"))
            source_id=old.execute("SELECT source_id FROM planning_sources ORDER BY source_id LIMIT 1").fetchone()[0]
            old.execute("UPDATE planning_sources SET verification_status='Verified',review_notes='Reviewed fixture' WHERE source_id=?",(source_id,))
            old.commit()
            self.assertTrue(rp.snapshot_database(old_path,snapshot))
            old.close()

            new=sqlite3.connect(new_path)
            new.row_factory=sqlite3.Row
            new.executescript(rp.SCHEMA)
            new.execute("INSERT INTO datasets(dataset_id,title_original,title_normalised,origin,is_soft_deleted) VALUES(?,?,?,?,0)",
                        ("source-fixture", "Original title", "original title", "source"))
            rp.merge_preserved_data(new,snapshot)

            self.assertEqual(new.execute("SELECT label FROM user_favourites WHERE entity_id='user-fixture'").fetchone()[0],"Personal dataset")
            self.assertEqual(new.execute("SELECT COUNT(*) FROM user_collection_items WHERE collection_id='collection-fixture'").fetchone()[0],1)
            self.assertEqual(new.execute("SELECT title_original FROM datasets WHERE dataset_id='user-fixture'").fetchone()[0],"Personal dataset")
            self.assertEqual(new.execute("SELECT title_original FROM datasets WHERE dataset_id='source-fixture'").fetchone()[0],"Edited title")
            self.assertEqual(new.execute("SELECT source_status_original FROM universities WHERE university_id='curated-school-fixture'").fetchone()[0],"Partly verified")
            self.assertEqual(new.execute("SELECT programme_name_original FROM programmes WHERE programme_id='curated-programme-fixture'").fetchone()[0],"Planning degree")
            self.assertEqual(new.execute("SELECT semester_label_original FROM semesters WHERE semester_id='curated-term-fixture'").fetchone()[0],"Year 1 · Semester 1")
            self.assertEqual(new.execute("SELECT course_title_original FROM courses WHERE course_id='curated-course-fixture'").fetchone()[0],"Planning studio")
            self.assertEqual(new.execute("SELECT COUNT(*) FROM resource_links WHERE link_id='curated-source-fixture'").fetchone()[0],1)
            self.assertEqual(new.execute("SELECT status FROM atlas_projects WHERE project_id='mumbai-coastal-road-south'").fetchone()[0],"Stalled")
            self.assertEqual(new.execute("SELECT COUNT(*) FROM atlas_field_history WHERE history_id='history-fixture'").fetchone()[0],1)
            self.assertEqual(new.execute("SELECT review_notes FROM planning_sources WHERE source_id=?",(source_id,)).fetchone()[0],"Reviewed fixture")
            self.assertEqual(new.execute("PRAGMA integrity_check").fetchone()[0],"ok")
            new.close()
        finally:
            if old is not None:old.close()
            if new is not None:new.close()
            for path in (old_path,snapshot,new_path):path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
