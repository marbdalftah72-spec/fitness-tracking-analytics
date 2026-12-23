"""Tests for the additive weekly-summary example."""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = importlib.util.spec_from_file_location(
    "weekly_summary", os.path.join(ROOT, "examples", "weekly_summary.py"))
weekly_summary = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(weekly_summary)


class WeeklySummaryExampleTests(unittest.TestCase):
    def test_seeded_week_totals(self):
        result = weekly_summary.weekly_summary()
        self.assertEqual(result["workout_sessions"], 7)
        self.assertEqual(result["workout_minutes"], 238.0)
        self.assertEqual(result["distance_km"], 35.0)
        self.assertEqual(result["avg_sleep_hours"], 7.5)

    def test_recommendations_are_text(self):
        result = weekly_summary.weekly_summary()
        self.assertIsInstance(result["recommendations"], list)
        self.assertTrue(all(isinstance(tip, str) for tip in result["recommendations"]))


if __name__ == "__main__":
    unittest.main()
