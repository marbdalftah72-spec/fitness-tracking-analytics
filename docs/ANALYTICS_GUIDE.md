# Analytics Guide — Fitness Tracking Analytics

<p align="center"><img src="../assets/logo.svg" alt="Fitness Tracking Analytics logo" width="120"></p>

How to read the analytics this platform already produces (see the
Subsystems table in the project README). Definitions only — no dataset
results are claimed here.

## What is tracked

| Area | Module | Signals |
|---|---|---|
| Workouts | `workouts` | Volume, personal records, pace |
| Nutrition | `nutrition` | Macro totals vs targets, hydration |
| Sleep | `sleep` | Sleep debt, consistency, quality |
| Body | `body` | Weight / body-fat trends, BMI category |
| Heart | `heart` | Heart-rate zones, training load |
| Goals | `goals` | Progress and projection toward a target |
| Habits | `achievements` | Badges, streaks, milestones |

## Derived helpers (`utils`)

- **BMI** — weight relative to height; a screening signal, not a diagnosis.
- **BMR / TDEE** — estimated resting and total daily energy expenditure,
  used as nutrition-target baselines.
- **Pace** — time per unit distance for runs and similar sessions.

## Reading trends and correlations (`analytics`)

1. Prefer weekly rollups over single days: body weight, sleep and intake
   all fluctuate daily for reasons unrelated to training.
2. A correlation (for example sleep quality vs next-day workout volume)
   is a prompt to look closer, not proof of cause.
3. Compare training load (`heart`) against sleep debt (`sleep`) before
   increasing volume — rising load with rising debt is the classic
   overreaching pattern this dashboard is built to surface.
4. Use goal projection (`goals`) as a pace check, and re-check it after
   any change in nutrition targets.

## Outputs

Reports are available as text, Markdown, CSV and JSON (`reporting`), data
moves in and out as CSV/JSON (`import_export`), and everything is usable
through the CLI or the in-process `FitnessAPI`. Python standard library
only; no network and no database server.
