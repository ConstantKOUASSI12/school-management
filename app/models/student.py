from dataclasses import dataclass, field
from datetime import datetime, time
from typing import Optional, Tuple
from uuid import uuid4

# Ordre identique à datetime.weekday() : lundi = 0 ... dimanche = 6.
WEEKDAYS: Tuple[str, ...] = (
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
)


def _format_time(value: Optional[time]) -> Optional[str]:
    return value.strftime("%H:%M") if value else None


@dataclass(frozen=True)
class DailySchedule:
    """Heure d'arrivée et de départ théorique d'un jour de la semaine.

    Un jour sans cours est représenté par arrival = departure = None.
    """

    day: str
    arrival: Optional[time]
    departure: Optional[time]

    def is_present_at(self, moment: time) -> bool:
        if self.arrival is None or self.departure is None:
            return False
        return self.arrival <= moment < self.departure

    def to_dict(self) -> dict:
        return {
            "day": self.day,
            "arrival": _format_time(self.arrival),
            "departure": _format_time(self.departure),
        }


@dataclass(frozen=True)
class Student:
    school_id: str
    first_name: str
    last_name: str
    schedule: Tuple[DailySchedule, ...]  # 7 éléments, ordonnés selon WEEKDAYS
    id: str = field(default_factory=lambda: str(uuid4()))

    def schedule_for(self, moment: datetime) -> DailySchedule:
        return self.schedule[moment.weekday()]

    def is_at_school(self, moment: datetime) -> bool:
        return self.schedule_for(moment).is_present_at(moment.time())

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "school_id": self.school_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "schedule": [day.to_dict() for day in self.schedule],
        }
