from typing import List

from app.errors import NotFoundError
from app.models.school import School
from app.repositories.school_repository import SchoolRepository
from app.validators.school_validator import validate_school_payload


class SchoolService:
    def __init__(self, repository: SchoolRepository):
        self._repository = repository

    def create(self, payload: dict) -> School:
        name = validate_school_payload(payload)
        return self._repository.add(School(name=name))

    def list(self) -> List[School]:
        return self._repository.list()

    def get(self, school_id: str) -> School:
        school = self._repository.get(school_id)
        if school is None:
            raise NotFoundError(f"School '{school_id}' not found.")
        return school
