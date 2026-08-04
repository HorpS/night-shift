import unittest

from shift_schedule import build_schedule, online_groups


class ScheduleTests(unittest.TestCase):
    def test_correct_coverage_count(self):
        for people in range(2, 6):
            expected = 1 if people <= 3 else 2
            self.assertTrue(all(len(group) == expected for group in online_groups(people)))

    def test_everyone_works_equally(self):
        for people in range(2, 6):
            groups = online_groups(people)
            counts = [sum(person in group for group in groups) for person in range(1, people + 1)]
            self.assertEqual(len(set(counts)), 1)

    def test_four_people_example(self):
        text = build_schedule(4, "00:30")
        self.assertIn("00:30 – 05:30    Person 1 + Person 2", text)
        self.assertIn("05:30 – 10:30    Person 3 + Person 4", text)
        self.assertIn("Online      5h", text)

    def test_overnight_has_no_day_suffix(self):
        text = build_schedule(2, "22:30")
        self.assertIn("Shift       22:30 → 10:30", text)
        self.assertNotIn("(+1d)", text)
        self.assertIn("Online      6h", text)

    def test_old_coverage_sentence_is_removed(self):
        text = build_schedule(4, "22:30")
        self.assertNotIn("Coverage is continuous", text)

    def test_rejects_unsupported_people_count(self):
        with self.assertRaises(ValueError):
            build_schedule(6, "22:00")


if __name__ == "__main__":
    unittest.main()
