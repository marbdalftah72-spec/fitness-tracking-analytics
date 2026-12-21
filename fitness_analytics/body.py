"""Body metrics service: weight trend, BMI, steps."""
from .models import BodyMetric
from .utils import bmi, bmi_category, linear_trend, mean, round2
from .validation import parse_date, require_int, require_number


def create_body_metric(repo, user, date, weight_kg, body_fat_pct=None,
                       waist_cm=None, resting_heart_rate=None, steps=0):
    metric = BodyMetric(
        user_id=user.id, date=parse_date(date).isoformat(),
        weight_kg=require_number(weight_kg, "weight_kg", 20, 500),
        body_fat_pct=(require_number(body_fat_pct, "body_fat_pct", 2, 70)
                      if body_fat_pct is not None else None),
        waist_cm=(require_number(waist_cm, "waist_cm", 30, 300)
                  if waist_cm is not None else None),
        resting_heart_rate=(require_number(resting_heart_rate, "resting_heart_rate", 30, 150)
                            if resting_heart_rate is not None else None),
        steps=require_int(steps, "steps", 0, 200000),
    )
    # Keep the user profile weight in sync with the latest measurement.
    user.weight_kg = metric.weight_kg
    return repo.add("body_metrics", metric)


def sorted_metrics(repo, user_id):
    return sorted(repo.by_user("body_metrics", user_id), key=lambda m: (m.date, m.id))


def body_summary(user, metrics):
    current_bmi = bmi(user.weight_kg, user.height_cm)
    summary = {
        "current_weight_kg": user.weight_kg,
        "bmi": round2(current_bmi),
        "bmi_category": bmi_category(current_bmi),
        "measurements": len(metrics),
    }
    if metrics:
        weights = [m.weight_kg for m in metrics]
        summary["weight_change_kg"] = round2(weights[-1] - weights[0])
        summary["min_weight_kg"] = min(weights)
        summary["max_weight_kg"] = max(weights)
        slope, _ = linear_trend(list(range(len(weights))), weights)
        summary["weight_trend_kg_per_entry"] = round2(slope)
        summary["avg_steps"] = round2(mean([m.steps for m in metrics]))
        summary["total_steps"] = sum(m.steps for m in metrics)
        fats = [m.body_fat_pct for m in metrics if m.body_fat_pct is not None]
        if fats:
            summary["latest_body_fat_pct"] = fats[-1]
            summary["body_fat_change_pct"] = round2(fats[-1] - fats[0])
    return summary


def healthy_weight_range(height_cm):
    height_m = height_cm / 100.0
    return {"min_kg": round2(18.5 * height_m ** 2),
            "max_kg": round2(24.9 * height_m ** 2)}
