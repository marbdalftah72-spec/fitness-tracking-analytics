"""Streaks, milestones, and achievement badges."""
from datetime import timedelta

from .validation import parse_date


def current_streak(active_dates, today=None):
    """Consecutive days ending today (or yesterday, still alive)."""
    days = {parse_date(d) for d in active_dates}
    if not days:
        return 0
    cursor = today or max(days)
    if cursor not in days:
        cursor = cursor - timedelta(days=1)
        if cursor not in days:
            return 0
    streak = 0
    while cursor in days:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def longest_streak(active_dates):
    days = sorted({parse_date(d) for d in active_dates})
    best = run = 0
    previous = None
    for day in days:
        run = run + 1 if previous and (day - previous).days == 1 else 1
        best = max(best, run)
        previous = day
    return best


BADGES = [
    ("first_workout", "First Workout", lambda s: s["workout_count"] >= 1),
    ("ten_workouts", "Ten Workouts", lambda s: s["workout_count"] >= 10),
    ("fifty_workouts", "Fifty Workouts", lambda s: s["workout_count"] >= 50),
    ("hundred_km", "100 km Club", lambda s: s["distance_km"] >= 100),
    ("marathon_distance", "Marathon Distance (total)", lambda s: s["distance_km"] >= 42.2),
    ("ten_hours", "Ten Hours Trained", lambda s: s["minutes"] >= 600),
    ("week_streak", "7-Day Streak", lambda s: s["longest_streak"] >= 7),
    ("month_streak", "30-Day Streak", lambda s: s["longest_streak"] >= 30),
    ("early_bird_sleep", "Sleep Champion", lambda s: s["avg_sleep_hours"] >= 7.5),
    ("protein_pro", "Protein Pro", lambda s: s["avg_protein_g"] >= 100),
    ("step_master", "Step Master", lambda s: s["avg_steps"] >= 10000),
    ("calorie_burner", "10,000 kcal Burned", lambda s: s["calories_burned"] >= 10000),
]


def evaluate_badges(stats):
    earned, locked = [], []
    for badge_id, title, check in BADGES:
        entry = {"id": badge_id, "title": title}
        (earned if check(stats) else locked).append(entry)
    return {"earned": earned, "locked": locked,
            "earned_count": len(earned), "total": len(BADGES)}


def build_stats(workouts, sleep_records, meals, metrics):
    active = [w.date for w in workouts]
    meal_days = len({m.date for m in meals}) or 1
    return {
        "workout_count": len(workouts),
        "distance_km": sum(w.distance_km for w in workouts),
        "minutes": sum(w.minutes for w in workouts),
        "calories_burned": sum(w.calories for w in workouts),
        "current_streak": current_streak(active),
        "longest_streak": longest_streak(active),
        "avg_sleep_hours": (sum(r.hours for r in sleep_records) / len(sleep_records)
                            if sleep_records else 0.0),
        "avg_protein_g": sum(m.protein_g for m in meals) / meal_days,
        "avg_steps": (sum(m.steps for m in metrics) / len(metrics)) if metrics else 0.0,
    }
