import json
import os
import tempfile
import unittest

from fitness_analytics import FitnessAPI
from fitness_analytics.errors import DuplicateError, NotFoundError, ValidationError


def seeded():
    api = FitnessAPI()
    api.create_user("u1", "Alex", 30, "female", 170, 65)
    for day in range(1, 8):
        date = f"2026-01-{day:02d}"
        api.log_workout("u1", date, "running", 30, distance_km=5, calories=320,
                        avg_heart_rate=150)
        api.log_meal("u1", date, "Lunch", 650, protein_g=45, carbs_g=70,
                     fat_g=20, water_ml=800)
        api.log_sleep("u1", date, 7.5, quality=4)
        api.log_body_metric("u1", date, 65 - day * 0.1, steps=9000, body_fat_pct=20)
    return api


class TestUsers(unittest.TestCase):
    def test_create_and_get(self):
        api = FitnessAPI()
        user = api.create_user("u1", "Alex", 30, "female", 170, 65)
        self.assertEqual(user["name"], "Alex")
        self.assertEqual(api.get_user("u1")["id"], "u1")
        self.assertEqual(len(api.list_users()), 1)

    def test_duplicate_user(self):
        api = seeded()
        with self.assertRaises(DuplicateError):
            api.create_user("u1", "Other", 40, "male", 180, 80)

    def test_unknown_user(self):
        with self.assertRaises(NotFoundError):
            FitnessAPI().get_user("ghost")

    def test_invalid_user_fields(self):
        api = FitnessAPI()
        with self.assertRaises(ValidationError):
            api.create_user("u1", "Alex", 30, "female", 170, 65, "extreme")
        with self.assertRaises(ValidationError):
            api.create_user("bad id", "Alex", 30, "female", 170, 65)

    def test_profile(self):
        profile = seeded().user_profile("u1")
        self.assertIn("bmi", profile)
        self.assertGreater(profile["tdee"], profile["bmr"])
        self.assertIn("protein_g", profile["targets"])

    def test_delete_user_cascades(self):
        api = seeded()
        api.delete_user("u1")
        self.assertEqual(api.list_users(), [])
        self.assertEqual(api.repo.count("workouts"), 0)


class TestLogging(unittest.TestCase):
    def test_workout_calorie_estimate(self):
        api = FitnessAPI()
        api.create_user("u1", "Alex", 30, "female", 170, 65)
        workout = api.log_workout("u1", "2026-01-01", "running", 30)
        self.assertGreater(workout["calories"], 0)

    def test_invalid_workout(self):
        api = seeded()
        with self.assertRaises(ValidationError):
            api.log_workout("u1", "2026-01-01", "boxing", 30)
        with self.assertRaises(ValidationError):
            api.log_workout("u1", "2026-13-01", "running", 30)
        with self.assertRaises(ValidationError):
            api.log_workout("u1", "2026-01-01", "running", 0)

    def test_sleep_stage_validation(self):
        api = seeded()
        with self.assertRaises(ValidationError):
            api.log_sleep("u1", "2026-01-08", 6, deep_hours=4, rem_hours=4)

    def test_body_metric_syncs_weight(self):
        api = seeded()
        self.assertAlmostEqual(api.get_user("u1")["weight_kg"], 64.3)

    def test_heart_rate_and_goal(self):
        api = seeded()
        api.log_heart_rate("u1", "2026-01-01", 58)
        goal = api.add_goal("u1", "distance_km", 30)
        self.assertEqual(goal["kind"], "distance_km")
        with self.assertRaises(ValidationError):
            api.add_goal("u1", "luck", 1)


class TestSummary(unittest.TestCase):
    def setUp(self):
        self.api = seeded()
        self.summary = self.api.summary("u1")

    def test_workout_totals(self):
        self.assertEqual(self.summary["workouts"]["count"], 7)
        self.assertEqual(self.summary["workouts"]["distance_km"], 35.0)
        self.assertEqual(self.summary["workouts"]["by_type"]["running"]["count"], 7)

    def test_personal_records(self):
        records = self.summary["workouts"]["personal_records"]
        self.assertEqual(records["farthest_km"], 5)
        self.assertEqual(records["best_pace_min_per_km"], 6.0)

    def test_nutrition(self):
        self.assertEqual(self.summary["nutrition"]["avg_daily"]["protein_g"], 45.0)
        self.assertIn("balance", self.summary["nutrition"]["energy_balance"])

    def test_sleep(self):
        self.assertEqual(self.summary["sleep"]["nights"], 7)
        self.assertEqual(self.summary["sleep"]["avg_hours"], 7.5)
        self.assertEqual(self.summary["sleep"]["sleep_debt_hours"], 3.5)

    def test_body_and_heart(self):
        self.assertEqual(self.summary["body"]["total_steps"], 63000)
        self.assertIn("zones", self.summary["heart"])
        self.assertGreater(self.summary["heart"]["training_load"], 0)

    def test_achievements_and_streak(self):
        ach = self.summary["achievements"]
        self.assertEqual(ach["longest_streak"], 7)
        earned = {b["id"] for b in ach["earned"]}
        self.assertIn("week_streak", earned)
        self.assertIn("first_workout", earned)

    def test_goals_evaluated(self):
        self.api.add_goal("u1", "distance_km", 35)
        goals = self.api.summary("u1")["goals"]
        self.assertTrue(goals[0]["achieved"])
        self.assertEqual(goals[0]["progress_pct"], 100.0)

    def test_analytics_present(self):
        analytics = self.summary["analytics"]
        self.assertIn("weekly_rollup", analytics)
        self.assertEqual(analytics["consistency_score"], 100.0)
        self.assertIn("sleep_vs_workout_minutes", analytics["correlations"])

    def test_recommendations(self):
        tips = self.api.recommendations("u1")
        self.assertTrue(tips)
        self.assertIn("priority", tips[0])

    def test_empty_user_summary(self):
        api = FitnessAPI()
        api.create_user("u2", "Sam", 25, "male", 180, 80)
        summary = api.summary("u2")
        self.assertEqual(summary["workouts"]["count"], 0)
        self.assertEqual(summary["sleep"]["nights"], 0)
        self.assertEqual(api.recommendations("u2")[0]["area"], "activity")


class TestPersistenceImportExport(unittest.TestCase):
    def test_json_file_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "data.json")
            api = FitnessAPI(db_path=path)
            api.create_user("u1", "Alex", 30, "female", 170, 65)
            api.log_workout("u1", "2026-01-01", "yoga", 45)
            reloaded = FitnessAPI(db_path=path)
            self.assertEqual(len(reloaded.list_workouts("u1")), 1)

    def test_export_import_json(self):
        api = seeded()
        text = api.export_json()
        other = FitnessAPI()
        counts = other.import_json(text)
        self.assertEqual(counts["workouts"], 7)
        self.assertEqual(json.loads(text)["users"][0]["id"], "u1")

    def test_import_bad_json(self):
        from fitness_analytics.errors import ImportExportError
        with self.assertRaises(ImportExportError):
            FitnessAPI().import_json("{nope")

    def test_workout_csv_roundtrip(self):
        api = seeded()
        csv_text = api.export_workouts_csv("u1")
        other = FitnessAPI()
        other.create_user("u9", "Jo", 28, "other", 165, 60)
        ids = other.import_workouts_csv("u9", csv_text)
        self.assertEqual(len(ids), 7)
        self.assertEqual(other.summary("u9")["workouts"]["distance_km"], 35.0)

    def test_bad_csv(self):
        from fitness_analytics.errors import ImportExportError
        api = seeded()
        with self.assertRaises(ImportExportError):
            api.import_workouts_csv("u1", "a,b\n1,2\n")


if __name__ == "__main__":
    unittest.main()
