"""Calcul de la présence des étudiants à un instant donné."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Callable, List, Optional

from app.models.student import Student
from app.pagination import Page, PageRequest, paginate
from app.services.student_service import StudentService


class PresenceStatus(str, Enum):
    IN = "in"
    OUT = "out"


@dataclass(frozen=True)
class PresenceReport:
    school_id: str
    status: PresenceStatus
    moment: datetime
    page: Page[Student]

    def student_summaries(self) -> List[dict]:
        return [self._summary(student) for student in self.page.items]

    def _summary(self, student: Student) -> dict:
        return {
            "id": student.id,
            "first_name": student.first_name,
            "last_name": student.last_name,
            "today": student.schedule_for(self.moment).to_dict(),
        }


class PresenceService:
    def __init__(self, student_service: StudentService, clock: Callable[[], datetime]):
        self._student_service = student_service
        self._clock = clock

    def report(
        self,
        school_id: str,
        status: PresenceStatus,
        request: PageRequest,
        moment: Optional[datetime] = None,
    ) -> PresenceReport:
        """Étudiants présents (IN) ou absents (OUT) à `moment` (par défaut : maintenant)."""
        moment = moment or self._clock()
        wanted = status is PresenceStatus.IN
        students = [
            s for s in self._student_service.list_all(school_id) if s.is_at_school(moment) == wanted
        ]
        return PresenceReport(
            school_id=school_id,
            status=status,
            moment=moment,
            page=paginate(students, request),
        )
