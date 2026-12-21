"""Workout service: logging, volume, personal records, breakdowns."""
from collections import Counter, defaultdict

from .models import Workout
from .utils import MET_VALUES, estimate_calories, mean, pace_min_per_km, round2, week_key
from .validation import parse_date, require_number, require_text, validate_workout_type


def create_workout(repo, user, date, type_, minutes, distance_km=0.0,
                   calories=0.0, avg_heart_rate=None, max_heart_rate=None, notes=""):
    validate_workout_type(type_)
    day = parse_date(date).isoformat()
    minutes = require_number(minutes, "minutes", 0.1, 1440)
    distance_km = require_number(distance_km, "distance_km", 0, 1000)
    calories = require_number(calories, "calories", 0, 20000)
    if calories == 0:
        calories = round2(estimate_calories(MET_VALUES[type_], user.weight_kg, minutes))
    for label, hr in (("avg_heart_rate", avg_heart_rate), ("max_heart_rate", max_heart_rate)):
        if hr is not None:
            require_number(hr, label, 30, 230)
    workout = Workout(user_id=user.id, date=day, type=type_, minutes=minutes,
                      distance_km=distance_km, calories=calories,
                      avg_heart_rate=avg_heart_rate, max_heart_rate=max_heart_rate,
                      notes=require_text(notes, "notes", 500) if notes else "")
    return repo.add("workouts", workout)


def sorted_workouts(repo, user_id):
    return sorted(repo.by_user("workouts", user_id), key=lambda w: (w.date, w.id))


def workout_totals(workouts):
    return {
        "count": len(workouts),
        "minutes": round2(sum(w.minutes for w in workouts)),
        "distance_km": round2(sum(w.distance_km for w in workouts)),
        "calories": round2(sum(w.calories for w in workouts)),
        "avg_minutes": round2(mean([w.minutes for w in workouts])),
        "avg_calories": round2(mean([w.calories for w in workouts])),
    }


def type_breakdown(workouts):
    counts = Counter(w.type for w in workouts)
    minutes = defaultdict(float)
    for w in workouts:
        minutes[w.type] += w.minutes
    return {t: {"count": counts[t], "minutes": round2(minutes[t])}
            for t in sorted(counts)}


def personal_records(workouts):
    if not workouts:
        return {}
    longest = max(workouts, key=lambda w: w.minutes)
    farthest = max(workouts, key=lambda w: w.distance_km)
    paced = [w for w in workouts if w.distance_km > 0]
    fastest = min(paced, key=lambda w: pace_min_per_km(w.minutes, w.distance_km)) if paced else None
    records = {
        "longest_minutes": longest.minutes,
        "longest_date": longest.date,
        "farthest_km": farthest.distance_km,
        "farthest_date": farthest.date,
        "most_calories": max(w.calories for w in workouts),
    }
    if fastest:
        records["best_pace_min_per_km"] = round2(pace_min_per_km(fastest.minutes, fastest.distance_km))
        records["best_pace_date"] = fastest.date
    return records


def weekly_volume(workouts):
    weeks = defaultdict(list)
    for w in workouts:
        weeks[week_key(w.date)].append(w)
    return {week: workout_totals(items) for week, items in sorted(weeks.items())}


def active_days(workouts):
    return sorted({w.date for w in workouts})
