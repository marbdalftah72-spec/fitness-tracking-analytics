# Fitness Tracking Analytics

A runnable, dependency-free Python platform for tracking workouts,
nutrition, sleep, body metrics, heart-rate zones, goals, streaks,
achievements, trends, correlations, recommendations, import/export,
persistence, and reporting.

Python standard library only. No network, no database server.

## Quick start

```bash
cd project98-fitness-tracking-analytics
python3 -m fitness_analytics.cli --help
python3 examples/demo.py
python3 -m unittest discover -s tests -v
```

## CLI examples

```bash
python3 -m fitness_analytics.cli --db data.json add-user --id u1 --name Alex --age 30 --sex female --height-cm 170 --weight-kg 65
python3 -m fitness_analytics.cli --db data.json add-workout --user u1 --date 2026-01-01 --type running --minutes 30 --distance-km 5 --calories 320
python3 -m fitness_analytics.cli --db data.json add-meal --user u1 --date 2026-01-01 --name Lunch --calories 650 --protein-g 40 --carbs-g 70 --fat-g 20
python3 -m fitness_analytics.cli --db data.json add-sleep --user u1 --date 2026-01-01 --hours 7.5 --quality 4
python3 -m fitness_analytics.cli --db data.json report --user u1 --format markdown
python3 -m fitness_analytics.cli --db data.json summary --user u1
python3 -m fitness_analytics.cli --db data.json achievements --user u1
python3 -m fitness_analytics.cli --db data.json recommendations --user u1
```

## API example

```python
from fitness_analytics import FitnessAPI
api = FitnessAPI()
api.create_user("u1", "Alex", 30, "female", 170, 65)
api.log_workout("u1", "2026-01-01", "running", 30, distance_km=5, calories=320)
print(api.summary("u1"))
print(api.report("u1", fmt="markdown"))
```

## Subsystems

| Module | Responsibility |
|---|---|
| `models` | Dataclasses for users, workouts, meals, sleep, metrics, goals |
| `validation` | Input validation and sanitisation |
| `utils` | BMI, BMR, TDEE, pace, dates, statistics helpers |
| `storage` | In-memory + JSON persistence repository |
| `workouts` | Workout service, personal records, volume |
| `nutrition` | Macro totals, targets, hydration |
| `sleep` | Sleep debt, consistency, quality |
| `body` | Weight/body-fat trends, BMI categories |
| `heart` | Heart-rate zones, training load |
| `goals` | Goal progress and projection |
| `achievements` | Badges, streaks, milestones |
| `analytics` | Aggregates, trends, correlations, weekly rollups |
| `reporting` | Text / Markdown / CSV / JSON reports |
| `recommendations` | Rule-based coaching suggestions |
| `import_export` | CSV/JSON import and export |
| `api` | `FitnessAPI` facade (API-like interface) |
| `cli` | Command-line interface |
| `config` | Tunable defaults |
| `errors` | Typed exceptions |

See `docs/` for architecture, API, CLI, and data-model guides.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT — see `LICENSE`.


---

## 🖼️ Project Snapshot

![Fitness Tracking Analytics cover](https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=160&section=header&text=Fitness%20Tracking&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Fitness Tracking Analytics repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=fitness-tracking-analytics&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [💼 LinkedIn](https://www.linkedin.com/in/ammar-abdelfttah-4279b0325/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)

## Visual Identity and Analytics Guide

<p align="center">
  <img src="assets/logo-analytics.svg" alt="Fitness Tracking Analytics logo" width="180">
</p>

<p align="center">
  <img src="assets/banner.svg" alt="Fitness Tracking Analytics banner" width="900">
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img alt="JSON storage" src="https://img.shields.io/badge/Storage-JSON-000000?style=for-the-badge&logo=json&logoColor=white">
  <img alt="Markdown reports" src="https://img.shields.io/badge/Reports-Markdown-000000?style=for-the-badge&logo=markdown&logoColor=white">
  <img alt="GitHub" src="https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github&logoColor=white">
</p>

| Area | Mark | Output |
|---|---|---|
| Workouts | ![Workouts](https://img.shields.io/badge/Workouts-0F766E?style=flat-square&logo=python&logoColor=white) | Totals, records, weekly volume |
| Nutrition | ![Nutrition](https://img.shields.io/badge/Nutrition-D97706?style=flat-square&logo=python&logoColor=white) | Macros, hydration, energy balance |
| Sleep | ![Sleep](https://img.shields.io/badge/Sleep-7C3AED?style=flat-square&logo=python&logoColor=white) | Debt, quality, consistency |
| Heart rate | ![Heart rate](https://img.shields.io/badge/Heart_Rate-E11D48?style=flat-square&logo=python&logoColor=white) | Zones and training load |
| Goals | ![Goals](https://img.shields.io/badge/Goals-2563EB?style=flat-square&logo=python&logoColor=white) | Progress and projection |
| Reports | ![Reports](https://img.shields.io/badge/Reports-334155?style=flat-square&logo=markdown&logoColor=white) | Text, Markdown, CSV, JSON |

<p align="center">
  <img src="assets/architecture.svg" alt="Architecture at a glance" width="900">
</p>

- Full walkthrough: [`docs/visual-and-analytics-guide.md`](docs/visual-and-analytics-guide.md)
- Runnable one-week example: `python3 examples/weekly_summary.py`
- The example totals are covered by `tests/test_weekly_summary_example.py`.


---

## Project Logo & Analytics Guide

<p align="center"><img src="assets/logo.svg" alt="Fitness Tracking Analytics logo" width="140"></p>

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![CLI](https://img.shields.io/badge/Interface-CLI%20%2B%20API-203a43)
![Dependencies](https://img.shields.io/badge/Dependencies-Standard%20library%20only-57c7a3)

- **Logo:** [`assets/logo.svg`](assets/logo.svg) — pulse line over activity bars.
- **Guide:** [`docs/ANALYTICS_GUIDE.md`](docs/ANALYTICS_GUIDE.md) — how to read
  workout, nutrition, sleep, body, heart-rate, goal and streak analytics,
  and how weekly rollups and correlations should (and should not) be used.
