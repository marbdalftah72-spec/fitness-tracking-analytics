"""CSV/JSON import and export for workouts and full datasets."""
import csv
import io
import json

from .errors import ImportExportError
from .reporting import workout_csv


def export_json(repo):
    return json.dumps(repo.to_dict(), indent=2, sort_keys=True)


def import_json(repo, text):
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ImportExportError(f"invalid JSON: {exc}") from exc
    repo.from_dict(payload)
    return {name: repo.count(name) for name in repo.data}


def export_workouts_csv(workouts):
    return workout_csv(workouts)


def parse_workouts_csv(text):
    reader = csv.DictReader(io.StringIO(text))
    required = {"date", "type", "minutes"}
    if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
        raise ImportExportError(f"CSV must contain columns {sorted(required)}")
    rows = []
    for line, row in enumerate(reader, start=2):
        try:
            rows.append({
                "date": row["date"].strip(),
                "type": row["type"].strip(),
                "minutes": float(row["minutes"]),
                "distance_km": float(row.get("distance_km") or 0),
                "calories": float(row.get("calories") or 0),
            })
        except (ValueError, AttributeError) as exc:
            raise ImportExportError(f"bad CSV row {line}: {exc}") from exc
    return rows


def import_workouts_csv(api, user_id, text):
    created = []
    for row in parse_workouts_csv(text):
        created.append(api.log_workout(user_id, row["date"], row["type"],
                                       row["minutes"], distance_km=row["distance_km"],
                                       calories=row["calories"]))
    return created
