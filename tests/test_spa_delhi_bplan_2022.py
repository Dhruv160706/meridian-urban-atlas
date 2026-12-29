import importlib.util
import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "apply_spa_delhi_bplan_2022", BASE / "pipeline" / "apply_spa_delhi_bplan_2022.py"
)
IMPORTER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(IMPORTER)


class SpaDelhiBplan2022Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = IMPORTER.load_manifest()

    def test_manifest_preserves_source_terms_choices_and_reading_routes(self):
        IMPORTER.validate(self.manifest)
        programme = self.manifest["programme"]
        self.assertEqual(len(self.manifest["courses"]), 58)
        self.assertEqual(len(programme["semesters"]), 8)
        self.assertEqual(programme["programme_total_credits"], 223)
        self.assertEqual(
            [term["published_credit_total"] for term in programme["semesters"]],
            [30, 30, 30, 30, 28, 28, 25, 22],
        )
        self.assertEqual(len(programme["selection_groups"]), 3)
        self.assertEqual(sum(bool(row.get("studio")) for row in self.manifest["courses"]), 8)
        self.assertIn("revision 2022", self.manifest["source"]["department_file_label"])
        self.assertIn("2022", self.manifest["source"]["document_title"])

    def test_import_updates_the_existing_catalogue_without_replacing_other_programmes(self):
        snapshots = sorted((BASE / "data" / "backups").glob(
            "knowledge-before-spadelhi-learning-phase-*.sqlite3"
        ))
        self.assertTrue(snapshots, "A verified pre-import database snapshot is required.")
        import tempfile

        with tempfile.TemporaryDirectory(prefix="nagarlens-spa-delhi-bplan-test-") as directory:
            database = Path(directory) / "knowledge.sqlite"
            with closing(sqlite3.connect(snapshots[0])) as source, closing(sqlite3.connect(database)) as target:
                source.backup(target)
            programme_id = self.manifest["programme"]["programme_id"]
            with closing(sqlite3.connect(database)) as connection:
                legacy_ids = {
                    row[1]: row[0] for row in connection.execute(
                        "SELECT course_id,course_code_original FROM courses WHERE programme_id=?",
                        (programme_id,),
                    )
                }
                favourites = connection.execute("SELECT COUNT(*) FROM user_favourites").fetchone()[0]
                other_courses = connection.execute(
                    "SELECT COUNT(*) FROM courses WHERE programme_id<>?", (programme_id,)
                ).fetchone()[0]

            first = IMPORTER.apply(database, create_backup=False)
            second = IMPORTER.apply(database, create_backup=False)
            source_id = "file-" + IMPORTER.stable("spa-delhi-bplan-2022", self.manifest["source"]["document_url"])
            expected_provenance = len(self.manifest["courses"]) * 5 + sum(
                bool(course.get("description")) for course in self.manifest["courses"]
            )
            with closing(sqlite3.connect(database)) as connection:
                connection.row_factory = sqlite3.Row
                self.assertEqual(
                    connection.execute("SELECT COUNT(*) FROM courses WHERE programme_id=?", (programme_id,)).fetchone()[0],
                    58,
                )
                self.assertEqual(
                    connection.execute("SELECT COUNT(*) FROM semesters WHERE programme_id=?", (programme_id,)).fetchone()[0],
                    8,
                )
                self.assertEqual(
                    connection.execute("SELECT COUNT(*) FROM field_provenance WHERE file_id=? AND entity_id IN (SELECT course_id FROM courses WHERE programme_id=?)", (source_id, programme_id)).fetchone()[0],
                    expected_provenance,
                )
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM user_favourites").fetchone()[0], favourites)
                self.assertEqual(
                    connection.execute("SELECT COUNT(*) FROM courses WHERE programme_id<>?", (programme_id,)).fetchone()[0],
                    other_courses,
                )
                for old_code, expected_code in IMPORTER.LEGACY_CODES.items():
                    row = connection.execute(
                        "SELECT course_id,course_code_original,additional_verified_attributes_json FROM courses WHERE programme_id=? AND course_code_original=?",
                        (programme_id, expected_code),
                    ).fetchone()
                    self.assertIsNotNone(row)
                    self.assertEqual(row["course_id"], legacy_ids[old_code])
                    self.assertEqual(
                        json.loads(row["additional_verified_attributes_json"])["historical_profile_code"],
                        old_code,
                    )
                self.assertEqual(connection.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                self.assertEqual(connection.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(first["courses_added"], 53)
            self.assertEqual(first["courses_updated"], 5)
            self.assertEqual(first["semesters_added"], 8)
            self.assertEqual(first["provenance_rows_added"], expected_provenance)
            self.assertEqual(second["courses_added"], 0)
            self.assertEqual(second["semesters_added"], 0)
            self.assertEqual(second["provenance_rows_added"], 0)


if __name__ == "__main__":
    unittest.main()
