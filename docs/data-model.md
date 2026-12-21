# Data Model

Collections stored in the JSON database:

- `users`: id, name, age, sex, height_cm, weight_kg, activity_level
- `workouts`: id, user_id, date, type, minutes, distance_km, calories,
  avg_heart_rate, max_heart_rate, notes
- `meals`: id, user_id, date, name, calories, protein_g, carbs_g, fat_g,
  fiber_g, water_ml
- `sleep`: id, user_id, date, hours, quality, deep_hours, rem_hours
- `body_metrics`: id, user_id, date, weight_kg, body_fat_pct, waist_cm,
  resting_heart_rate, steps
- `goals`: id, user_id, kind, target, deadline, created
- `heart_rate`: id, user_id, date, bpm, context

Dates are ISO `YYYY-MM-DD`. Workout types: running, cycling, swimming,
walking, strength, yoga, rowing, hiking, hiit, pilates, other.
Goal kinds: weight_kg, weekly_workouts, distance_km, sleep_hours,
protein_g, steps, workout_minutes.

Formulas: BMI = kg/m²; BMR via Mifflin-St Jeor; TDEE = BMR × activity
factor; max HR via Tanaka (208 − 0.7·age); calorie estimate via MET values.
