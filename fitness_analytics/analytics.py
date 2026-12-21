"""Cross-domain analytics: rollups, trends, correlations, leaderboards."""
from collections import defaultdict

from .utils import correlation, linear_trend, mean, moving_average, percentile, round2, week_key
from .validation import parse_date


def daily_series(workouts, meals, sleep_records):
    """One row per date joining workout, nutrition, and sleep signals."""
    rows = {}

    def row(day):
        return rows.setdefault(day, {"date": day, "workout_minutes": 0.0,
                                     "distance_km": 0.0, "calories_burned": 0.0,
                                     "calories_in": 0.0, "protein_g": 0.0,
                                     "sleep_hours": None, "workouts": 0})
    for w in workouts:
        r = row(w.date)
        r["workout_minutes"] += w.minutes
        r["distance_km"] += w.distance_km
        r["calories_burned"] += w.calories
        r["workouts"] += 1
    for m in meals:
        r = row(m.date)
        r["calories_in"] += m.calories
        r["protein_g"] += m.protein_g
    for s in sleep_records:
        row(s.date)["sleep_hours"] = s.hours
    return [rows[d] for d in sorted(rows)]


def weekly_rollup(workouts, meals, sleep_records):
    weeks = defaultdict(lambda: {"workouts": 0, "minutes": 0.0, "distance_km": 0.0,
                                 "calories_in": 0.0, "sleep_hours": []})
    for w in workouts:
        wk = weeks[week_key(w.date)]
        wk["workouts"] += 1
        wk["minutes"] += w.minutes
        wk["distance_km"] += w.distance_km
    for m in meals:
        weeks[week_key(m.date)]["calories_in"] += m.calories
    for s in sleep_records:
        weeks[week_key(s.date)]["sleep_hours"].append(s.hours)
    result = {}
    for week in sorted(weeks):
        wk = weeks[week]
        result[week] = {
            "workouts": wk["workouts"],
            "minutes": round2(wk["minutes"]),
            "distance_km": round2(wk["distance_km"]),
            "calories_in": round2(wk["calories_in"]),
            "avg_sleep_hours": round2(mean(wk["sleep_hours"])),
        }
    return result


def trend_report(values):
    values = list(values)
    slope, intercept = linear_trend(list(range(len(values))), values)
    direction = "up" if slope > 0.01 else "down" if slope < -0.01 else "flat"
    return {"points": len(values), "slope_per_step": round2(slope),
            "intercept": round2(intercept), "direction": direction,
            "mean": round2(mean(values)),
            "p50": round2(percentile(values, 50)),
            "p90": round2(percentile(values, 90)),
            "moving_average_7": [round2(v) for v in moving_average(values, 7)]}


def correlations(workouts, meals, sleep_records):
    series = daily_series(workouts, meals, sleep_records)
    slept = [r for r in series if r["sleep_hours"] is not None]
    return {
        "sleep_vs_workout_minutes": round2(correlation(
            [r["sleep_hours"] for r in slept], [r["workout_minutes"] for r in slept])),
        "calories_in_vs_burned": round2(correlation(
            [r["calories_in"] for r in series], [r["calories_burned"] for r in series])),
        "protein_vs_workout_minutes": round2(correlation(
            [r["protein_g"] for r in series], [r["workout_minutes"] for r in series])),
        "days": len(series),
    }


def consistency_score(active_dates, total_days):
    if total_days <= 0:
        return 0.0
    return round2(100.0 * len(set(active_dates)) / total_days)


def date_span(dates):
    if not dates:
        return {"start": None, "end": None, "days": 0}
    parsed = sorted(parse_date(d) for d in dates)
    return {"start": parsed[0].isoformat(), "end": parsed[-1].isoformat(),
            "days": (parsed[-1] - parsed[0]).days + 1}
