"""Validation helpers. Every public entry point validates its input."""
import math
import re
from datetime import date

from .config import GOAL_KINDS, SEX_VALUES, WORKOUT_TYPES
from .errors import ValidationError

_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")


def require_id(value, field="id"):
    if not isinstance(value, str) or not _ID_RE.match(value.strip()):
        raise ValidationError(f"invalid {field}: {value!r}")
    return value.strip()


def require_text(value, field="name", max_len=120):
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field} must be non-empty text")
    text = value.strip()
    if len(text) > max_len:
        raise ValidationError(f"{field} too long (max {max_len})")
    return text


def require_number(value, field, minimum=None, maximum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValidationError(f"{field} must be a number")
    number = float(value)
    if not math.isfinite(number):
        raise ValidationError(f"{field} must be finite")
    if minimum is not None and number < minimum:
        raise ValidationError(f"{field} must be >= {minimum}")
    if maximum is not None and number > maximum:
        raise ValidationError(f"{field} must be <= {maximum}")
    return number


def require_int(value, field, minimum=None, maximum=None):
    number = require_number(value, field, minimum, maximum)
    if number != int(number):
        raise ValidationError(f"{field} must be an integer")
    return int(number)


def parse_date(value, field="date"):
    if isinstance(value, date):
        return value
    if not isinstance(value, str):
        raise ValidationError(f"{field} must be an ISO date string")
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        raise ValidationError(f"{field} must be YYYY-MM-DD, got {value!r}") from None


def validate_user_fields(age, sex, height_cm, weight_kg):
    age = require_int(age, "age", 5, 120)
    if sex not in SEX_VALUES:
        raise ValidationError(f"sex must be one of {sorted(SEX_VALUES)}")
    height_cm = require_number(height_cm, "height_cm", 80, 260)
    weight_kg = require_number(weight_kg, "weight_kg", 20, 500)
    return age, sex, height_cm, weight_kg


def validate_workout_type(value):
    if value not in WORKOUT_TYPES:
        raise ValidationError(f"workout type must be one of {sorted(WORKOUT_TYPES)}")
    return value


def validate_goal_kind(value):
    if value not in GOAL_KINDS:
        raise ValidationError(f"goal kind must be one of {sorted(GOAL_KINDS)}")
    return value


def validate_quality(value, field="quality"):
    return require_int(value, field, 1, 5)
