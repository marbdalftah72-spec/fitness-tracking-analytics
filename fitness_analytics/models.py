"""Domain models as dataclasses with dict round-tripping."""
from dataclasses import asdict, dataclass, field
from typing import List, Optional


@dataclass
class User:
    id: str
    name: str
    age: int
    sex: str
    height_cm: float
    weight_kg: float
    activity_level: str = "moderate"

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})


@dataclass
class Workout:
    user_id: str
    date: str
    type: str
    minutes: float
    distance_km: float = 0.0
    calories: float = 0.0
    avg_heart_rate: Optional[float] = None
    max_heart_rate: Optional[float] = None
    notes: str = ""
    id: str = ""

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})


@dataclass
class Meal:
    user_id: str
    date: str
    name: str
    calories: float
    protein_g: float = 0.0
    carbs_g: float = 0.0
    fat_g: float = 0.0
    fiber_g: float = 0.0
    water_ml: float = 0.0
    id: str = ""

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})


@dataclass
class SleepRecord:
    user_id: str
    date: str
    hours: float
    quality: int = 3
    deep_hours: float = 0.0
    rem_hours: float = 0.0
    id: str = ""

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})


@dataclass
class BodyMetric:
    user_id: str
    date: str
    weight_kg: float
    body_fat_pct: Optional[float] = None
    waist_cm: Optional[float] = None
    resting_heart_rate: Optional[float] = None
    steps: int = 0
    id: str = ""

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})


@dataclass
class Goal:
    user_id: str
    kind: str
    target: float
    deadline: str = ""
    created: str = ""
    id: str = ""

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})


@dataclass
class HeartRateSample:
    user_id: str
    date: str
    bpm: float
    context: str = "rest"
    id: str = ""

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**{k: data[k] for k in cls.__dataclass_fields__ if k in data})


COLLECTIONS = {
    "users": User,
    "workouts": Workout,
    "meals": Meal,
    "sleep": SleepRecord,
    "body_metrics": BodyMetric,
    "goals": Goal,
    "heart_rate": HeartRateSample,
}
