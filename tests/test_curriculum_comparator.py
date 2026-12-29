import os
import sqlite3
import unittest
from pathlib import Path
from common import get

BASE = Path(__file__).resolve().parents[1]
DB = Path(os.environ.get("PLANNING_KNOWLEDGE_DB", str(BASE / "data" / "knowledge.sqlite")))

class CurriculumComparatorTests(unittest.TestCase):
    def test_three_pairs_and_four_school_comparison_with_missing_semesters(self):
        schools = get("/api/universities")["items"]
        courses = get("/api/courses")["items"]
        active = [x for x in schools if x["course_count"] > 0]
        self.assertGreaterEqual(len(active), 4)
        ids = [x["university_id"] for x in active[:4]]
        for i in range(3):
            pair = [ids[i], ids[i+1]]
            comparable = [x for x in courses if x["university_id"] in pair]
            self.assertGreater(len(comparable), 0)
            result = get("/api/overlaps", {"universities": ",".join(pair)})
            self.assertIn("items", result)
        many = [x for x in courses if x["university_id"] in ids]
        self.assertGreaterEqual(len(set(x["university_id"] for x in many)), 4)
        with_period = [x for x in courses if x["semester_id"]]
        without_period = [x for x in courses if not x["semester_id"]]
        self.assertTrue(with_period)
        self.assertTrue(without_period)
        self.assertTrue(any(x.get("semester_label") == "Year 1 · Semester 1" for x in with_period))
        c = sqlite3.connect(DB)
        semester_count = c.execute("SELECT COUNT(*) FROM semesters").fetchone()[0]
        self.assertGreater(semester_count, 0)
        self.assertEqual(semester_count, len({x["semester_id"] for x in with_period}))
        c.close()

if __name__ == "__main__": unittest.main()
