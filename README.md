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
