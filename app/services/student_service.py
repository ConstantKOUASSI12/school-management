from dataclasses import replace
from typing import Dict, List, Optional

from app.errors import NotFoundError
from app.models.student import Student
from app.pagination import Page, PageRequest
from app.repositories.student_repository import StudentRepository
from app.services.school_service import SchoolService
from app.validators.student_validator import validate_student_payload


class StudentService:
    def __init__(self, repository: StudentRepository, school_service: SchoolService):
        self._repository = repository
        self._school_service = school_service

    def create(self, school_id: str, payload: dict) -> Student:
        school = self._school_service.get(school_id)
        data = validate_student_payload(payload)
        return self._repository.save(Student(school_id=school.id, **data))

    def list(
        self, school_id: str, request: PageRequest, filters: Optional[Dict[str, str]] = None
    ) -> Page[Student]:
        self._school_service.get(school_id)
        return self._repository.find_page_by_school(school_id, request, filters or {})

    def list_all(self, school_id: str) -> List[Student]:
        """Tous les étudiants de l'école, sans pagination (calcul de présence)."""
        self._school_service.get(school_id)
        return self._repository.list_by_school(school_id)

    def get(self, school_id: str, student_id: str) -> Student:
        self._school_service.get(school_id)
        student = self._repository.get(student_id)
        if student is None or student.school_id != school_id:
            raise NotFoundError(f"Student '{student_id}' not found in school '{school_id}'.")
        return student

    def replace(self, school_id: str, student_id: str, payload: dict) -> Student:
        """PUT : remplace toutes les données de l'étudiant."""
        student = self.get(school_id, student_id)
        data = validate_student_payload(payload)
        return self._repository.save(replace(student, **data))

    def patch(self, school_id: str, student_id: str, payload: dict) -> Student:
        """PATCH : ne modifie que les champs fournis."""
        student = self.get(school_id, student_id)
        data = validate_student_payload(payload, partial=True)
        return self._repository.save(replace(student, **data))

    def delete(self, school_id: str, student_id: str) -> None:
        self.get(school_id, student_id)
        self._repository.remove(student_id)
