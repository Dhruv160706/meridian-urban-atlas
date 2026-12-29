import json
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


class SpabMurpCurriculumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((BASE / "data" / "curated" / "spab_bhopal_murp_2026.json").read_text(encoding="utf-8"))
        cls.pdf = BASE / cls.manifest["source"]["local_copy"]
        cls.app = (BASE / "frontend" / "app.js").read_text(encoding="utf-8")
        cls.importer = (BASE / "pipeline" / "apply_spab_bhopal_murp_2026.py").read_text(encoding="utf-8")

    def test_official_vintage_and_local_pdf_are_preserved(self):
        source = self.manifest["source"]
        self.assertEqual(source["department_file_label"], "MURP 2026_Batch onwards.pdf")
        self.assertIn("55th meeting", source["approved_by"])
        self.assertIn("3 February 2025", source["notes"])
        self.assertTrue(self.pdf.is_file())
        self.assertEqual(len(self.manifest["programme"]["semesters"]), 4)

    def test_37_course_options_preserve_selection_rules_and_80_credit_totals(self):
        courses = self.manifest["courses"]
        self.assertEqual(len(courses), 37)
        self.assertEqual(len({course["code"] for course in courses}), 37)
        programme = self.manifest["programme"]
        self.assertEqual(programme["semester_total_credits"] * len(programme["semesters"]), 80)
        expected_groups = {"MPUR2205": 3, "MPUR2306": 3, "MPUR2307": 2, "MPUR2404": 3, "MPUR2405": 4}
        groups = {}
        for course in courses:
            if course.get("group"):
                groups[course["group"]] = groups.get(course["group"], 0) + 1
                self.assertTrue(course.get("selection"))
        self.assertEqual(groups, expected_groups)
        self.assertEqual(sum(bool(course.get("studio")) for course in courses), 3)

    def test_specialisation_credit_ambiguity_is_explicit_not_reconciled(self):
        source = self.manifest["source"]["notes"]
        programme = self.manifest["programme"]
        self.assertIn("21-credit thesis", source)
        self.assertIn("12-credit thesis course", source)
        self.assertIn("JAAP PG 2026 brochure", source)
        self.assertIn("25 credits each", source)
        self.assertIn("needs confirmation", programme["major_rule"])
        self.assertTrue(programme["credit_conflict_note"].startswith("Credit cross-check:"))
        self.assertEqual(len(programme["major_specialisations"]), 4)

    def test_profiles_are_scoped_by_programme_and_reading_guides_are_course_specific(self):
        self.assertIn('filter(course=>course.programme_id===programme.programme_id)', self.app)
        self.assertIn('renderCurriculumProgramme(d,programme)', self.app)
        self.assertIn('curriculum-programme-select', self.app)
        self.assertIn('curriculum_credit_conflict_note', self.app)
        self.assertIn('recommended_reading_guide', self.importer)
        self.assertIn('field_provenance', self.importer)


if __name__ == "__main__":
    unittest.main()
