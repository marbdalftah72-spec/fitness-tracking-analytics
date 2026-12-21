"""Report rendering: text, Markdown, CSV, JSON."""
import csv
import io
import json

from .config import DEFAULT_CONFIG
from .errors import ValidationError

FORMATS = ("text", "markdown", "json", "csv")


def _flatten(summary, prefix=""):
    rows = []
    for key, value in summary.items():
        path = f"{prefix}{key}"
        if isinstance(value, dict):
            rows.extend(_flatten(value, path + "."))
        elif isinstance(value, list):
            rows.append((path, json.dumps(value)))
        else:
            rows.append((path, value))
    return rows


def render_report(summary, fmt="text", title=None):
    if fmt not in FORMATS:
        raise ValidationError(f"format must be one of {FORMATS}")
    title = title or DEFAULT_CONFIG.report_title
    if fmt == "json":
        return json.dumps({"title": title, "summary": summary}, indent=2, sort_keys=True)
    rows = _flatten(summary)
    if fmt == "csv":
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(["metric", "value"])
        writer.writerows(rows)
        return buffer.getvalue()
    if fmt == "markdown":
        lines = [f"# {title}", "", "| Metric | Value |", "|---|---|"]
        lines += [f"| {k} | {v} |" for k, v in rows]
        return "\n".join(lines) + "\n"
    lines = [title, "=" * len(title)]
    lines += [f"{k}: {v}" for k, v in rows]
    return "\n".join(lines) + "\n"


def workout_csv(workouts):
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["date", "type", "minutes", "distance_km", "calories"])
    for w in sorted(workouts, key=lambda x: x.date):
        writer.writerow([w.date, w.type, w.minutes, w.distance_km, w.calories])
    return buffer.getvalue()
