"""FitnessAPI: the API-like facade over every subsystem."""
from . import (achievements, analytics, body, goals, heart, import_export,
               nutrition, recommendations, reporting, sleep, workouts)
from .config import ACTIVITY_FACTORS, DEFAULT_CONFIG
from .errors import DuplicateError, NotFoundError, ValidationError
from .models import User
from .storage import Repository
from .utils import bmi, bmi_category, bmr, round2, tdee
from .validation import require_id, require_text, validate_user_fields


class FitnessAPI:
    """In-process API. Optionally backed by a JSON file at ``db_path``."""

    def __init__(self, db_path=None, config=DEFAULT_CONFIG):
        self.repo = Repository(db_path)
        self.config = config

    # -- users --------------------------------------------------------
    def create_user(self, user_id, name, age, sex, height_cm, weight_kg,
                    activity_level="moderate"):
        user_id = require_id(user_id, "user_id")
        if self.repo.find("users", user_id):
            raise DuplicateError(f"user {user_id!r} already exists")
        if activity_level not in ACTIVITY_FACTORS:
            raise ValidationError(f"activity_level must be one of {sorted(ACTIVITY_FACTORS)}")
        age, sex, height_cm, weight_kg = validate_user_fields(age, sex, height_cm, weight_kg)
        user = User(id=user_id, name=require_text(name), age=age, sex=sex,
                    height_cm=height_cm, weight_kg=weight_kg,
                    activity_level=activity_level)
        self.repo.add("users", user)
        self._save()
        return user.to_dict()

    def get_user(self, user_id):
        return self._user(user_id).to_dict()

    def list_users(self):
        return [u.to_dict() for u in self.repo.all("users")]

    def delete_user(self, user_id):
        self._user(user_id)
        for collection in ("workouts", "meals", "sleep", "body_metrics", "goals", "heart_rate"):
            for obj in self.repo.by_user(collection, user_id):
                self.repo.remove(collection, obj.id)
        removed = self.repo.remove("users", user_id)
        self._save()
        return removed.to_dict()

    def user_profile(self, user_id):
        user = self._user(user_id)
        value = bmi(user.weight_kg, user.height_cm)
        return {**user.to_dict(), "bmi": round2(value),
                "bmi_category": bmi_category(value),
                "bmr": round2(bmr(user.weight_kg, user.height_cm, user.age, user.sex)),
                "tdee": round2(tdee(user.weight_kg, user.height_cm, user.age,
                                    user.sex, user.activity_level)),
                "healthy_weight_range": body.healthy_weight_range(user.height_cm),
                "targets": nutrition.nutrition_targets(user, self.config)}

    # -- logging ------------------------------------------------------
    def log_workout(self, user_id, date, type_, minutes, **kwargs):
        result = workouts.create_workout(self.repo, self._user(user_id), date,
                                         type_, minutes, **kwargs)
        self._save()
        return result.to_dict()

    def log_meal(self, user_id, date, name, calories, **kwargs):
        result = nutrition.create_meal(self.repo, self._user(user_id), date,
                                       name, calories, **kwargs)
        self._save()
        return result.to_dict()

    def log_sleep(self, user_id, date, hours, **kwargs):
        result = sleep.create_sleep(self.repo, self._user(user_id), date, hours, **kwargs)
        self._save()
        return result.to_dict()

    def log_body_metric(self, user_id, date, weight_kg, **kwargs):
        result = body.create_body_metric(self.repo, self._user(user_id), date,
                                         weight_kg, **kwargs)
        self._save()
        return result.to_dict()

    def log_heart_rate(self, user_id, date, bpm, context="rest"):
        result = heart.create_sample(self.repo, self._user(user_id), date, bpm, context)
        self._save()
        return result.to_dict()

    def add_goal(self, user_id, kind, target, deadline=""):
        result = goals.create_goal(self.repo, self._user(user_id), kind, target, deadline)
        self._save()
        return result.to_dict()

    # -- queries ------------------------------------------------------
    def list_workouts(self, user_id):
        self._user(user_id)
        return [w.to_dict() for w in workouts.sorted_workouts(self.repo, user_id)]

    def summary(self, user_id):
        user = self._user(user_id)
        w = workouts.sorted_workouts(self.repo, user_id)
        meals = self.repo.by_user("meals", user_id)
        sleep_records = self.repo.by_user("sleep", user_id)
        metrics = body.sorted_metrics(self.repo, user_id)
        samples = self.repo.by_user("heart_rate", user_id)
        stats = achievements.build_stats(w, sleep_records, meals, metrics)
        span = analytics.date_span([x.date for x in w] + [m.date for m in meals]
                                   + [s.date for s in sleep_records])
        return {
            "user": self.user_profile(user_id),
            "span": span,
            "workouts": {**workouts.workout_totals(w),
                         "by_type": workouts.type_breakdown(w),
                         "personal_records": workouts.personal_records(w),
                         "weekly_volume": workouts.weekly_volume(w)},
            "nutrition": {"totals": nutrition.meal_totals(meals),
                          "avg_daily": nutrition.average_daily(meals),
                          "energy_balance": nutrition.energy_balance(meals, w, user)},
            "targets": nutrition.nutrition_targets(user, self.config),
            "sleep": sleep.sleep_summary(sleep_records, self.config),
            "body": body.body_summary(user, metrics),
            "heart": heart.heart_summary(user, samples, w),
            "heart_zone_minutes": heart.zone_distribution(w, user.age),
            "goals": goals.evaluate_all(self.repo, user, w, meals, sleep_records, metrics),
            "achievements": {**stats, **achievements.evaluate_badges(stats)},
            "analytics": {
                "weekly_rollup": analytics.weekly_rollup(w, meals, sleep_records),
                "correlations": analytics.correlations(w, meals, sleep_records),
                "workout_minutes_trend": analytics.trend_report([x.minutes for x in w]),
                "consistency_score": analytics.consistency_score(
                    workouts.active_days(w), span["days"]),
            },
        }

    def achievements(self, user_id):
        self._user(user_id)
        stats = achievements.build_stats(
            workouts.sorted_workouts(self.repo, user_id),
            self.repo.by_user("sleep", user_id),
            self.repo.by_user("meals", user_id),
            body.sorted_metrics(self.repo, user_id))
        return {**stats, **achievements.evaluate_badges(stats)}

    def recommendations(self, user_id):
        return recommendations.recommend(self.summary(user_id))

    def report(self, user_id, fmt="text"):
        return reporting.render_report(self.summary(user_id), fmt=fmt)

    # -- import / export / persistence --------------------------------
    def export_json(self):
        return import_export.export_json(self.repo)

    def import_json(self, text):
        counts = import_export.import_json(self.repo, text)
        self._save()
        return counts

    def export_workouts_csv(self, user_id):
        self._user(user_id)
        return import_export.export_workouts_csv(workouts.sorted_workouts(self.repo, user_id))

    def import_workouts_csv(self, user_id, text):
        self._user(user_id)
        created = import_export.import_workouts_csv(self, user_id, text)
        return [c["id"] if isinstance(c, dict) else c.id for c in created]

    def save(self, path=None):
        return self.repo.save(path)

    # -- internals ----------------------------------------------------
    def _user(self, user_id):
        user = self.repo.find("users", require_id(user_id, "user_id"))
        if user is None:
            raise NotFoundError(f"user {user_id!r} not found")
        return user

    def _save(self):
        if self.repo.path:
            self.repo.save()
