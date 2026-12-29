import json
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


class SpabBplanCurriculumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((BASE / "data" / "curated" / "spab_bhopal_bplan_2026.json").read_text(encoding="utf-8"))
        cls.js = (BASE / "frontend" / "app.js").read_text(encoding="utf-8")
        cls.css = (BASE / "frontend" / "app.css").read_text(encoding="utf-8")
        cls.server = (BASE / "backend" / "server.py").read_text(encoding="utf-8")
        cls.importer = (BASE / "pipeline" / "apply_spab_bhopal_curriculum_2026.py").read_text(encoding="utf-8")

    def test_curriculum_has_complete_ordered_semesters_and_unique_courses(self):
        programme = self.manifest["programme"]
        courses = self.manifest["courses"]
        terms = programme["semesters"]
        self.assertEqual(len(courses), 62)
        self.assertEqual(len({course["code"] for course in courses}), 62)
        self.assertEqual([term["sequence"] for term in terms], list(range(1, 9)))
        self.assertTrue(all(term["source_page"] and term["focus"] for term in terms))
        self.assertTrue(all(course["semester"] in range(1, 9) and course["credits"] for course in courses))

    def test_studio_sequence_and_curriculum_choices_are_source_described(self):
        courses = self.manifest["courses"]
        studios = [course for course in courses if course.get("studio")]
        self.assertEqual(len(studios), 6)
        self.assertTrue(all(course.get("description") and course.get("detail_page") for course in studios))
        self.assertEqual(len([course for course in courses if course.get("group") == "BPLN1701"]), 2)
        self.assertEqual(len([course for course in courses if course.get("group") == "BPLN1801"]), 2)
        self.assertTrue(all(course.get("selection") for course in courses if course.get("group")))
        extra = next(course for course in courses if course["code"] == "BPLN1107")
        self.assertEqual(extra["credits"], "3*")
        self.assertFalse(extra["counts_in_semester_total"])

    def test_source_vintage_and_import_paths_are_clearly_recorded(self):
        source = self.manifest["source"]
        self.assertEqual(source["department_file_label"], "B.Plan 2026 onwards.pdf")
        self.assertIn("55th meeting", source["approved_by"])
        self.assertIn("2018 Senate-approved", source["notes"])
        self.assertTrue((BASE / source["local_copy"]).is_file())
        self.assertIn("backup(", self.importer)
        self.assertIn("field_provenance", self.importer)
        self.assertIn("enrichment_course_domains", self.importer)
        self.assertIn("recommended_reading_guide", self.importer)

    def test_school_profile_renders_journey_course_details_and_term_labels(self):
        self.assertIn("curriculum-journey-grid", self.js)
        self.assertIn("semester_label_original", self.js)
        self.assertIn('detailBtn("course",course.course_id,"Course profile")', self.js)
        self.assertIn('data-action="learning-guide"', self.js)
        self.assertIn("curriculum-journey-grid", self.css)
        self.assertIn("sem.semester_sequence_num", self.server)


if __name__ == "__main__":
    unittest.main()
