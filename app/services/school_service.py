from dataclasses import replace
from typing import List

from app.errors import NotFoundError
from app.models.school import School
from app.repositories.school_repository import SchoolRepository
from app.repositories.student_repository import StudentRepository
from app.validators.school_validator import validate_school_payload


class SchoolService:
    def __init__(self, repository: SchoolRepository, student_repository: StudentRepository):
        self._repository = repository
        self._student_repository = student_repository

    def create(self, payload: dict) -> School:
        name = validate_school_payload(payload)
        return self._repository.save(School(name=name))

    def list(self) -> List[School]:
        return self._repository.list()

    def get(self, school_id: str) -> School:
        school = self._repository.get(school_id)
        if school is None:
            raise NotFoundError(f"School '{school_id}' not found.")
        return school

    def update(self, school_id: str, payload: dict) -> School:
        school = self.get(school_id)
        name = validate_school_payload(payload)
        return self._repository.save(replace(school, name=name))

    def delete(self, school_id: str) -> None:
        """Supprime l'école et, en cascade, tous ses étudiants."""
        self.get(school_id)
        self._student_repository.remove_by_school(school_id)
        self._repository.remove(school_id)
