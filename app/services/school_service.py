from dataclasses import replace
from typing import Optional

from app.errors import NotFoundError
from app.models.school import School
from app.pagination import Page, PageRequest
from app.repositories.school_repository import SchoolRepository
from app.validators.school_validator import validate_school_payload


class SchoolService:
    def __init__(self, repository: SchoolRepository):
        self._repository = repository

    def create(self, payload: dict) -> School:
        name = validate_school_payload(payload)
        return self._repository.save(School(name=name))

    def list(self, request: PageRequest, name: Optional[str] = None) -> Page[School]:
        return self._repository.find_page(request, name)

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
        """Supprime l'école et, en cascade, tous ses étudiants (contrainte ON DELETE CASCADE)."""
        self.get(school_id)
        self._repository.remove(school_id)
