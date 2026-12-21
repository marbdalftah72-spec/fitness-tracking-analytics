"""Goals: creation, progress evaluation, projection."""
from datetime import date

from .models import Goal
from .utils import clamp, round2
from .validation import parse_date, require_number, validate_goal_kind


def create_goal(repo, user, kind, target, deadline=""):
    goal = Goal(user_id=user.id, kind=validate_goal_kind(kind),
                target=require_number(target, "target", 0.01, 1000000),
                deadline=parse_date(deadline).isoformat() if deadline else "",
                created=date.today().isoformat())
    return repo.add("goals", goal)


def current_value(kind, user, workouts, meals, sleep_records, metrics):
    if kind == "weight_kg":
        return user.weight_kg
    if kind == "weekly_workouts":
        return float(len(workouts))  # caller may pass a week's workouts
    if kind == "distance_km":
        return sum(w.distance_km for w in workouts)
    if kind == "workout_minutes":
        return sum(w.minutes for w in workouts)
    if kind == "sleep_hours":
        return (sum(r.hours for r in sleep_records) / len(sleep_records)
                if sleep_records else 0.0)
    if kind == "protein_g":
        days = len({m.date for m in meals}) or 1
        return sum(m.protein_g for m in meals) / days
    if kind == "steps":
        return (sum(m.steps for m in metrics) / len(metrics)) if metrics else 0.0
    return 0.0


def evaluate_goal(goal, user, workouts, meals, sleep_records, metrics):
    value = current_value(goal.kind, user, workouts, meals, sleep_records, metrics)
    # For weight, reaching at-or-below target counts as complete.
    if goal.kind == "weight_kg":
        pct = 100.0 if value <= goal.target else clamp(100 * goal.target / value, 0, 100)
        achieved = value <= goal.target
    else:
        pct = clamp(100 * value / goal.target, 0, 100) if goal.target else 0.0
        achieved = value >= goal.target
    result = {
        "goal_id": goal.id, "kind": goal.kind, "target": goal.target,
        "current": round2(value), "progress_pct": round2(pct),
        "achieved": achieved, "deadline": goal.deadline,
        "remaining": round2(max(0.0, goal.target - value)) if goal.kind != "weight_kg"
                     else round2(max(0.0, value - goal.target)),
    }
    if goal.deadline:
        days_left = (parse_date(goal.deadline) - date.today()).days
        result["days_left"] = days_left
        result["overdue"] = days_left < 0 and not achieved
    return result


def evaluate_all(repo, user, workouts, meals, sleep_records, metrics):
    return [evaluate_goal(g, user, workouts, meals, sleep_records, metrics)
            for g in repo.by_user("goals", user.id)]
