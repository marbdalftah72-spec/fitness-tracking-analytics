import io
import json
import os
import tempfile
import unittest

from fitness_analytics.cli import main


class TestCLI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.tmp.name, "data.json")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args):
        out = io.StringIO()
        code = main(["--db", self.db, *args], out=out)
        return code, out.getvalue()

    def seed(self):
        code, _ = self.run_cli("add-user", "--id", "u1", "--name", "Alex",
                               "--age", "30", "--sex", "female",
                               "--height-cm", "170", "--weight-kg", "65")
        self.assertEqual(code, 0)

    def test_add_user_and_list(self):
        self.seed()
        code, text = self.run_cli("users")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(text)[0]["id"], "u1")

    def test_full_flow(self):
        self.seed()
        for args in [
            ("add-workout", "--user", "u1", "--date", "2026-01-01",
             "--type", "running", "--minutes", "30", "--distance-km", "5"),
            ("add-meal", "--user", "u1", "--date", "2026-01-01",
             "--name", "Lunch", "--calories", "650", "--protein-g", "45"),
            ("add-sleep", "--user", "u1", "--date", "2026-01-01", "--hours", "7.5"),
            ("add-body", "--user", "u1", "--date", "2026-01-01",
             "--weight-kg", "64.8", "--steps", "9000"),
            ("add-goal", "--user", "u1", "--kind", "distance_km", "--target", "100"),
        ]:
            code, _ = self.run_cli(*args)
            self.assertEqual(code, 0, args)
        code, text = self.run_cli("summary", "--user", "u1")
        self.assertEqual(json.loads(text)["workouts"]["count"], 1)
        code, text = self.run_cli("report", "--user", "u1", "--format", "markdown")
        self.assertIn("# Fitness", text)
        code, text = self.run_cli("achievements", "--user", "u1")
        self.assertIn("earned", json.loads(text))
        code, text = self.run_cli("recommendations", "--user", "u1")
        self.assertTrue(json.loads(text))
        code, text = self.run_cli("export", "--user", "u1")
        self.assertIn("date,type,minutes", text)

    def test_error_exit_code(self):
        code, _ = self.run_cli("summary", "--user", "ghost")
        self.assertEqual(code, 1)

    def test_profile_and_workouts(self):
        self.seed()
        code, text = self.run_cli("profile", "--user", "u1")
        self.assertIn("bmi", json.loads(text))
        code, text = self.run_cli("workouts", "--user", "u1")
        self.assertEqual(json.loads(text), [])


if __name__ == "__main__":
    unittest.main()
