"""Heart-rate zones and training load."""
from .models import HeartRateSample
from .utils import max_heart_rate, mean, round2
from .validation import parse_date, require_number, require_text

ZONES = [
    ("zone1_recovery", 0.50, 0.60),
    ("zone2_endurance", 0.60, 0.70),
    ("zone3_tempo", 0.70, 0.80),
    ("zone4_threshold", 0.80, 0.90),
    ("zone5_max", 0.90, 1.01),
]


def zone_for_bpm(bpm, age):
    ratio = bpm / max_heart_rate(age)
    if ratio < 0.50:
        return "below_zone1"
    for name, low, high in ZONES:
        if low <= ratio < high:
            return name
    return "zone5_max"


def zone_ranges(age):
    peak = max_heart_rate(age)
    return {name: {"min_bpm": round2(low * peak), "max_bpm": round2(min(high, 1.0) * peak)}
            for name, low, high in ZONES}


def create_sample(repo, user, date, bpm, context="rest"):
    sample = HeartRateSample(user_id=user.id, date=parse_date(date).isoformat(),
                             bpm=require_number(bpm, "bpm", 30, 230),
                             context=require_text(context, "context", 40))
    return repo.add("heart_rate", sample)


def heart_summary(user, samples, workouts):
    summary = {"max_heart_rate_estimate": round2(max_heart_rate(user.age)),
               "zones": zone_ranges(user.age), "samples": len(samples)}
    if samples:
        bpms = [s.bpm for s in samples]
        summary["avg_bpm"] = round2(mean(bpms))
        summary["min_bpm"] = min(bpms)
        summary["max_bpm"] = max(bpms)
        resting = [s.bpm for s in samples if s.context == "rest"]
        if resting:
            summary["avg_resting_bpm"] = round2(mean(resting))
    summary["training_load"] = training_load(workouts, user.age)
    return summary


def training_load(workouts, age):
    """Simple TRIMP-like load: minutes weighted by HR intensity."""
    peak = max_heart_rate(age)
    load = 0.0
    for w in workouts:
        intensity = (w.avg_heart_rate / peak) if w.avg_heart_rate else 0.65
        load += w.minutes * intensity
    return round2(load)


def zone_distribution(workouts, age):
    minutes = {name: 0.0 for name, _, _ in ZONES}
    minutes["below_zone1"] = 0.0
    minutes["unknown"] = 0.0
    for w in workouts:
        if w.avg_heart_rate:
            minutes[zone_for_bpm(w.avg_heart_rate, age)] += w.minutes
        else:
            minutes["unknown"] += w.minutes
    return {k: round2(v) for k, v in minutes.items()}
