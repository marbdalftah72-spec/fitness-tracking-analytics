# Architecture

```
CLI (cli.py) ──┐
               ├──> FitnessAPI (api.py) ──> services ──> Repository (storage.py)
Demo / tests ──┘        │                    │                │
                        │                    ├─ workouts      ├─ in-memory dicts
                        │                    ├─ nutrition     └─ atomic JSON file
                        │                    ├─ sleep / body / heart
                        │                    ├─ goals / achievements
                        │                    ├─ analytics / recommendations
                        │                    └─ reporting / import_export
                        └─ validation.py + models.py + utils.py + config.py + errors.py
```

- **Models** are dataclasses with `to_dict`/`from_dict` round-tripping.
- **Repository** is collection-generic CRUD plus JSON persistence.
- **Services** hold domain rules; they never print and never parse CLI args.
- **API** composes services into summaries, reports, and recommendations.
- **CLI** is a thin argparse shell that prints JSON (or a rendered report).
