import unittest
from datetime import date

from fitness_analytics import (achievements, analytics, body, goals, heart,
                               nutrition, recommendations, reporting, sleep,
                               workouts)
from fitness_analytics.errors import ValidationError
from fitness_analytics.models import Meal, SleepRecord, User, Workout
from fitness_analytics.storage import Repository


def user():
    return User(id="u1", name="Alex", age=30, sex="female", height_cm=170, weight_kg=65)


class TestWorkoutsService(unittest.TestCase):
    def test_totals_breakdown_weekly(self):
        items = [Workout("u1", "2026-01-01", "running", 30, 5, 320),
                 Workout("u1", "2026-01-02", "yoga", 45, 0, 120)]
        totals = workouts.workout_totals(items)
        self.assertEqual(totals["minutes"], 75.0)
        self.assertEqual(workouts.type_breakdown(items)["yoga"]["count"], 1)
        self.assertTrue(workouts.weekly_volume(items))
        self.assertEqual(workouts.active_days(items), ["2026-01-01", "2026-01-02"])

    def test_empty_records(self):
        self.assertEqual(workouts.personal_records([]), {})


class TestNutritionService(unittest.TestCase):
    def test_macro_math(self):
        self.assertEqual(nutrition.macro_calories(10, 10, 10), 170.0)
        meals = [Meal("u1", "2026-01-01", "A", 500, 40, 50, 10)]
        totals = nutrition.meal_totals(meals)
        self.assertEqual(totals["count"], 1)
        self.assertGreater(totals["protein_pct"], 0)

    def test_targets_and_balance(self):
        targets = nutrition.nutrition_targets(user())
        self.assertEqual(targets["protein_g"], 104.0)
        balance = nutrition.energy_balance([], [], user())
        self.assertEqual(balance["intake_calories"], 0.0)


class TestSleepBodyHeart(unittest.TestCase):
    def test_sleep_summary(self):
        records = [SleepRecord("u1", "2026-01-01", 6, 2),
                   SleepRecord("u1", "2026-01-02", 8, 5)]
        summary = sleep.sleep_summary(records)
        self.assertEqual(summary["avg_hours"], 7.0)
        self.assertEqual(summary["sleep_debt_hours"], 2.0)
        self.assertEqual(sleep.quality_label(4.8), "excellent")
        self.assertEqual(sleep.quality_label(1.5), "poor")
        self.assertEqual(sleep.sleep_summary([])["nights"], 0)

    def test_body_summary_and_range(self):
        summary = body.body_summary(user(), [])
        self.assertEqual(summary["bmi_category"], "normal")
        healthy = body.healthy_weight_range(170)
        self.assertLess(healthy["min_kg"], healthy["max_kg"])

    def test_heart_zones(self):
        self.assertEqual(heart.zone_for_bpm(90, 30), "below_zone1")
        self.assertEqual(heart.zone_for_bpm(140, 30), "zone3_tempo")
        self.assertEqual(heart.zone_for_bpm(185, 30), "zone5_max")
        ranges = heart.zone_ranges(30)
        self.assertIn("zone2_endurance", ranges)

    def test_zone_distribution_unknown(self):
        dist = heart.zone_distribution([Workout("u1", "2026-01-01", "yoga", 30)], 30)
        self.assertEqual(dist["unknown"], 30.0)


class TestGoalsAchievements(unittest.TestCase):
    def test_goal_progress(self):
        repo = Repository()
        u = user(); repo.add("users", u)
        goal = goals.create_goal(repo, u, "distance_km", 10)
        result = goals.evaluate_goal(goal, u,
                                     [Workout("u1", "2026-01-01", "running", 30, 5)],
                                     [], [], [])
        self.assertEqual(result["progress_pct"], 50.0)
        self.assertFalse(result["achieved"])

    def test_weight_goal(self):
        repo = Repository()
        u = user(); repo.add("users", u)
        goal = goals.create_goal(repo, u, "weight_kg", 70)
        self.assertTrue(goals.evaluate_goal(goal, u, [], [], [], [])["achieved"])

    def test_streaks(self):
        days = ["2026-01-01", "2026-01-02", "2026-01-03", "2026-01-05"]
        self.assertEqual(achievements.longest_streak(days), 3)
        self.assertEqual(achievements.current_streak(days, today=date(2026, 1, 3)), 3)
        self.assertEqual(achievements.current_streak([], today=date(2026, 1, 3)), 0)

    def test_badges(self):
        stats = achievements.build_stats([], [], [], [])
        result = achievements.evaluate_badges(stats)
        self.assertEqual(result["earned_count"], 0)
        self.assertEqual(result["total"], len(achievements.BADGES))


class TestAnalyticsReporting(unittest.TestCase):
    def test_daily_series_and_rollup(self):
        w = [Workout("u1", "2026-01-01", "running", 30, 5, 320)]
        m = [Meal("u1", "2026-01-01", "A", 500, 40)]
        s = [SleepRecord("u1", "2026-01-01", 8, 5)]
        series = analytics.daily_series(w, m, s)
        self.assertEqual(series[0]["sleep_hours"], 8)
        self.assertTrue(analytics.weekly_rollup(w, m, s))
        self.assertEqual(analytics.correlations(w, m, s)["days"], 1)

    def test_trend_and_span(self):
        trend = analytics.trend_report([1, 2, 3, 4])
        self.assertEqual(trend["direction"], "up")
        span = analytics.date_span(["2026-01-01", "2026-01-03"])
        self.assertEqual(span["days"], 3)
        self.assertEqual(analytics.date_span([])["days"], 0)
        self.assertEqual(analytics.consistency_score(["2026-01-01"], 2), 50.0)

    def test_report_formats(self):
        summary = {"workouts": {"count": 3}, "name": "Alex"}
        self.assertIn("workouts.count: 3", reporting.render_report(summary, "text"))
        self.assertIn("| workouts.count | 3 |", reporting.render_report(summary, "markdown"))
        self.assertIn('"count": 3', reporting.render_report(summary, "json"))
        self.assertIn("metric,value", reporting.render_report(summary, "csv"))
        with self.assertRaises(ValidationError):
            reporting.render_report(summary, "xml")

    def test_recommendations_rules(self):
        summary = {"workouts": {"count": 2}, "sleep": {"nights": 3, "avg_hours": 6,
                   "sleep_debt_hours": 6}, "nutrition": {"avg_daily": {"protein_g": 50}},
                   "targets": {"protein_g": 100}, "body": {"bmi_category": "overweight"},
                   "achievements": {"current_streak": 4}}
        tips = recommendations.recommend(summary)
        areas = {t["area"] for t in tips}
        self.assertTrue({"activity", "sleep", "nutrition", "body", "habit"} <= areas)
        self.assertEqual(tips[0]["priority"], "high")


class TestStorage(unittest.TestCase):
    def test_crud_and_errors(self):
        from fitness_analytics.errors import DuplicateError, NotFoundError
        repo = Repository()
        u = user(); repo.add("users", u)
        self.assertEqual(repo.count("users"), 1)
        with self.assertRaises(DuplicateError):
            repo.add("users", user())
        with self.assertRaises(NotFoundError):
            repo.get("users", "ghost")
        repo.remove("users", "u1")
        self.assertEqual(repo.count("users"), 0)

    def test_dict_roundtrip(self):
        repo = Repository()
        repo.add("users", user())
        clone = Repository().from_dict(repo.to_dict())
        self.assertEqual(clone.get("users", "u1").name, "Alex")


if __name__ == "__main__":
    unittest.main()
