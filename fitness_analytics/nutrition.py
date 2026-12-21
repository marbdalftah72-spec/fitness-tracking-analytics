"""Nutrition service: meals, macros, targets, hydration, balance."""
from collections import defaultdict

from .config import DEFAULT_CONFIG
from .models import Meal
from .utils import mean, round2, tdee
from .validation import parse_date, require_number, require_text


def create_meal(repo, user, date, name, calories, protein_g=0.0, carbs_g=0.0,
                fat_g=0.0, fiber_g=0.0, water_ml=0.0):
    meal = Meal(
        user_id=user.id, date=parse_date(date).isoformat(),
        name=require_text(name),
        calories=require_number(calories, "calories", 0, 10000),
        protein_g=require_number(protein_g, "protein_g", 0, 1000),
        carbs_g=require_number(carbs_g, "carbs_g", 0, 2000),
        fat_g=require_number(fat_g, "fat_g", 0, 1000),
        fiber_g=require_number(fiber_g, "fiber_g", 0, 500),
        water_ml=require_number(water_ml, "water_ml", 0, 20000),
    )
    return repo.add("meals", meal)


def macro_calories(protein_g, carbs_g, fat_g):
    return round2(4 * protein_g + 4 * carbs_g + 9 * fat_g)


def meal_totals(meals):
    totals = {field: round2(sum(getattr(m, field) for m in meals))
              for field in ("calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "water_ml")}
    totals["count"] = len(meals)
    totals["macro_calories"] = macro_calories(totals["protein_g"], totals["carbs_g"], totals["fat_g"])
    macro = totals["macro_calories"] or 1.0
    totals["protein_pct"] = round2(100 * 4 * totals["protein_g"] / macro)
    totals["carbs_pct"] = round2(100 * 4 * totals["carbs_g"] / macro)
    totals["fat_pct"] = round2(100 * 9 * totals["fat_g"] / macro)
    return totals


def daily_totals(meals):
    by_day = defaultdict(list)
    for meal in meals:
        by_day[meal.date].append(meal)
    return {day: meal_totals(items) for day, items in sorted(by_day.items())}


def nutrition_targets(user, config=DEFAULT_CONFIG):
    maintenance = tdee(user.weight_kg, user.height_cm, user.age, user.sex, user.activity_level)
    return {
        "maintenance_calories": round2(maintenance),
        "protein_g": round2(config.protein_g_per_kg * user.weight_kg),
        "water_ml": round2(config.water_ml_per_kg * user.weight_kg),
        "fiber_g": 30.0,
    }


def average_daily(meals):
    days = daily_totals(meals)
    if not days:
        return {"days": 0}
    fields = ("calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "water_ml")
    result = {f: round2(mean([d[f] for d in days.values()])) for f in fields}
    result["days"] = len(days)
    return result


def energy_balance(meals, workouts, user):
    """Intake minus (maintenance + workout burn) across logged days."""
    days = daily_totals(meals)
    maintenance = tdee(user.weight_kg, user.height_cm, user.age, user.sex, user.activity_level)
    intake = sum(m.calories for m in meals)
    burn = sum(w.calories for w in workouts)
    expenditure = maintenance * max(len(days), 1) + burn
    return {
        "intake_calories": round2(intake),
        "workout_burn": round2(burn),
        "estimated_expenditure": round2(expenditure),
        "balance": round2(intake - expenditure),
        "logged_days": len(days),
    }
