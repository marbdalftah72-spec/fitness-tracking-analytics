import unittest

from fitness_analytics import utils, validation
from fitness_analytics.errors import ValidationError


class TestUtils(unittest.TestCase):
    def test_bmi(self):
        self.assertAlmostEqual(utils.bmi(70, 175), 22.857, places=2)

    def test_bmi_categories(self):
        self.assertEqual(utils.bmi_category(17), "underweight")
        self.assertEqual(utils.bmi_category(22), "normal")
        self.assertEqual(utils.bmi_category(27), "overweight")
        self.assertEqual(utils.bmi_category(32), "obese")

    def test_bmr_male_female(self):
        self.assertGreater(utils.bmr(80, 180, 30, "male"),
                           utils.bmr(80, 180, 30, "female"))

    def test_tdee_scales_with_activity(self):
        self.assertLess(utils.tdee(70, 175, 30, "male", "sedentary"),
                        utils.tdee(70, 175, 30, "male", "athlete"))

    def test_tdee_bad_activity(self):
        with self.assertRaises(ValidationError):
            utils.tdee(70, 175, 30, "male", "extreme")

    def test_max_heart_rate(self):
        self.assertAlmostEqual(utils.max_heart_rate(30), 187.0)

    def test_pace_and_speed(self):
        self.assertEqual(utils.pace_min_per_km(30, 5), 6.0)
        self.assertEqual(utils.speed_kmh(30, 5), 10.0)
        self.assertIsNone(utils.pace_min_per_km(30, 0))

    def test_estimate_calories(self):
        self.assertAlmostEqual(utils.estimate_calories(10, 70, 60), 700.0)

    def test_date_range(self):
        days = utils.date_range("2026-01-01", "2026-01-03")
        self.assertEqual(len(days), 3)
        with self.assertRaises(ValidationError):
            utils.date_range("2026-01-03", "2026-01-01")

    def test_week_key(self):
        self.assertRegex(utils.week_key("2026-01-01"), r"^\d{4}-W\d{2}$")

    def test_statistics(self):
        self.assertEqual(utils.mean([1, 2, 3]), 2.0)
        self.assertEqual(utils.mean([]), 0.0)
        self.assertEqual(utils.median([1, 3, 2]), 2)
        self.assertEqual(utils.percentile([0, 10], 50), 5.0)
        self.assertEqual(utils.percentile([], 90), 0.0)

    def test_linear_trend(self):
        slope, intercept = utils.linear_trend([0, 1, 2], [1, 3, 5])
        self.assertAlmostEqual(slope, 2.0)
        self.assertAlmostEqual(intercept, 1.0)
        self.assertEqual(utils.linear_trend([1], [5]), (0.0, 5))

    def test_correlation(self):
        self.assertAlmostEqual(utils.correlation([1, 2, 3], [2, 4, 6]), 1.0)
        self.assertAlmostEqual(utils.correlation([1, 2, 3], [6, 4, 2]), -1.0)
        self.assertEqual(utils.correlation([1], [1]), 0.0)

    def test_moving_average(self):
        self.assertEqual(utils.moving_average([2, 4, 6], 2), [2.0, 3.0, 5.0])
        with self.assertRaises(ValidationError):
            utils.moving_average([1], 0)

    def test_clamp(self):
        self.assertEqual(utils.clamp(15, 0, 10), 10)
        self.assertEqual(utils.clamp(-1, 0, 10), 0)


class TestValidation(unittest.TestCase):
    def test_require_id(self):
        self.assertEqual(validation.require_id(" u1 "), "u1")
        for bad in ("", "has space", "-lead", 42, None):
            with self.assertRaises(ValidationError):
                validation.require_id(bad)

    def test_require_text(self):
        self.assertEqual(validation.require_text(" Alex "), "Alex")
        with self.assertRaises(ValidationError):
            validation.require_text("   ")
        with self.assertRaises(ValidationError):
            validation.require_text("x" * 200)

    def test_require_number(self):
        self.assertEqual(validation.require_number(3, "x", 0, 10), 3.0)
        for bad in ("3", True, float("inf"), -1, 11):
            with self.assertRaises(ValidationError):
                validation.require_number(bad, "x", 0, 10)

    def test_require_int(self):
        self.assertEqual(validation.require_int(4.0, "x"), 4)
        with self.assertRaises(ValidationError):
            validation.require_int(4.5, "x")

    def test_parse_date(self):
        self.assertEqual(validation.parse_date("2026-02-03").isoformat(), "2026-02-03")
        with self.assertRaises(ValidationError):
            validation.parse_date("03/02/2026")

    def test_user_fields(self):
        self.assertEqual(validation.validate_user_fields(30, "female", 170, 65),
                         (30, "female", 170.0, 65.0))
        with self.assertRaises(ValidationError):
            validation.validate_user_fields(2, "female", 170, 65)
        with self.assertRaises(ValidationError):
            validation.validate_user_fields(30, "x", 170, 65)

    def test_workout_and_goal_kinds(self):
        self.assertEqual(validation.validate_workout_type("running"), "running")
        with self.assertRaises(ValidationError):
            validation.validate_workout_type("boxing")
        self.assertEqual(validation.validate_goal_kind("steps"), "steps")
        with self.assertRaises(ValidationError):
            validation.validate_goal_kind("luck")

    def test_quality(self):
        self.assertEqual(validation.validate_quality(5), 5)
        with self.assertRaises(ValidationError):
            validation.validate_quality(6)


if __name__ == "__main__":
    unittest.main()
