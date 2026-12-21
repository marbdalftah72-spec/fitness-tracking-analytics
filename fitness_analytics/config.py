"""Tunable defaults (no environment dependence)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    sleep_target_hours: float = 8.0
    weekly_workout_target: int = 4
    daily_step_target: int = 10000
    protein_g_per_kg: float = 1.6
    water_ml_per_kg: float = 35.0
    max_heart_rate_formula_age_factor: float = 0.7  # Tanaka: 208 - 0.7*age
    streak_grace_days: int = 0
    report_title: str = "Fitness Tracking Analytics Report"


DEFAULT_CONFIG = Config()
ACTIVITY_FACTORS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "athlete": 1.9,
}
WORKOUT_TYPES = frozenset({
    "running", "cycling", "swimming", "walking", "strength", "yoga",
    "rowing", "hiking", "hiit", "pilates", "other",
})
SEX_VALUES = frozenset({"female", "male", "other"})
GOAL_KINDS = frozenset({
    "weight_kg", "weekly_workouts", "distance_km", "sleep_hours",
    "protein_g", "steps", "workout_minutes",
})
