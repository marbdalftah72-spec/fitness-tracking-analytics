# API Reference

```python
from fitness_analytics import FitnessAPI
api = FitnessAPI()                  # in-memory
api = FitnessAPI(db_path="data.json")  # JSON-backed, auto-saves
```

## Users
- `create_user(user_id, name, age, sex, height_cm, weight_kg, activity_level="moderate")`
- `get_user(user_id)`, `list_users()`, `delete_user(user_id)` (cascades)
- `user_profile(user_id)` — BMI, BMR, TDEE, healthy range, targets

## Logging
- `log_workout(user_id, date, type, minutes, distance_km=, calories=, avg_heart_rate=, max_heart_rate=, notes=)`
  (calories estimated from MET values when omitted)
- `log_meal(user_id, date, name, calories, protein_g=, carbs_g=, fat_g=, fiber_g=, water_ml=)`
- `log_sleep(user_id, date, hours, quality=1..5, deep_hours=, rem_hours=)`
- `log_body_metric(user_id, date, weight_kg, body_fat_pct=, waist_cm=, resting_heart_rate=, steps=)`
- `log_heart_rate(user_id, date, bpm, context="rest")`
- `add_goal(user_id, kind, target, deadline="")`

## Queries
- `summary(user_id)` — full cross-domain summary dict
- `achievements(user_id)`, `recommendations(user_id)`
- `report(user_id, fmt="text"|"markdown"|"json"|"csv")`
- `list_workouts(user_id)`

## Import / export
- `export_json()` / `import_json(text)`
- `export_workouts_csv(user_id)` / `import_workouts_csv(user_id, text)`

Errors: `ValidationError`, `NotFoundError`, `DuplicateError`,
`StorageError`, `ImportExportError` (all subclass `FitnessError`).
