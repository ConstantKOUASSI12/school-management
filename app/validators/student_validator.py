"""Validation des données d'entrée d'un étudiant."""
from dataclasses import dataclass
from datetime import datetime, time
from typing import Any, Dict, Optional, Tuple

from app.errors import ValidationError
from app.models.student import WEEKDAYS, DailySchedule

TIME_FORMAT = "%H:%M"


@dataclass(frozen=True)
class StudentInput:
    first_name: str
    last_name: str
    schedule: Tuple[DailySchedule, ...]


def _parse_time(value: Any) -> Optional[time]:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError
    return datetime.strptime(value, TIME_FORMAT).time()


def _validate_name(payload: dict, key: str, errors: Dict[str, Any]) -> str:
    value = payload.get(key)
    if not isinstance(value, str) or not value.strip():
        errors[key] = "This field is required and must be a non-empty string."
        return ""
    return value.strip()


def _validate_day(entry: Any, index: int, errors: Dict[str, Any]) -> Optional[DailySchedule]:
    key = f"schedule[{index}]"
    if not isinstance(entry, dict):
        errors[key] = "Each schedule entry must be an object."
        return None

    day = entry.get("day")
    if not isinstance(day, str) or day.lower() not in WEEKDAYS:
        errors[f"{key}.day"] = f"Must be one of: {', '.join(WEEKDAYS)}."
        return None

    try:
        arrival = _parse_time(entry.get("arrival"))
        departure = _parse_time(entry.get("departure"))
    except ValueError:
        errors[key] = "'arrival' and 'departure' must be 'HH:MM' strings or null."
        return None

    if (arrival is None) != (departure is None):
        errors[key] = "'arrival' and 'departure' must both be set or both be null."
        return None
    if arrival is not None and arrival >= departure:
        errors[key] = "'arrival' must be earlier than 'departure'."
        return None

    return DailySchedule(day=day.lower(), arrival=arrival, departure=departure)


def _validate_schedule(payload: dict, errors: Dict[str, Any]) -> Tuple[DailySchedule, ...]:
    schedule = payload.get("schedule")
    if not isinstance(schedule, list) or len(schedule) != len(WEEKDAYS):
        errors["schedule"] = "Must be a list of exactly 7 entries (one per weekday)."
        return ()

    days = [_validate_day(entry, i, errors) for i, entry in enumerate(schedule)]
    valid_days = [d for d in days if d is not None]
    if len(valid_days) != len(schedule):
        return ()

    if {d.day for d in valid_days} != set(WEEKDAYS):
        errors["schedule"] = "Each weekday must appear exactly once."
        return ()

    return tuple(sorted(valid_days, key=lambda d: WEEKDAYS.index(d.day)))


def validate_student_payload(payload: dict) -> StudentInput:
    """Valide le corps de création d'un étudiant (toutes les erreurs sont regroupées)."""
    errors: Dict[str, Any] = {}
    first_name = _validate_name(payload, "first_name", errors)
    last_name = _validate_name(payload, "last_name", errors)
    schedule = _validate_schedule(payload, errors)

    if errors:
        raise ValidationError("Invalid student payload.", errors)
    return StudentInput(first_name=first_name, last_name=last_name, schedule=schedule)
