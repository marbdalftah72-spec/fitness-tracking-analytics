"""Pure helpers: physiology formulas, dates, statistics."""
import math
import statistics
from datetime import date, timedelta

from .config import ACTIVITY_FACTORS
from .errors import ValidationError
from .validation import parse_date


def bmi(weight_kg, height_cm):
    height_m = height_cm / 100.0
    return weight_kg / (height_m * height_m)


def bmi_category(value):
    if value < 18.5:
        return "underweight"
    if value < 25:
        return "normal"
    if value < 30:
        return "overweight"
    return "obese"


def bmr(weight_kg, height_cm, age, sex):
    """Mifflin-St Jeor equation."""
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    if sex == "male":
        return base + 5
    if sex == "female":
        return base - 161
    return base - 78  # midpoint for 'other'


def tdee(weight_kg, height_cm, age, sex, activity_level="moderate"):
    if activity_level not in ACTIVITY_FACTORS:
        raise ValidationError(f"unknown activity level {activity_level!r}")
    return bmr(weight_kg, height_cm, age, sex) * ACTIVITY_FACTORS[activity_level]


def max_heart_rate(age):
    """Tanaka formula."""
    return 208 - 0.7 * age


def pace_min_per_km(minutes, distance_km):
    if distance_km <= 0:
        return None
    return minutes / distance_km


def speed_kmh(minutes, distance_km):
    if minutes <= 0:
        return None
    return distance_km / (minutes / 60.0)


def estimate_calories(met, weight_kg, minutes):
    return met * weight_kg * (minutes / 60.0)


MET_VALUES = {"running": 9.8, "cycling": 7.5, "swimming": 8.0, "walking": 3.5,
              "strength": 6.0, "yoga": 2.5, "rowing": 7.0, "hiking": 6.0,
              "hiit": 10.0, "pilates": 3.0, "other": 5.0}


def date_range(start, end):
    start, end = parse_date(start), parse_date(end)
    if end < start:
        raise ValidationError("end date before start date")
    days = (end - start).days + 1
    return [start + timedelta(days=i) for i in range(days)]


def week_key(value):
    d = parse_date(value)
    iso = d.isocalendar()
    return f"{iso[0]}-W{iso[1]:02d}"


def mean(values):
    values = list(values)
    return statistics.fmean(values) if values else 0.0


def median(values):
    values = list(values)
    return statistics.median(values) if values else 0.0


def stdev(values):
    values = list(values)
    return statistics.pstdev(values) if len(values) > 1 else 0.0


def percentile(values, pct):
    values = sorted(values)
    if not values:
        return 0.0
    if len(values) == 1:
        return float(values[0])
    rank = (pct / 100.0) * (len(values) - 1)
    low, high = math.floor(rank), math.ceil(rank)
    if low == high:
        return float(values[int(rank)])
    return values[low] + (values[high] - values[low]) * (rank - low)


def linear_trend(xs, ys):
    """Least-squares slope/intercept; slope 0 for degenerate input."""
    xs, ys = list(xs), list(ys)
    if len(xs) < 2 or len(xs) != len(ys):
        return 0.0, (ys[0] if ys else 0.0)
    mx, my = mean(xs), mean(ys)
    denom = sum((x - mx) ** 2 for x in xs)
    if denom == 0:
        return 0.0, my
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / denom
    return slope, my - slope * mx


def correlation(xs, ys):
    xs, ys = list(xs), list(ys)
    if len(xs) < 2 or len(xs) != len(ys):
        return 0.0
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den else 0.0


def moving_average(values, window=7):
    values = list(values)
    if window < 1:
        raise ValidationError("window must be >= 1")
    out = []
    for i in range(len(values)):
        chunk = values[max(0, i - window + 1):i + 1]
        out.append(mean(chunk))
    return out


def clamp(value, low, high):
    return max(low, min(high, value))


def round2(value):
    return round(float(value), 2)
