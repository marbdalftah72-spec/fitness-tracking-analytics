"""Runnable demo: seeds a week of data and prints a Markdown report."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fitness_analytics import FitnessAPI


def main():
    api = FitnessAPI()
    api.create_user("u1", "Alex", 30, "female", 170, 65)
    for day in range(1, 8):
        date = f"2026-01-{day:02d}"
        api.log_workout("u1", date, "running", 30 + day, distance_km=5,
                        avg_heart_rate=145)
        api.log_meal("u1", date, "Lunch", 650, protein_g=45, carbs_g=70,
                     fat_g=20, water_ml=800)
        api.log_sleep("u1", date, 7.5, quality=4)
        api.log_body_metric("u1", date, 65 - day * 0.1, steps=9000)
    api.add_goal("u1", "distance_km", 100)
    print(api.report("u1", fmt="markdown"))
    print("Recommendations:")
    for tip in api.recommendations("u1"):
        print(f"- [{tip['priority']}] {tip['message']}")


if __name__ == "__main__":
    main()
