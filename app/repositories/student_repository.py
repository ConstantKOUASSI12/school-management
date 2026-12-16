from typing import List

from app.models.student import Student
from app.repositories.base import InMemoryRepository


class StudentRepository(InMemoryRepository[Student]):
    def list_by_school(self, school_id: str) -> List[Student]:
        return [s for s in self.list() if s.school_id == school_id]
