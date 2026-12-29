import importlib.util
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "apply_spab_bhopal_integrated_dual_2026",
    BASE / "pipeline" / "apply_spab_bhopal_integrated_dual_2026.py",
)
IMPORTER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(IMPORTER)


class SpabIntegratedDualCurriculumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(IMPORTER.MANIFEST.read_text(encoding="utf-8"))
        cls.bplan = json.loads((BASE / "data" / "curated" / "spab_bhopal_bplan_2026.json").read_text(encoding="utf-8"))
        cls.murp = json.loads((BASE / "data" / "curated" / "spab_bhopal_murp_2026.json").read_text(encoding="utf-8"))

    def test_eighty_options_keep_ten_term_choices_and_credit_totals(self):
        IMPORTER.validate(self.manifest)
        programme = self.manifest["programme"]
        courses = self.manifest["courses"]
        self.assertEqual(len(courses), 80)
        self.assertEqual([term["sequence"] for term in programme["semesters"]], list(range(1, 11)))
        self.assertEqual(programme["programme_total_credits"], 200)
        self.assertEqual([option["cumulative_credits"] for option in programme["exit_options"]], [40, 80, 120, 160, 200])
        self.assertIn("URP stream", programme["major_rule"])
        self.assertTrue(all(course.get("guide") for course in courses))

    def test_integrated_course_set_is_distinct_and_preserves_source_choices(self):
        integrated = {course["code"]: course for course in self.manifest["courses"]}
        bplan = {course["code"]: course for course in self.bplan["courses"]}
        murp = {course["code"]: course for course in self.murp["courses"]}
        self.assertEqual(
            {course["code"] for course in self.manifest["courses"] if course["semester"] <= 6},
            {course["code"] for course in self.bplan["courses"] if course["semester"] <= 6},
        )
        self.assertEqual(integrated["BPLN1701R"]["credits"], "10")
        self.assertEqual(integrated["BPLN1701P"]["credits"], "10")
        self.assertEqual(integrated["BPLN1701R"]["group"], "BPLN1701")
        self.assertEqual(integrated["BPLN1701P"]["group"], "BPLN1701")
        for code in ("MPUR2201", "MPUR2301", "MPUR2401"):
            self.assertEqual((integrated[code]["title"], integrated[code]["credits"]), (murp[code]["title"], murp[code]["credits"]))
        self.assertNotEqual(integrated["BPLN1701R"]["credits"], bplan["BPLN1701R"]["credits"])
        self.assertEqual(self.manifest["source"]["document_date"], "April 2025")
        self.assertIn("2026 onwards", self.manifest["source"]["department_file_label"])
        self.assertIn("URP stream only", self.manifest["source"]["notes"])

    def test_import_is_repeatable_and_preserves_personal_records(self):
        with tempfile.TemporaryDirectory(prefix="nagarlens-integrated-import-test-") as directory:
            database = Path(directory) / "knowledge.sqlite"
            # The live catalogue already contains the integrated programme, so use the
            # preserved pre-import snapshot to exercise both first import and re-import.
            snapshots = sorted((BASE / "data" / "backups").glob(
                "knowledge-before-spab-integrated-dual-2026-*.sqlite3"
            ))
            self.assertTrue(snapshots, "The preserved pre-import catalogue snapshot is required.")
            source = sqlite3.connect(snapshots[0])
            target = sqlite3.connect(database)
            try:
                source.backup(target)
            finally:
                target.close()
                source.close()

            with closing(sqlite3.connect(database)) as connection:
                favourites = connection.execute("SELECT COUNT(*) FROM user_favourites").fetchone()[0]
                original_bplan = connection.execute("SELECT COUNT(*) FROM courses WHERE programme_id=?",
                                                     (self.bplan["programme"]["programme_id"],)).fetchone()[0]
                original_murp = connection.execute("SELECT COUNT(*) FROM courses WHERE programme_id=?",
                                                    (self.murp["programme"]["programme_id"],)).fetchone()[0]

            first = IMPORTER.apply(database, create_backup=False)
            second = IMPORTER.apply(database, create_backup=False)
            programme_id = self.manifest["programme"]["programme_id"]
            with closing(sqlite3.connect(database)) as connection:
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM courses WHERE programme_id=?", (programme_id,)).fetchone()[0], 80)
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM semesters WHERE programme_id=?", (programme_id,)).fetchone()[0], 10)
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM user_favourites").fetchone()[0], favourites)
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM courses WHERE programme_id=?",
                                                     (self.bplan["programme"]["programme_id"],)).fetchone()[0], original_bplan)
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM courses WHERE programme_id=?",
                                                     (self.murp["programme"]["programme_id"],)).fetchone()[0], original_murp)
                self.assertEqual(connection.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                self.assertEqual(connection.execute("PRAGMA foreign_key_check").fetchall(), [])

            self.assertEqual(first["courses_added"], 80)
            self.assertEqual(first["semesters_added"], 10)
            self.assertEqual(second["courses_added"], 0)
            self.assertEqual(second["semesters_added"], 0)
            self.assertEqual(second["overlap_candidates_added"], 0)

    def test_curriculum_course_table_uses_semester_order(self):
        app = (BASE / "frontend" / "app.js").read_text(encoding="utf-8")
        self.assertIn("const orderedRows=[...rows].sort((a,b)=>termNumber(a)-termNumber(b)", app)
        self.assertIn("const courseRows=orderedRows.map(course=>", app)
        self.assertIn("course.attrs.selection_group", app)
        self.assertIn("listed course/option rows'+choiceSummary", app)


if __name__ == "__main__":
    unittest.main()
