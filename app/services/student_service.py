from typing import List

from app.errors import NotFoundError
from app.models.student import Student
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
        student = Student(
            school_id=school.id,
            first_name=data.first_name,
            last_name=data.last_name,
            schedule=data.schedule,
        )
        return self._repository.save(student)

    def list(self, school_id: str) -> List[Student]:
        self._school_service.get(school_id)
        return self._repository.list_by_school(school_id)

    def get(self, school_id: str, student_id: str) -> Student:
        self._school_service.get(school_id)
        student = self._repository.get(student_id)
        if student is None or student.school_id != school_id:
            raise NotFoundError(f"Student '{student_id}' not found in school '{school_id}'.")
        return student
