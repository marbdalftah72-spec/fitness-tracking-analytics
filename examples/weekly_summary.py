"""Seed one week of activity and print a compact, readable summary.

Run from the repository root:

    python3 examples/weekly_summary.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fitness_analytics import FitnessAPI


def build_week():
    """Return a FitnessAPI seeded with seven deterministic days."""
    api = FitnessAPI()
    api.create_user("u1", "Alex", 30, "female", 170, 65)
    for day in range(1, 8):
        date = f"2026-01-{day:02d}"
        api.log_workout("u1", date, "running", 30 + day, distance_km=5,
                        calories=300 + day * 5, avg_heart_rate=145)
        api.log_meal("u1", date, "Lunch", 650, protein_g=45, carbs_g=70,
                     fat_g=20, water_ml=800)
        api.log_sleep("u1", date, 7.5, quality=4)
        api.log_body_metric("u1", date, 65 - day * 0.1, steps=9000)
    api.add_goal("u1", "distance_km", 100)
    return api


def weekly_summary(api=None):
    """Return the headline numbers for the seeded week as a dict."""
    api = api or build_week()
    summary = api.summary("u1")
    return {
        "workout_sessions": summary["workouts"]["count"],
        "workout_minutes": summary["workouts"]["minutes"],
        "distance_km": summary["workouts"]["distance_km"],
        "avg_sleep_hours": summary["sleep"]["avg_hours"],
        "consistency_score": summary["analytics"]["consistency_score"],
        "recommendations": [tip["message"] for tip in api.recommendations("u1")],
    }


def main():
    result = weekly_summary()
    print("Weekly summary")
    print(f"- Workout sessions: {result['workout_sessions']}")
    print(f"- Workout minutes: {result['workout_minutes']}")
    print(f"- Distance (km): {result['distance_km']}")
    print(f"- Average sleep (hours): {result['avg_sleep_hours']}")
    print(f"- Consistency score: {result['consistency_score']}")
    print("Recommendations:")
    for tip in result["recommendations"]:
        print(f"- {tip}")


if __name__ == "__main__":
    main()
