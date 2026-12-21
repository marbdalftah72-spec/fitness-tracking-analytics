"""Sleep service: debt, consistency, quality, stages."""
from datetime import timedelta

from .config import DEFAULT_CONFIG
from .models import SleepRecord
from .utils import mean, round2, stdev
from .validation import parse_date, require_number, validate_quality
from .errors import ValidationError


def create_sleep(repo, user, date, hours, quality=3, deep_hours=0.0, rem_hours=0.0):
    hours = require_number(hours, "hours", 0, 24)
    deep_hours = require_number(deep_hours, "deep_hours", 0, 24)
    rem_hours = require_number(rem_hours, "rem_hours", 0, 24)
    if deep_hours + rem_hours > hours:
        raise ValidationError("deep + rem hours cannot exceed total hours")
    record = SleepRecord(user_id=user.id, date=parse_date(date).isoformat(),
                         hours=hours, quality=validate_quality(quality),
                         deep_hours=deep_hours, rem_hours=rem_hours)
    return repo.add("sleep", record)


def sleep_summary(records, config=DEFAULT_CONFIG):
    if not records:
        return {"nights": 0, "avg_hours": 0.0, "sleep_debt_hours": 0.0,
                "avg_quality": 0.0, "consistency_score": 0.0}
    hours = [r.hours for r in records]
    debt = sum(max(0.0, config.sleep_target_hours - h) for h in hours)
    consistency = max(0.0, 100.0 - 20.0 * stdev(hours))
    return {
        "nights": len(records),
        "avg_hours": round2(mean(hours)),
        "min_hours": min(hours),
        "max_hours": max(hours),
        "avg_quality": round2(mean([r.quality for r in records])),
        "sleep_debt_hours": round2(debt),
        "consistency_score": round2(consistency),
        "avg_deep_hours": round2(mean([r.deep_hours for r in records])),
        "avg_rem_hours": round2(mean([r.rem_hours for r in records])),
        "nights_meeting_target": sum(1 for h in hours if h >= config.sleep_target_hours),
    }


def sleep_debt_last_n(records, n=7, config=DEFAULT_CONFIG):
    recent = sorted(records, key=lambda r: r.date)[-n:]
    return round2(sum(max(0.0, config.sleep_target_hours - r.hours) for r in recent))


def quality_label(avg_quality):
    if avg_quality >= 4.5:
        return "excellent"
    if avg_quality >= 3.5:
        return "good"
    if avg_quality >= 2.5:
        return "fair"
    return "poor"
