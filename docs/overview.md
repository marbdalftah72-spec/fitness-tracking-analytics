# Overview

Fitness Tracking Analytics is a dependency-free Python platform covering
workouts, nutrition, sleep, body metrics, heart-rate zones, goals, streaks,
achievements, analytics, recommendations, reporting, and import/export.

Design principles:

- Standard library only; runs anywhere Python 3.9+ runs.
- Every public entry point validates input and raises typed errors.
- Persistence is a single human-readable JSON file, written atomically.
- The API facade (`FitnessAPI`) and CLI share the same service layer, so
  behaviour cannot drift between interfaces.
- Pure calculation helpers live in `utils` and are independently testable.
